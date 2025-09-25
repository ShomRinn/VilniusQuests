#!/usr/bin/env python3
"""
VilniusQuests Telegram Bot - Main Entry Point
"""

import logging
import os
import asyncio
import signal
import sys
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, 
    CommandHandler, 
    MessageHandler, 
    CallbackQueryHandler,
    filters,
    ContextTypes
)
from telegram import BotCommand, BotCommandScope, BotCommandScopeAllPrivateChats, BotCommandScopeAllGroupChats
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot token from environment
BOT_TOKEN = os.getenv('BOT_TOKEN')

# Import handlers
from handlers.command_handlers import *
from handlers.callback_handlers import *
from handlers.message_handlers import *
from database.db_manager import DatabaseManager

class VilniusQuestsBot:
    def __init__(self):
        """Initialize the bot application."""
        if not BOT_TOKEN:
            raise ValueError("BOT_TOKEN environment variable is required")
            
        self.application = Application.builder().token(BOT_TOKEN).build()
        self.db_manager = DatabaseManager()
        self.running = False
        self._register_handlers()
    
    def _register_handlers(self):
        """Register all command and message handlers."""
        # Basic command handlers
        self.application.add_handler(CommandHandler("start", start_command))
        self.application.add_handler(CommandHandler("help", help_command))
        
        # Event management commands (admin only - private chat)
        self.application.add_handler(CommandHandler("create_event", create_event_command, filters.ChatType.PRIVATE))
        self.application.add_handler(CommandHandler("list_events", list_events_command, filters.ChatType.PRIVATE))
        self.application.add_handler(CommandHandler("publish_event", publish_event_command, filters.ChatType.PRIVATE))
        
        # Stage management commands (admin only - private chat)
        self.application.add_handler(CommandHandler("add_stage", add_stage_command, filters.ChatType.PRIVATE))
        self.application.add_handler(CommandHandler("edit_stage", edit_stage_command, filters.ChatType.PRIVATE))
        self.application.add_handler(CommandHandler("list_stages", list_stages_command, filters.ChatType.PRIVATE))
        self.application.add_handler(CommandHandler("delete_stage", delete_stage_command, filters.ChatType.PRIVATE))
        self.application.add_handler(CommandHandler("duplicate_stage", duplicate_stage_command, filters.ChatType.PRIVATE))
        
        # Session management commands
        self.application.add_handler(CommandHandler("create_session", create_session_command, filters.ChatType.PRIVATE))
        self.application.add_handler(CommandHandler("session_start", session_start_command))
        self.application.add_handler(CommandHandler("session_status", session_status_command))
        self.application.add_handler(CommandHandler("session_end", session_end_command))
        self.application.add_handler(CommandHandler("join", join_command, filters.ChatType.GROUPS))
        
        # Language switching
        self.application.add_handler(CommandHandler("set_lang", set_lang_command))
        
        # Optional: Analytics and leaderboards (if functional)
        # from handlers.command_handlers import leaderboard_command
        # self.application.add_handler(CommandHandler("leaderboard", leaderboard_command))
        
        # Callback query handlers for inline keyboards
        self.application.add_handler(CallbackQueryHandler(button_callback))
        
        # Photo handlers for image uploads
        from handlers.message_handlers import handle_photo_message
        self.application.add_handler(MessageHandler(filters.PHOTO, handle_photo_message))
        
        # Document handlers for quest import
        from handlers.message_handlers import handle_document_message
        self.application.add_handler(MessageHandler(filters.Document.ALL, handle_document_message))
        
        # Message handlers for text input
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))
        
        # Error handler
        self.application.add_error_handler(error_handler)
        
        # Set up command scopes
        self.setup_command_scopes()
    
    def setup_command_scopes(self):
        """Set up command scopes to hide admin commands from players."""
        # Admin commands (private chats only)
        admin_commands = [
            BotCommand("start", "Start the bot"),
            BotCommand("help", "Show help"),
            BotCommand("create_event", "Create a new quest event"),
            BotCommand("list_events", "List your events"),
            BotCommand("publish_event", "Publish an event"),
            BotCommand("add_stage", "Add a stage to an event"),
            BotCommand("edit_stage", "Edit a stage"),
            BotCommand("list_stages", "List stages of an event"),
            BotCommand("delete_stage", "Delete a stage"),
            BotCommand("duplicate_stage", "Duplicate a stage"),
            BotCommand("create_session", "Create a session from an event"),
            BotCommand("session_start", "Start a session"),
            BotCommand("session_status", "Check session status"),
            BotCommand("session_end", "End current session"),
            BotCommand("set_lang", "Change language"),
        ]
        
        # Player commands (group chats only)
        player_commands = [
            BotCommand("help", "Show player help"),
            BotCommand("join", "Join the current quest"),
            BotCommand("session_status", "Check quest status"),
            BotCommand("set_lang", "Change language"),
        ]
        
        # Set commands for private chats (admin scope)
        self.application.bot.set_my_commands(
            commands=admin_commands,
            scope=BotCommandScopeAllPrivateChats()
        )
        
        # Set commands for group chats (player scope)
        self.application.bot.set_my_commands(
            commands=player_commands,
            scope=BotCommandScopeAllGroupChats()
        )
    
    async def start(self):
        """Start the bot with proper async handling."""
        try:
            logger.info("🚀 VilniusQuests Bot starting...")
            
            # Initialize database
            await self.db_manager.initialize()
            
            # Set running flag
            self.running = True
            
            # Initialize application
            await self.application.initialize()
            await self.application.start()
            
            # Start polling
            await self.application.updater.start_polling(drop_pending_updates=True)
            
            logger.info("✅ Bot is now running and polling for updates...")
            
            # Keep running until stopped
            while self.running:
                await asyncio.sleep(1)
                
        except Exception as e:
            logger.error(f"❌ Bot startup error: {e}")
            raise
        finally:
            await self.stop()
    
    async def stop(self):
        """Stop the bot gracefully."""
        logger.info("🛑 VilniusQuests Bot stopping...")
        self.running = False
        
        try:
            if self.application.updater.running:
                await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
        
        logger.info("✅ Bot stopped successfully")
    
    def setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown."""
        def signal_handler(signum, frame):
            logger.info(f"Received signal {signum}, stopping bot...")
            self.running = False
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle errors caused by Updates."""
    logger.warning(f'Update {update} caused error {context.error}')

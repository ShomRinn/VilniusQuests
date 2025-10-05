#!/usr/bin/env python3
"""
VilniusQuests Telegram Bot - Main Entry Point
"""

import logging
import os
import asyncio
import signal
import sys
from pathlib import Path
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, 
    CommandHandler, 
    MessageHandler, 
    CallbackQueryHandler,
    filters,
    ContextTypes
)
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Enable logging
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler(log_dir / "app.log", encoding='utf-8'),
        logging.StreamHandler()  # Also print to console
    ]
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
        
        # Event management commands
        self.application.add_handler(CommandHandler("create_event", create_event_command))
        self.application.add_handler(CommandHandler("list_events", list_events_command))
        self.application.add_handler(CommandHandler("publish_event", publish_event_command))
        
        # Stage management commands  
        self.application.add_handler(CommandHandler("add_stage", add_stage_command))
        self.application.add_handler(CommandHandler("edit_stage", edit_stage_command))
        self.application.add_handler(CommandHandler("list_stages", list_stages_command))
        self.application.add_handler(CommandHandler("delete_stage", delete_stage_command))
        self.application.add_handler(CommandHandler("duplicate_stage", duplicate_stage_command))
        
        # Session management commands
        self.application.add_handler(CommandHandler("create_session", create_session_command))
        self.application.add_handler(CommandHandler("session_start", session_start_command))
        self.application.add_handler(CommandHandler("session_status", session_status_command))
        self.application.add_handler(CommandHandler("join", join_team_command))
        
        # Event start command (new group-based flow)
        from handlers.command_handlers import event_start_command
        self.application.add_handler(CommandHandler("event", event_start_command))
        
        # Player management commands
        from handlers.command_handlers import players_command
        self.application.add_handler(CommandHandler("players", players_command))
        
        # Session management commands
        from handlers.command_handlers import session_end_command
        self.application.add_handler(CommandHandler("session_end", session_end_command))
        
        # Phase 4: Admin commands
        self.application.add_handler(CommandHandler("admin", admin_command))
        self.application.add_handler(CommandHandler("admin_sessions", admin_sessions_command))
        self.application.add_handler(CommandHandler("admin_teams", admin_teams_command))
        self.application.add_handler(CommandHandler("admin_users", admin_users_command))
        self.application.add_handler(CommandHandler("admin_roles", admin_roles_command))
        self.application.add_handler(CommandHandler("admin_audit", admin_audit_command))
        self.application.add_handler(CommandHandler("admin_analytics", admin_analytics_command))
        
        # Phase 6: Analytics, leaderboards, and data export
        from handlers.command_handlers import analytics_command, leaderboard_command, export_command
        self.application.add_handler(CommandHandler("analytics", analytics_command))
        self.application.add_handler(CommandHandler("leaderboard", leaderboard_command))
        self.application.add_handler(CommandHandler("export", export_command))
        
        # Quest Import/Export commands
        from handlers.import_export_commands import export_quest_command, import_quest_command
        self.application.add_handler(CommandHandler("export_quest", export_quest_command))
        self.application.add_handler(CommandHandler("import_quest", import_quest_command))
        
        # Callback query handlers for inline keyboards
        self.application.add_handler(CallbackQueryHandler(button_callback))
        
        # Photo handlers for image uploads
        from handlers.message_handlers import handle_photo_message
        self.application.add_handler(MessageHandler(filters.PHOTO, handle_photo_message))
        
        # Document handlers for quest import
        from handlers.message_handlers import handle_document_message
        self.application.add_handler(MessageHandler(filters.Document.ALL, handle_document_message))
        
        # Sticker handlers for voting
        from handlers.message_handlers import handle_sticker_message
        self.application.add_handler(MessageHandler(filters.Sticker.ALL, handle_sticker_message))
        
        # Message handlers for text input
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))
        
        # Error handler
        self.application.add_error_handler(error_handler)
    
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

"""Navigation callback handlers for inline keyboards.

This module handles navigation-related callbacks like help, bug reporting,
and back-to-menu buttons.
"""

import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def handle_help_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle help button callback."""
    query = update.callback_query

    help_text = """
📖 Quick Help

🎯 Getting Started:
1. Create an event with /create_event
2. Add stages with tasks and challenges
3. Publish your event when ready
4. Create a session in your group
5. Start the adventure!

💡 Pro Tips:
• Use inline buttons for easier navigation
• Add me to groups to create sessions
• All admin operations work in private chat
• You can run multiple sessions of the same event

🔗 Useful Commands:
• /create_event - Start building
• /list_events - View your quests
• /help - Full command list
"""

    keyboard = [
        [InlineKeyboardButton("🎯 Create Event", callback_data="create_event")],
        [InlineKeyboardButton("📋 My Events", callback_data="list_events")],
        [InlineKeyboardButton("🐛 Report Bug", callback_data="report_bug")],
        [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_start")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(help_text, reply_markup=reply_markup)


async def handle_report_bug_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle bug report button callback."""
    query = update.callback_query
    user = update.effective_user
    chat = update.effective_chat

    # Set user state for bug report
    context.user_data["reporting_bug"] = True
    context.user_data["bug_report_chat_type"] = chat.type

    bug_report_message = """
🐛 Bug Report System

Thank you for helping us improve VilniusQuests!

Please describe the bug you encountered:
• What were you trying to do?
• What happened instead?
• What did you expect to happen?
• Any error messages you saw?

Type your bug description in the chat. We'll automatically collect logs to help with troubleshooting.

To cancel, type /cancel
"""

    if chat.type == "private":
        await query.edit_message_text(bug_report_message)
    else:
        # For group chats, send a new message and ask user to continue in DM if sensitive
        await query.answer("Please describe the bug in this chat", show_alert=False)
        await query.message.reply_text(bug_report_message)

    logger.info(f"Bug report initiated by user {user.id} in {chat.type} chat {chat.id}")


async def handle_back_to_start_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle back to start button."""
    query = update.callback_query
    await query.answer()

    user = update.effective_user

    welcome_message = f"""
🏰 Welcome back to VilniusQuests, {user.first_name}!

🎯 Admin Access Confirmed
• Create immersive quest events
• Manage teams and scoring
• Track progress in real-time
• Moderate sessions

📝 Quick Start:
1. Use /create_event to create your first quest
2. Add stages with tasks and challenges
3. Create a session and invite your group
4. Start the adventure!

Type /help for all available commands.
"""

    keyboard = [
        [InlineKeyboardButton("🎯 Create New Event", callback_data="create_event")],
        [InlineKeyboardButton("📋 My Events", callback_data="list_events")],
        [InlineKeyboardButton("📥 Import Quest", callback_data="import_quest_start")],
        [InlineKeyboardButton("❓ Help", callback_data="help")],
        [InlineKeyboardButton("🐛 Report Bug", callback_data="report_bug")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(welcome_message, reply_markup=reply_markup)


# Export all functions
__all__ = [
    "handle_help_callback",
    "handle_report_bug_callback",
    "handle_back_to_start_callback",
]

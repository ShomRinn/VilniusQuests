"""
Import/Export command handlers for VilniusQuests bot.
Handles quest export to JSON and import from JSON documents.
"""

import os
import json
import datetime
import tempfile
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from .command_handlers import check_admin_access, send_access_denied

# ============================================================================
# IMPORT/EXPORT COMMANDS
# ============================================================================

async def export_quest_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /export_quest <event_id> command."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update)
        return
    
    args = context.args
    if not args:
        keyboard = [
            [InlineKeyboardButton("📋 My Events", callback_data='list_events')],
            [InlineKeyboardButton("❓ Help", callback_data='help')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "❌ Please specify event ID: `/export_quest <event_id>`\n"
            "Example: `/export_quest 123`",
            reply_markup=reply_markup
        )
        return
    
    try:
        event_id = int(args[0])
    except ValueError:
        keyboard = [
            [InlineKeyboardButton("📋 My Events", callback_data='list_events')],
            [InlineKeyboardButton("❓ Help", callback_data='help')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text("❌ Event ID must be a number", reply_markup=reply_markup)
        return
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Check if event exists
        event = db_manager.get_event(event_id)
        if not event:
            keyboard = [
                [InlineKeyboardButton("📋 My Events", callback_data='list_events')],
                [InlineKeyboardButton("❓ Help", callback_data='help')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(f"❌ Event #{event_id} not found", reply_markup=reply_markup)
            return
        
        # Check if user owns this event
        if event.creator_id != update.effective_user.id:
            keyboard = [
                [InlineKeyboardButton("📋 My Events", callback_data='list_events')],
                [InlineKeyboardButton("❓ Help", callback_data='help')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text("❌ You can only export events you created", reply_markup=reply_markup)
            return
        
        # Get stages count
        stages = db_manager.get_stages(event_id)
        
        await update.message.reply_text(f"""
📤 **Exporting Quest**

**Event:** {event.title}
**Stages:** {len(stages)} configured
**Status:** {event.status}

Generating JSON export file...
""")
        
        # Export the quest
        export_data = db_manager.export_quest_to_json(event_id, update.effective_user.id)
        
        if not export_data:
            await update.message.reply_text("❌ Failed to export quest data")
            return
        
        # Create filename
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_title = "".join(c for c in event.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_title = safe_title.replace(' ', '_')[:30]  # Limit length
        filename = f"vilnius_quest_{safe_title}_{timestamp}.json"
        
        # Save to temporary file
        temp_dir = "temp/exports"
        os.makedirs(temp_dir, exist_ok=True)
        
        temp_path = os.path.join(temp_dir, filename)
        
        with open(temp_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        # Send the file
        with open(temp_path, 'rb') as f:
            await update.message.reply_document(
                document=f,
                filename=filename,
                caption=f"""
📁 **Quest Export Complete**

**File:** {filename}
**Event:** {event.title}
**Stages:** {len(stages)}
**Export Date:** {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

**Usage:**
• Send this file to other admins
• Use `/import_quest` to import in any bot
• Keep as backup of your quest design

**Note:** Images are included as references. Recipients will need to re-upload images when importing.
"""
            )
        
        # Clean up temporary file
        try:
            os.remove(temp_path)
        except:
            pass
            
    except Exception as e:
        await update.message.reply_text(f"""
❌ **Export Failed**

There was an error exporting the quest.
**Error:** {str(e)}

Please try again or contact support.
""")

async def import_quest_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /import_quest command."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update)
        return
    
    # Set user state for import
    context.user_data['importing_quest'] = True
    
    message = """
📥 **Import Quest from JSON**

**Instructions:**
1. Send a JSON file exported from VilniusQuests bot
2. The file will be validated and previewed
3. Choose to import as new quest or replace existing
4. Confirm the import to complete

**📋 Supported Files:**
• JSON files (.json)
• Exported from VilniusQuests bot
• Maximum size: 20MB

**📎 Send your JSON file now or type /cancel to abort.**
"""
    
    keyboard = [
        [InlineKeyboardButton("❌ Cancel Import", callback_data='cancel_import')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(message, reply_markup=reply_markup)

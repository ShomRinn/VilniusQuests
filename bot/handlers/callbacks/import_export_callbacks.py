"""Import/Export callback handlers for quest sharing.

This module handles import and export of quests as JSON files, including
quest file uploads, validation, preview, and confirmation workflows.
"""

import datetime
import json
import logging
import os

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def handle_import_quest_start_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle import quest button."""
    query = update.callback_query
    await query.answer()

    # Check admin access first
    from ..command_handlers import check_admin_access

    if not await check_admin_access(update):
        await query.edit_message_text("❌ You don't have permission to import quests.")
        return

    # Set user state for import
    context.user_data["importing_quest"] = True

    message = """
📥 Import Quest from JSON

Instructions:
1. Send a JSON file exported from VilniusQuests bot
2. The file will be validated and previewed
3. Choose to import as new quest or replace existing
4. Confirm the import to complete

📋 Supported Files:
• JSON files (.json)
• Exported from VilniusQuests bot
• Maximum size: 20MB

📎 Send your JSON file now or type "cancel" to abort.
"""

    keyboard = [[InlineKeyboardButton("❌ Cancel Import", callback_data="cancel_import")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(message, reply_markup=reply_markup)


async def handle_export_quest_menu_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle export quest menu button."""
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Get user's events that can be exported
        events = db_manager.get_events_by_creator(user_id)

        if not events:
            message = """
📤 Export Quest

❌ No Events to Export

You don't have any created events yet.

Next Steps:
1. Create an event first
2. Add stages to your event
3. Then export it for sharing

Ready to create your first quest?
"""
            keyboard = [
                [InlineKeyboardButton("🎯 Create New Event", callback_data="create_event")],
                [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_start")],
            ]
        else:
            message = f"""
📤 Export Quest

📋 Choose an Event to Export ({len(events)}):

Select any of your events below to export as a JSON file.
The file will contain all stages, settings, and configurations.

Your Events:
"""
            keyboard = []

            for event in events:
                stages = db_manager.get_stages(event.id)
                stage_count = len(stages)
                status_emoji = "🏗️" if event.status == "draft" else "📤"

                keyboard.append(
                    [
                        InlineKeyboardButton(
                            f"{status_emoji} {event.title} ({stage_count} stages)",
                            callback_data=f"export_quest_button_{event.id}",
                        )
                    ]
                )

            message += (
                "\n💡 Tip: Exported files can be shared with other admins or used as backups."
            )

            keyboard.extend(
                [
                    [InlineKeyboardButton("📋 My Events", callback_data="list_events")],
                    [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_start")],
                ]
            )

        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error loading export menu: {str(e)}")


async def handle_export_quest_button_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle individual event export button."""
    query = update.callback_query
    await query.answer()

    # Extract event ID from callback data
    event_id = int(data.split("_")[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Check if event exists and user owns it
        event = db_manager.get_event(event_id)
        if not event:
            await query.edit_message_text("❌ Event not found")
            return

        if event.creator_id != update.effective_user.id:
            await query.edit_message_text("❌ You can only export events you created")
            return

        # Get stages count
        stages = db_manager.get_stages(event_id)

        await query.edit_message_text(
            f"""
📤 Exporting Quest

Event: {event.title}
Stages: {len(stages)} configured
Status: {event.status}

Generating JSON export file...
"""
        )

        # Export the quest
        export_data = db_manager.export_quest_to_json(event_id, update.effective_user.id)

        if not export_data:
            await query.edit_message_text("❌ Failed to export quest data")
            return

        # Create filename
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_title = "".join(c for c in event.title if c.isalnum() or c in (" ", "-", "_")).rstrip()
        safe_title = safe_title.replace(" ", "_")[:30]  # Limit length
        filename = f"vilnius_quest_{safe_title}_{timestamp}.json"

        # Save to temporary file
        temp_dir = "temp/exports"
        os.makedirs(temp_dir, exist_ok=True)

        temp_path = os.path.join(temp_dir, filename)

        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)

        # Send the file
        with open(temp_path, "rb") as f:
            await query.message.reply_document(
                document=f,
                filename=filename,
                caption=f"""
📁 Quest Export Complete

File: {filename}
Event: {event.title}
Stages: {len(stages)}
Export Date: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

Usage:
• Send this file to other admins
• Use 📥 Import Quest to import in any bot
• Keep as backup of your quest design

Note: Images are included as references. Recipients will need to re-upload images when importing.
""",
            )

        # Update the message with success and navigation
        keyboard = [
            [InlineKeyboardButton("📤 Export Another", callback_data="export_quest_menu")],
            [InlineKeyboardButton("📋 My Events", callback_data="list_events")],
            [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_start")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(
            f"""
✅ Export Successful!

Event: {event.title}
File: {filename}

The JSON file has been sent above. You can now:
• Share it with other admins
• Use it as a backup
• Import it in other bot instances

What would you like to do next?
""",
            reply_markup=reply_markup,
        )

        # Clean up temporary file
        try:
            os.remove(temp_path)
        except:
            pass

    except Exception as e:
        await query.edit_message_text(
            f"""
❌ Export Failed

There was an error exporting the quest.
Error: {str(e)}

Please try again or contact support.
"""
        )


async def handle_export_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle export-related callback queries for session/analytics data."""
    query = update.callback_query
    user_id = update.effective_user.id

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Parse callback data
        parts = data.split("_")
        action = parts[1] if len(parts) > 1 else "menu"

        if action == "menu":
            # Show export options menu
            scope_id = int(parts[2]) if len(parts) > 2 and parts[2] != "0" else None

            export_message = """
📤 Data Export Options

Available Exports:
• Session performance data
• Team analytics & statistics
• Complete attempt history
• Scoring breakdowns
• Engagement metrics

Formats: JSON (structured data)

Note: Exports include comprehensive analytics suitable for external analysis tools.
"""

            keyboard = []

            if scope_id:
                keyboard.append(
                    [
                        InlineKeyboardButton(
                            f"📊 Export Session #{scope_id}",
                            callback_data=f"export_session_{scope_id}",
                        )
                    ]
                )
            else:
                # Show recent sessions for export
                sessions = db_manager.get_sessions(5)
                for session in sessions:
                    keyboard.append(
                        [
                            InlineKeyboardButton(
                                f"📊 Export Session #{session.id} ({session.status})",
                                callback_data=f"export_session_{session.id}",
                            )
                        ]
                    )

            keyboard.append(
                [
                    InlineKeyboardButton(
                        "🔙 Back", callback_data=f"analytics_refresh_{scope_id or 0}"
                    )
                ]
            )

            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(export_message, reply_markup=reply_markup)

        elif action == "session":
            # Export specific session
            session_id = int(parts[2]) if len(parts) > 2 else None

            if not session_id:
                await query.edit_message_text("❌ Invalid session ID")
                return

            # Perform export
            export_data = db_manager.export_session_data(session_id)

            if "error" in export_data:
                await query.edit_message_text(f"❌ {export_data['error']}")
                return

            # Show export summary
            session_info = export_data["session"]
            teams_count = len(export_data["teams"])
            attempts_count = len(export_data["attempts"])

            export_summary = f"""
📤 Export Complete

📊 Session #{session_id}:
• Status: {session_info['status'].title()}
• Teams: {teams_count}
• Attempts: {attempts_count}
• Hints Used: {len(export_data['hints'])}

📋 Data Categories:
✅ Session configuration
✅ Team rosters & performance
✅ Complete attempt history
✅ Hint usage patterns
✅ Detailed scoring data

📊 Analytics Ready
Data exported in structured JSON format suitable for analysis tools.

*Note: In production, this would provide a download link.*
"""

            keyboard = [
                [
                    InlineKeyboardButton(
                        "📊 View Analytics", callback_data=f"analytics_refresh_{session_id}"
                    )
                ],
                [
                    InlineKeyboardButton(
                        "🏆 Leaderboard", callback_data=f"leaderboard_score_{session_id}"
                    )
                ],
            ]

            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(export_summary, reply_markup=reply_markup)

        else:
            await query.edit_message_text("❌ Unknown export action")

    except Exception as e:
        logger.error(f"Error in export callback: {e}")
        await query.edit_message_text("❌ Error processing export")


async def handle_cancel_import_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle import cancellation."""
    query = update.callback_query
    await query.answer()

    # Clear import state
    user_data = context.user_data
    user_data.pop("importing_quest", None)
    user_data.pop("import_data", None)

    # Clean up temporary file
    temp_file = user_data.pop("import_file_path", None)
    if temp_file:
        try:
            os.remove(temp_file)
        except:
            pass

    await query.edit_message_text(
        """
❌ Import Cancelled

The quest import has been cancelled and temporary files have been cleaned up.

Use `/import_quest` to start a new import or `/start` to return to the main menu.
"""
    )


async def handle_confirm_import_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle confirmed quest import."""
    query = update.callback_query
    await query.answer()

    user_data = context.user_data
    import_data = user_data.get("import_data")

    if not import_data:
        await query.edit_message_text(
            "❌ Import data not found. Please start over with `/import_quest`."
        )
        return

    try:
        await query.edit_message_text(
            """
📥 Importing Quest...

Creating new event and stages in the database...
This may take a moment for large quests.
"""
        )

        # Import the quest
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        new_event = db_manager.import_quest_from_json(import_data, update.effective_user.id, "new")

        # Get stage count
        stages_data = import_data["stages"]

        success_message = f"""
✅ Quest Imported Successfully!

📋 New Event Created:
• ID: #{new_event.id}
• Title: {new_event.title}
• Description: {new_event.description[:100]}{"..." if len(new_event.description) > 100 else ""}
• Stages: {len(stages_data)} imported
• Status: Draft (ready for editing)

🚀 Next Steps:
1. Review imported stages with `/list_stages {new_event.id}`
2. Edit any stages that need changes
3. Test the quest flow
4. Publish when ready with `/publish_event {new_event.id}`

💡 Note: All images will need to be re-uploaded as they are not included in import files.
"""

        keyboard = [
            [InlineKeyboardButton("🏗️ View Stages", callback_data=f"event_stages_{new_event.id}")],
            [InlineKeyboardButton("✏️ Edit Event", callback_data=f"event_edit_info_{new_event.id}")],
            [InlineKeyboardButton("📋 My Events", callback_data="list_events")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(success_message, reply_markup=reply_markup)

        # Clean up
        user_data.pop("importing_quest", None)
        user_data.pop("import_data", None)

        temp_file = user_data.pop("import_file_path", None)
        if temp_file:
            try:
                os.remove(temp_file)
            except:
                pass

    except Exception as e:
        await query.edit_message_text(
            f"""
❌ Import Failed

There was an error importing the quest:
Error: {str(e)}

Please try again or contact support if the problem persists.
"""
        )


async def handle_view_import_details_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle viewing detailed import information."""
    query = update.callback_query
    await query.answer()

    user_data = context.user_data
    import_data = user_data.get("import_data")

    if not import_data:
        await query.edit_message_text(
            "❌ Import data not found. Please start over with `/import_quest`."
        )
        return

    metadata = import_data["metadata"]
    event_data = import_data["event"]
    stages_data = import_data["stages"]

    # Create detailed view
    details_message = f"""
📋 Detailed Import Information

📖 Quest Details:
• Title: {event_data["title"]}
• Description: {event_data["description"]}
• Mode: {event_data["mode"].title()}
• Status: {event_data.get("status", "draft")}

📦 Export Metadata:
• Version: {metadata.get("export_version", "Unknown")}
• Exported: {metadata.get("exported_at", "Unknown")}
• Bot Version: {metadata.get("bot_version", "Unknown")}
• Original ID: #{metadata.get("original_event_id", "Unknown")}

🎯 Complete Stage List:
{chr(10).join([f"  {i+1}. {stage['title']}" + chr(10) + f"     • Points: {stage.get('base_points', 0)}" + chr(10) + f"     • Type: {stage.get('task_type', 'text')}" + chr(10) + f"     • Answers: {len(stage.get('correct_answers', []))}" + chr(10) + f"     • Hints: {len(stage.get('hints', []))}" for i, stage in enumerate(stages_data)])}

⚠️ Ready to import?
"""

    keyboard = [
        [InlineKeyboardButton("✅ Import as New Quest", callback_data="confirm_import_new")],
        [InlineKeyboardButton("🔙 Back to Preview", callback_data="back_to_preview")],
        [InlineKeyboardButton("❌ Cancel Import", callback_data="cancel_import")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(details_message, reply_markup=reply_markup)


# Export all functions
__all__ = [
    "handle_import_quest_start_callback",
    "handle_export_quest_menu_callback",
    "handle_export_quest_button_callback",
    "handle_export_callback",
    "handle_cancel_import_callback",
    "handle_confirm_import_callback",
    "handle_view_import_details_callback",
]

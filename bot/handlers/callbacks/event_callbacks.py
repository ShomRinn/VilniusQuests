"""Event management callback handlers.

This module handles all event-related callbacks including creation, listing,
editing, publishing, deletion, and event selection for sessions.
"""

import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def handle_create_event_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle create event button callback."""
    query = update.callback_query

    # Set user state for event creation
    context.user_data["creating_event"] = True
    context.user_data["event_step"] = "title"

    message = """
🎯 Creating New Quest Event

Let's create your quest step by step!

Step 1/4: Event Title
Enter a catchy title for your quest (e.g. "Mystery of Old Town"):
"""

    await query.edit_message_text(message)


async def handle_list_events_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle list events button callback."""
    query = update.callback_query
    user_id = update.effective_user.id

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Get all events for admin panel (not just user's own events)
        events = db_manager.get_all_events_for_admin()

        if not events:
            events_text = """
📋 Admin Events Panel

🎯 No events available yet

Start building your first Vilnius quest adventure!
Create engaging stages with puzzles, challenges, and discoveries around the beautiful city of Vilnius.
"""
            keyboard = [
                [InlineKeyboardButton("🎯 Create New Event", callback_data="create_event")],
                [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_start")],
            ]
        else:
            events_text = f"""
📋 Admin Events Panel

🎯 All Events ({len(events)}):

"""
            keyboard = []

            for i, event in enumerate(events, 1):
                # Get stage count
                stages = db_manager.get_stages(event.id)
                stage_count = len(stages)

                # Status emoji
                status_emoji = (
                    "🏗️"
                    if event.status == "draft"
                    else "📤" if event.status == "published" else "🔒"
                )

                # Show creator info
                creator_info = f"👤 Creator: {event.creator_id}"
                if event.creator_id == user_id:
                    creator_info = "👤 Creator: You"

                events_text += f"""
ID: {event.id} {status_emoji} {event.title} ({event.status.title()})
*{event.description}*
📊 {stage_count} stages • Mode: Auto
{creator_info}

"""

                # Add action buttons for each event based on status
                if event.status == "draft":
                    keyboard.append(
                        [
                            InlineKeyboardButton(f"✏️ Edit", callback_data=f"event_edit_{event.id}"),
                            InlineKeyboardButton(
                                f"📤 Publish", callback_data=f"publish_event_{event.id}"
                            ),
                            InlineKeyboardButton(
                                f"🗑️ Delete", callback_data=f"delete_event_{event.id}"
                            ),
                        ]
                    )
                else:  # published or archived
                    keyboard.append(
                        [
                            InlineKeyboardButton(
                                f"👁️ View", callback_data=f"list_stages_{event.id}"
                            ),
                            InlineKeyboardButton(
                                f"📋 Copy", callback_data=f"copy_event_{event.id}"
                            ),
                            InlineKeyboardButton(
                                f"📤 Export", callback_data=f"export_quest_button_{event.id}"
                            ),
                            InlineKeyboardButton(
                                f"🗑️ Delete", callback_data=f"delete_event_{event.id}"
                            ),
                        ]
                    )

            events_text += """
Commands:
• Use `/add_stage <event_id>` to add stages
• Use `/publish_event <event_id>` to publish
• Use `/event start` in group chats to start sessions
"""

            # Add general action buttons
            keyboard.extend(
                [
                    [InlineKeyboardButton("🎯 Create New Event", callback_data="create_event")],
                    [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_start")],
                ]
            )

        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(events_text, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error loading events: {str(e)}")


async def handle_event_action_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle event-specific actions."""
    query = update.callback_query
    logger.info(f"🎯 Event action callback: '{data}'")

    if data.startswith("event_edit_"):
        event_id = data.split("_")[-1]
        logger.info(f"✏️ Editing event: {event_id}")
        await show_event_editor(query, event_id)
    elif data.startswith("event_session_"):
        event_id = data.split("_")[-1]
        from handlers.callbacks.session_callbacks import show_session_creator

        await show_session_creator(query, event_id)
    elif data.startswith("event_stages_"):
        event_id = data.split("_")[-1]
        logger.info(f"🏗️ Managing stages for event: {event_id}")
        await handle_event_stages_callback(update, context, data)


async def show_event_editor(query, event_id: str) -> None:
    """Show event editor interface."""
    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Get real event data
        event = db_manager.get_event(int(event_id))
        if not event:
            await query.edit_message_text("❌ Event not found")
            return

        # Get stages count
        stages = db_manager.get_stages(int(event_id))
        stages_count = len(stages)

        # Check if event is published
        if event.status == "published":
            # Show read-only view for published events
            editor_message = f"""
👁️ Viewing Published Event #{event_id}: {event.title}

Event Details:
• Title: {event.title}
• Description: {event.description}
• Stages: {stages_count} configured
• Status: {event.status.title()} (Locked)
• Created: {event.created_at.strftime('%Y-%m-%d %H:%M')}

⚠️ This event is published and cannot be edited.
You can only view, copy, or delete it (if no active sessions).
"""

            keyboard = [
                [InlineKeyboardButton("👁️ View Stages", callback_data=f"list_stages_{event_id}")],
                [InlineKeyboardButton("📋 Copy Event", callback_data=f"copy_event_{event_id}")],
                [
                    InlineKeyboardButton(
                        "📤 Export Event", callback_data=f"export_quest_button_{event_id}"
                    )
                ],
                [InlineKeyboardButton("🗑️ Delete Event", callback_data=f"delete_event_{event_id}")],
                [InlineKeyboardButton("🔙 Back to Events", callback_data="list_events")],
            ]
        else:
            # Show editable interface for draft events
            editor_message = f"""
✏️ Editing Event #{event_id}: {event.title}

Current Settings:
• Title: {event.title}
• Description: {event.description}
• Stages: {stages_count} configured
• Status: {event.status.title()}
• Created: {event.created_at.strftime('%Y-%m-%d %H:%M')}

📝 What would you like to edit?
"""

            keyboard = [
                [
                    InlineKeyboardButton(
                        "📝 Edit Title/Description", callback_data=f"event_edit_info_{event_id}"
                    )
                ],
                [InlineKeyboardButton("🏗️ Manage Stages", callback_data=f"event_stages_{event_id}")],
                [InlineKeyboardButton("➕ Add Stage", callback_data=f"add_stage_{event_id}")],
                [
                    InlineKeyboardButton(
                        "📤 Publish Event", callback_data=f"publish_event_{event_id}"
                    )
                ],
                [InlineKeyboardButton("🗑️ Delete Event", callback_data=f"delete_event_{event_id}")],
                [InlineKeyboardButton("🔙 Back to Events", callback_data="list_events")],
            ]

        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(editor_message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error loading event: {str(e)}")


async def handle_publish_confirmation_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle publish confirmation callback."""
    query = update.callback_query
    user_id = update.effective_user.id

    # Extract event_id from callback data
    event_id = int(data.split("_")[-1])

    try:
        # Publish the event
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Verify user permission
        event = db_manager.get_event(event_id)
        if not event or event.creator_id != user_id:
            await query.edit_message_text("❌ You don't have permission to publish this event.")
            return

        # Validate before publishing
        validation = db_manager.validate_event_for_publishing(event_id)
        if not validation["valid"]:
            error_list = "\n".join(validation["errors"])
            await query.edit_message_text(
                f"""
❌ Cannot Publish Event

The following issues must be fixed first:

{error_list}

Use `/list_stages {event_id}` to fix these issues.
"""
            )
            return

        # Create event version (this also updates event status to published)
        event_version = db_manager.create_event_version(event_id)

        success_message = f"""
🎉 Quest Published Successfully!

📤 Quest Details:
• Quest ID: #{event_id}
• Title: "{event.title}"
• Version: v{event_version.version}
• Status: Published & Ready
• Stages: {validation['stage_count']} configured

🚀 How to Start in Groups:
1. Add bot to your group as admin
2. Use this command in the group:
   `/start #{event_id}`
3. Quest starts automatically!

📋 Share with Players:
"Join our group and we'll start Quest #{event_id}!"

✅ Your quest is now live and ready!
Groups can start playing immediately with the Quest ID above.
"""

        keyboard = [
            [InlineKeyboardButton("👁️ View Event", callback_data=f"list_stages_{event_id}")],
            [InlineKeyboardButton("📋 My Events", callback_data="list_events")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(success_message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(
            f"""
❌ Publishing Failed

There was an error publishing your event.
Error: {str(e)}

Please try again or contact support.
"""
        )


async def handle_publish_event_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle publish event button callback."""
    query = update.callback_query
    user_id = update.effective_user.id

    # Extract event_id from callback data
    event_id = int(data.split("_")[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Verify user permission
        event = db_manager.get_event(event_id)
        if not event:
            await query.edit_message_text("❌ Event not found.")
            return

        if event.creator_id != user_id:
            await query.edit_message_text("❌ You don't have permission to publish this event.")
            return

        # Check if already published
        if event.status == "published":
            await query.edit_message_text(
                f"""
✅ Event Already Published

Event "{event.title}" is already published and locked.

Current Status:
• Status: Published
• Content: Locked for editing
• Sessions: Can be created

Actions Available:
• Create sessions for groups
• View event details
• Create new events
""",
                reply_markup=InlineKeyboardMarkup(
                    [
                        [
                            InlineKeyboardButton(
                                "🎮 Create Session", callback_data=f"event_session_{event_id}"
                            )
                        ],
                        [
                            InlineKeyboardButton(
                                "👁️ View Event", callback_data=f"event_edit_{event_id}"
                            )
                        ],
                        [InlineKeyboardButton("📋 My Events", callback_data="list_events")],
                    ]
                ),
            )
            return

        # Validate before publishing
        validation = db_manager.validate_event_for_publishing(event_id)

        # Build validation checklist
        checklist_items = []
        checklist_items.append(f"{'✅' if validation['has_title'] else '❌'} Event has title")
        checklist_items.append(
            f"{'✅' if validation['has_description'] else '❌'} Event has description"
        )
        checklist_items.append(
            f"{'✅' if validation['has_stages'] else '❌'} Event has stages ({validation['stage_count']})"
        )
        checklist_items.append(
            f"{'✅' if validation['stages_valid'] else '❌'} All stages are configured"
        )

        status_emoji = "✅" if validation["valid"] else "❌"

        message = f"""
📤 Publish Event #{event_id}

Event: "{event.title}"
Mode: {event.mode.title()}
Status: Draft → Publishing

📋 Pre-publish Checklist:
{chr(10).join(checklist_items)}

Publishing will:
• Lock the event content (no more edits)
• Create immutable version snapshot
• Enable session creation
• Make event reusable across groups

{status_emoji} Ready to publish?
"""

        # Add validation errors if any
        if validation["errors"]:
            message += f"\n\n❌ Issues to fix:\n"
            for error in validation["errors"]:
                message += f"• {error}\n"

            keyboard = [
                [
                    InlineKeyboardButton(
                        "🔧 Fix Issues First", callback_data=f"event_stages_{event_id}"
                    )
                ],
                [InlineKeyboardButton("🔙 Cancel", callback_data=f"event_edit_{event_id}")],
            ]
        else:
            keyboard = [
                [
                    InlineKeyboardButton(
                        "📤 Yes, Publish Event", callback_data=f"confirm_publish_{event_id}"
                    )
                ],
                [InlineKeyboardButton("🔙 Cancel", callback_data=f"event_edit_{event_id}")],
            ]

        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error preparing publish: {str(e)}")


async def handle_delete_event_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle event deletion confirmation request."""
    query = update.callback_query
    user_id = update.effective_user.id

    # Extract event_id from callback data
    event_id = int(data.split("_")[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Get event details for confirmation
        event = db_manager.get_event(event_id)
        if not event:
            await query.edit_message_text("❌ Event not found")
            return

        # Check permission
        if event.creator_id != user_id:
            await query.edit_message_text("❌ You don't have permission to delete this event")
            return

        # Check if event has active sessions
        sessions = db_manager.get_sessions_by_event(event_id)
        active_sessions = [s for s in sessions if s.status in ["running", "paused"]]

        warning_text = ""
        if active_sessions:
            warning_text = f"\n⚠️ WARNING: This event has {len(active_sessions)} active session(s). Deleting will end them!"

        confirm_message = f"""
🗑️ Delete Event #{event_id}?

Event: "{event.title}"
Status: {event.status.title()}
Stages: {len(db_manager.get_stages(event_id))}
{warning_text}

⚠️ This action cannot be undone!

Are you sure you want to delete this event?
"""

        keyboard = [
            [
                InlineKeyboardButton(
                    "🗑️ Yes, Delete Event", callback_data=f"confirm_delete_{event_id}"
                )
            ],
            [InlineKeyboardButton("🔙 Cancel", callback_data=f"event_edit_{event_id}")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(confirm_message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error preparing deletion: {str(e)}")


async def handle_confirm_delete_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle confirmed event deletion."""
    query = update.callback_query
    user_id = update.effective_user.id

    # Extract event_id from callback data
    event_id = int(data.split("_")[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Get event details
        event = db_manager.get_event(event_id)
        if not event:
            await query.edit_message_text("❌ Event not found")
            return

        # Check permission
        if event.creator_id != user_id:
            await query.edit_message_text("❌ You don't have permission to delete this event")
            return

        # Delete the event (this should cascade to related data)
        success = db_manager.delete_event(event_id)

        if success:
            success_message = f"""
✅ Event Deleted Successfully

Event: "{event.title}" has been permanently deleted.

🗑️ Removed:
• Event configuration
• All stages and content
• Associated sessions (if any)
• Progress data

📋 Your remaining events:
Use /list_events to see your other quests.
"""

            keyboard = [
                [InlineKeyboardButton("📋 My Events", callback_data="list_events")],
                [InlineKeyboardButton("🎯 Create New Event", callback_data="create_event")],
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)

            await query.edit_message_text(success_message, reply_markup=reply_markup)
        else:
            await query.edit_message_text("❌ Failed to delete event. Please try again.")

    except Exception as e:
        await query.edit_message_text(f"❌ Error deleting event: {str(e)}")


async def handle_edit_event_info_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing event title/description."""
    query = update.callback_query

    # Extract event_id from callback data
    event_id = int(data.split("_")[-1])

    # Set user state for editing
    context.user_data["editing_event"] = True
    context.user_data["edit_event_id"] = event_id
    context.user_data["edit_step"] = "title"

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        event = db_manager.get_event(event_id)
        if not event:
            await query.edit_message_text("❌ Event not found")
            return

        edit_message = f"""
📝 Editing Event #{event_id}

Current Title: "{event.title}"
Current Description: "{event.description}"

Step 1/2: New Title
Please enter the new title for your event:
(Send 'skip' to keep current title)
"""

        await query.edit_message_text(edit_message)

    except Exception as e:
        await query.edit_message_text(f"❌ Error starting edit: {str(e)}")


async def handle_event_stages_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle event stages management."""
    query = update.callback_query

    # Extract event_id from callback data
    event_id = int(data.split("_")[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        event = db_manager.get_event(event_id)
        if not event:
            await query.edit_message_text("❌ Event not found")
            return

        stages = db_manager.get_stages(event_id)

        stages_message = f"""
🏗️ Manage Stages - Event #{event_id}

Event: "{event.title}"
Total Stages: {len(stages)}

📋 Current Stages:
"""

        # Build keyboard with individual stage edit buttons
        stage_buttons = []

        if stages:
            for i, stage in enumerate(stages, 1):
                stages_message += f"\n{i}. {stage.title}"
                stages_message += f"\n   📖 {stage.narrative[:50] + '...' if stage.narrative and len(stage.narrative) > 50 else stage.narrative or 'No description'}"
                stages_message += (
                    f"\n   🎯 {stage.base_points or 50} points • Type: {stage.task_type or 'text'}"
                )

                # Add edit button for each stage
                stage_buttons.append(
                    [
                        InlineKeyboardButton(
                            f"✏️ Edit Stage {i}", callback_data=f"edit_stage_{event_id}_{stage.id}"
                        )
                    ]
                )

            stages_message += f"\n\n🔧 Stage Actions:"
        else:
            stages_message += "\nNo stages configured yet."

        # Build full keyboard combining stage buttons and action buttons
        keyboard = []

        # Add individual stage edit buttons
        keyboard.extend(stage_buttons)

        # Add separator if there are stages
        if stage_buttons:
            keyboard.append([InlineKeyboardButton("─" * 20, callback_data="separator")])

        # Add main action buttons
        keyboard.extend(
            [
                [InlineKeyboardButton("➕ Add New Stage", callback_data=f"add_stage_{event_id}")],
                [
                    InlineKeyboardButton(
                        "🔄 Reorder Stages", callback_data=f"reorder_stages_{event_id}"
                    )
                ],
                [InlineKeyboardButton("🔙 Back to Event", callback_data=f"event_edit_{event_id}")],
            ]
        )

        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(stages_message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stages: {str(e)}")


async def handle_events_page_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle pagination for events menu."""
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ["administrator", "creator"]:
            await query.answer(
                "❌ Only group administrators can start quest sessions.", show_alert=True
            )
            return
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user_id} in chat {chat_id}: {e}")
        await query.answer("❌ I need admin permissions to verify your status.", show_alert=True)
        return

    await query.answer()

    logger.info(f"📄 Events page callback: {data}")

    try:
        # Extract page number
        page = int(data.split("_")[-1])
        logger.info(f"📄 Showing events page: {page}")

        # Show the events menu for the requested page
        from handlers.command_handlers import show_published_events_menu

        await show_published_events_menu(update, context, page=page)
    except (ValueError, IndexError) as e:
        logger.error(f"Error parsing page callback data: {data}, error: {e}")
        await query.answer("❌ Invalid page data", show_alert=True)
    except Exception as e:
        logger.error(f"Error showing events page: {e}")
        await query.answer("❌ Error loading events", show_alert=True)


async def handle_select_event_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle event selection from the menu."""
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ["administrator", "creator"]:
            await query.answer("❌ Only admins can start games", show_alert=True)
            return
    except Exception:
        await query.answer("❌ Admin permission check failed", show_alert=True)
        return

    # Extract event and version IDs
    parts = data.split("_")
    event_id = int(parts[2])
    event_version_id = int(parts[3])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Get event and version details
        event = db_manager.get_event(event_id)
        event_version = db_manager.get_event_version(event_version_id)

        if not event or not event_version:
            await query.answer("❌ Event not found", show_alert=True)
            return

        # Show confirmation dialog
        event_data = event_version.snapshot_data["event"]
        stages = event_version.snapshot_data["stages"]

        # Get group participants using PlayerService
        try:
            from services.player_service import PlayerService

            estimated_participants, admin_names, total_members = (
                await PlayerService.get_group_participants(context.bot, chat_id)
            )

            participants_text = PlayerService.format_participants_display(
                estimated_participants, admin_names, total_members
            )

        except Exception as e:
            logger.error(f"Error loading participants: {e}")
            participants_text = "\n👥 Participants: Group members (excluding admins)\n"

        message = f"""
🎯 Start Event Confirmation

🏛️ Event: "{event_data['title']}"
📊 Version: v{event_version.version}
🎯 Stages: {len(stages)} challenges
🏆 Mode: {event_data['mode'].title()}
📍 Location: Vilnius, Lithuania{participants_text}
This will create a new quest session in this group chat.

✅ Start Event Title v{event_version.version} in this chat?
"""

        keyboard = [
            [
                InlineKeyboardButton(
                    "✅ Start", callback_data=f"confirm_start_{event_id}_{event_version_id}"
                ),
                InlineKeyboardButton("↩️ Back", callback_data="events_page_0"),
            ],
            [InlineKeyboardButton("✖️ Cancel", callback_data="cancel_event_selection")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(message, reply_markup=reply_markup)

    except Exception as e:
        await query.answer(f"❌ Error: {str(e)}", show_alert=True)


async def handle_copy_event_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle copying an event."""
    query = update.callback_query
    user_id = update.effective_user.id

    # Extract event_id from callback data
    event_id = int(data.split("_")[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Get original event
        original_event = db_manager.get_event(event_id)
        if not original_event:
            await query.answer("❌ Event not found", show_alert=True)
            return

        # For published events, anyone can copy
        # For draft events, only creator can copy
        if original_event.status == "draft" and original_event.creator_id != user_id:
            await query.answer("❌ You don't have permission to copy this event", show_alert=True)
            return

        # Copy the event
        new_event = db_manager.copy_event(event_id, creator_id=user_id)

        success_message = f"""
✅ Event Copied Successfully!

📋 New Event Details:
• ID: #{new_event.id}
• Title: {new_event.title}
• Status: Draft (ready for editing)
• Stages: {len(db_manager.get_stages(new_event.id))} copied

🎯 Next Steps:
• Edit the copied event as needed
• Add or modify stages
• Publish when ready

The copied event is now in your events list.
"""

        keyboard = [
            [InlineKeyboardButton("✏️ Edit New Event", callback_data=f"event_edit_{new_event.id}")],
            [InlineKeyboardButton("📋 My Events", callback_data="list_events")],
            [InlineKeyboardButton("🔙 Back to Original", callback_data=f"event_edit_{event_id}")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(success_message, reply_markup=reply_markup)

    except Exception as e:
        await query.answer(f"❌ Error copying event: {str(e)}", show_alert=True)
        logger.error(f"Error copying event {event_id}: {e}")


async def handle_confirm_event_create_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle event creation confirmation."""
    query = update.callback_query
    await query.answer()

    try:
        from handlers.message_handlers import create_event_from_data

        await create_event_from_data(update, context)
    except Exception as e:
        await query.edit_message_text(f"❌ Error creating event: {str(e)}")


async def handle_edit_event_draft_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle editing event draft details."""
    query = update.callback_query
    await query.answer()

    await query.edit_message_text(
        """
✏️ Edit Event Details

Sorry, editing workflow is not yet implemented.
For now, please:

1. Click "Cancel" to abort
2. Use /create_event to start over with new details

This feature will be added in a future update.
"""
    )


async def handle_mode_selection_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle quest mode selection callback."""
    query = update.callback_query
    await query.answer()

    # Extract mode from callback data
    mode = data.split("_")[1]  # mode_auto -> auto

    # Store mode and move to confirmation
    user_data = context.user_data
    user_data["event_mode"] = mode
    user_data["event_step"] = "confirm"

    # Show summary and confirm
    title = user_data["event_title"]
    description = user_data["event_description"]

    mode_descriptions = {
        "auto": "🤖 Automatic text/number checking",
        "manual": "👤 Admin approves each answer",
        "mixed": "🔄 Some auto, some manual stages",
    }

    summary = f"""
📋 Step 4/4: Confirm Event Creation

Title: {title}
Description: {description}
Mode: {mode.title()} - {mode_descriptions[mode]}

✅ Create this event?
"""

    # Create confirmation buttons
    keyboard = [
        [InlineKeyboardButton("✅ Yes, Create Event", callback_data="confirm_event_create")],
        [InlineKeyboardButton("❌ Cancel", callback_data="cancel_event_create")],
        [InlineKeyboardButton("✏️ Edit Details", callback_data="edit_event_draft")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(summary, reply_markup=reply_markup)


# Export all functions
__all__ = [
    "handle_create_event_callback",
    "handle_list_events_callback",
    "handle_event_action_callback",
    "show_event_editor",
    "handle_publish_confirmation_callback",
    "handle_publish_event_callback",
    "handle_delete_event_callback",
    "handle_confirm_delete_callback",
    "handle_edit_event_info_callback",
    "handle_event_stages_callback",
    "handle_events_page_callback",
    "handle_select_event_callback",
    "handle_copy_event_callback",
    "handle_confirm_event_create_callback",
    "handle_edit_event_draft_callback",
    "handle_mode_selection_callback",
]

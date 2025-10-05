"""
Callback handlers for inline keyboard interactions
"""

import logging
import datetime
import os
import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle callback queries from inline keyboards."""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    logger.info(f"🔘 Button callback received: '{data}' from user {update.effective_user.id}")
    
    # Debug logging for group chat callbacks
    if update.effective_chat.type in ['group', 'supergroup']:
        logger.info(f"🔘 Group chat callback: {data} in chat {update.effective_chat.id}")
    
    if data == 'create_event':
        await handle_create_event_callback(update, context)
    elif data == 'list_events':
        await handle_list_events_callback(update, context)
    elif data == 'help':
        await handle_help_callback(update, context)
    elif data == 'report_bug':
        await handle_report_bug_callback(update, context)
    elif data == 'get_hint':
        await handle_get_hint_callback(update, context)
    elif data == 'full_progress':
        await handle_full_progress_callback(update, context)
    elif data.startswith('event_'):
        await handle_event_action_callback(update, context, data)
    elif data.startswith('stage_'):
        await handle_stage_action_callback(update, context, data)
    elif data.startswith('confirm_publish_'):
        await handle_publish_confirmation_callback(update, context, data)
    elif data.startswith('add_stage_'):
        await handle_add_stage_callback(update, context, data)
    elif data.startswith('publish_event_'):
        await handle_publish_event_callback(update, context, data)
    elif data.startswith('create_session_'):
        await handle_create_session_callback(update, context, data)
    elif data.startswith('confirm_session_'):
        await handle_session_creation_callback(update, context, data)
    elif data.startswith('session_status_'):
        await handle_session_status_callback(update, context, data)
    elif data.startswith('session_pause_'):
        await handle_session_pause_callback(update, context, data)
    elif data.startswith('session_end_'):
        await handle_session_end_callback(update, context, data)
    elif data.startswith('confirm_end_'):
        await handle_confirm_end_callback(update, context, data)
    elif data.startswith('analytics_'):
        await handle_analytics_callback(update, context, data)
    elif data.startswith('leaderboard_'):
        await handle_leaderboard_callback(update, context, data)
    elif data.startswith('team_progress_'):
        await handle_team_progress_callback(update, context, data)
    elif data.startswith('skip_stage_'):
        await handle_skip_stage_callback(update, context, data)
    elif data.startswith('hint_'):
        await handle_hint_callback(update, context, data)
    elif data == 'export_quest_menu':
        await handle_export_quest_menu_callback(update, context)
    elif data.startswith('export_quest_button_'):
        await handle_export_quest_button_callback(update, context, data)
    elif data.startswith('export_'):
        await handle_export_callback(update, context, data)
    elif data.startswith('delete_event_'):
        await handle_delete_event_callback(update, context, data)
    elif data.startswith('confirm_delete_'):
        await handle_confirm_delete_callback(update, context, data)
    elif data.startswith('event_edit_info_'):
        await handle_edit_event_info_callback(update, context, data)
    elif data.startswith('event_stages_'):
        await handle_event_stages_callback(update, context, data)
    elif data.startswith('reorder_stages_'):
        await handle_reorder_stages_callback(update, context, data)
    elif data.startswith('edit_stages_'):
        await handle_edit_stages_callback(update, context, data)
    elif data.startswith('edit_stage_'):
        # Handle specific stage editing actions
        if 'edit_stage_title_' in data:
            await handle_edit_stage_title_callback(update, context, data)
        elif 'edit_stage_task_' in data:
            await handle_edit_stage_task_callback(update, context, data)
        elif 'edit_stage_scoring_' in data:
            await handle_edit_stage_scoring_callback(update, context, data)
        elif 'edit_stage_hints_' in data:
            await handle_edit_stage_hints_callback(update, context, data)
        elif 'edit_stage_timers_' in data:
            await handle_edit_stage_timers_callback(update, context, data)
        elif 'edit_stage_materials_' in data:
            await handle_edit_stage_materials_callback(update, context, data)
        else:
            await handle_edit_single_stage_callback(update, context, data)
    elif data.startswith('edit_step_'):
        # Handle individual step editing (9 steps)
        if 'edit_step_title_' in data:
            await handle_edit_step_title_callback(update, context, data)
        elif 'edit_step_narrative_' in data:
            await handle_edit_step_narrative_callback(update, context, data)
        elif 'edit_step_question_' in data:
            await handle_edit_step_question_callback(update, context, data)
        elif 'edit_step_task_type_' in data:
            await handle_edit_step_task_type_callback(update, context, data)
        elif 'edit_step_answers_' in data:
            await handle_edit_step_answers_callback(update, context, data)
        elif 'edit_step_points_' in data:
            await handle_edit_step_points_callback(update, context, data)
        elif 'edit_step_hints_' in data:
            await handle_edit_step_hints_callback(update, context, data)
        elif 'edit_step_timer_' in data:
            await handle_edit_step_timer_callback(update, context, data)
        elif 'edit_step_image_' in data:
            await handle_edit_step_image_callback(update, context, data)
    elif data.startswith('move_stage_up_'):
        await handle_move_stage_up_callback(update, context, data)
    elif data.startswith('move_stage_down_'):
        await handle_move_stage_down_callback(update, context, data)
    # Event selection and confirmation callbacks
    elif data.startswith('events_page_'):
        await handle_events_page_callback(update, context, data)
    elif data.startswith('select_event_'):
        await handle_select_event_callback(update, context, data)
    elif data.startswith('confirm_start_'):
        await handle_confirm_start_callback(update, context, data)
    elif data == 'cancel_event_selection':
        await handle_cancel_event_selection_callback(update, context, data)
    # Voting callbacks
    elif data.startswith('vote_participate_'):
        await handle_vote_participate_callback(update, context, data)
    elif data.startswith('vote_skip_'):
        await handle_vote_skip_callback(update, context, data)
    elif data.startswith('show_votes_'):
        await handle_show_votes_callback(update, context, data)
    elif data.startswith('force_start_'):
        await handle_force_start_callback(update, context, data)
    elif data.startswith('cancel_quest_'):
        await handle_cancel_quest_callback(update, context, data)
    elif data.startswith('copy_event_'):
        await handle_copy_event_callback(update, context, data)
    elif data.startswith('delete_event_'):
        await handle_delete_event_callback(update, context, data)
    elif data.startswith('list_stages_'):
        await handle_list_stages_callback(update, context, data)
    elif data.startswith('session_quick_'):
        await handle_session_quick_callback(update, context, data)
    elif data.startswith('session_custom_'):
        await handle_session_custom_callback(update, context, data)
    elif data.startswith('session_schedule_'):
        await handle_session_schedule_callback(update, context, data)
    elif data in ['separator', 'stage_info', 'disabled']:
        # Ignore informational button clicks
        await query.answer()
    elif data == 'confirm_event_create':
        await handle_confirm_event_create_callback(update, context)
    elif data == 'cancel_event_create':
        await handle_cancel_event_create_callback(update, context)
    elif data == 'edit_event_draft':
        await handle_edit_event_draft_callback(update, context)
    elif data.startswith('confirm_stage_create_'):
        await handle_confirm_stage_create_callback(update, context, data)
    elif data.startswith('cancel_stage_create_'):
        await handle_cancel_stage_create_callback(update, context, data)
    elif data.startswith('edit_stage_draft_'):
        await handle_edit_stage_draft_callback(update, context, data)
    elif data.startswith('mode_'):
        await handle_mode_selection_callback(update, context, data)
    elif data.startswith('delete_stage_'):
        await handle_delete_stage_callback(update, context, data)
    elif data.startswith('confirm_delete_stage_'):
        await handle_confirm_delete_stage_callback(update, context, data)
    elif data.startswith('view_stage_images_'):
        await handle_view_stage_images_callback(update, context, data)
    elif data.startswith('remove_stage_images_'):
        await handle_remove_stage_images_callback(update, context, data)
    elif data.startswith('upload_stage_image_'):
        await handle_upload_stage_image_callback(update, context, data)
    elif data.startswith('confirm_remove_images_'):
        await handle_confirm_remove_images_callback(update, context, data)
    elif data.startswith('set_task_type_'):
        await handle_set_task_type_callback(update, context, data)
    elif data.startswith('set_points_'):
        await handle_set_points_callback(update, context, data)
    elif data.startswith('set_timer_'):
        await handle_set_timer_callback(update, context, data)
    elif data.startswith('clear_hints_'):
        await handle_clear_hints_callback(update, context, data)
    elif data == 'cancel_import':
        await handle_cancel_import_callback(update, context)
    elif data == 'confirm_import_new':
        await handle_confirm_import_callback(update, context, data)
    elif data == 'view_import_details':
        await handle_view_import_details_callback(update, context)
    elif data == 'analytics_general':
        await handle_analytics_general_callback(update, context)
    elif data.startswith('leaderboard_menu_'):
        await handle_leaderboard_menu_callback(update, context, data)
    elif data == 'back_to_start':
        await handle_back_to_start_callback(update, context)
    elif data == 'import_quest_start':
        await handle_import_quest_start_callback(update, context)
    elif data == 'export_quest_menu':
        await handle_export_quest_menu_callback(update, context)
    elif data.startswith('export_quest_button_'):
        await handle_export_quest_button_callback(update, context, data)
    else:
        await query.edit_message_text("❌ Unknown action. Please try again.")

async def handle_create_event_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle create event button callback."""
    query = update.callback_query
    
    # Set user state for event creation
    context.user_data['creating_event'] = True
    context.user_data['event_step'] = 'title'
    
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
                [InlineKeyboardButton("🎯 Create New Event", callback_data='create_event')],
                [InlineKeyboardButton("🔙 Back to Menu", callback_data='back_to_start')]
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
                status_emoji = "🏗️" if event.status == 'draft' else "📤" if event.status == 'published' else "🔒"
                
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
                if event.status == 'draft':
                    keyboard.append([
                        InlineKeyboardButton(f"✏️ Edit", callback_data=f'event_edit_{event.id}'),
                        InlineKeyboardButton(f"📤 Publish", callback_data=f'publish_event_{event.id}'),
                        InlineKeyboardButton(f"🗑️ Delete", callback_data=f'delete_event_{event.id}')
                    ])
                else:  # published or archived
                    keyboard.append([
                        InlineKeyboardButton(f"👁️ View", callback_data=f'list_stages_{event.id}'),
                        InlineKeyboardButton(f"📋 Copy", callback_data=f'copy_event_{event.id}'),
                        InlineKeyboardButton(f"📤 Export", callback_data=f'export_quest_button_{event.id}'),
                        InlineKeyboardButton(f"🗑️ Delete", callback_data=f'delete_event_{event.id}')
                    ])
            
            events_text += """
Commands:
• Use `/add_stage <event_id>` to add stages
• Use `/publish_event <event_id>` to publish
• Use `/event start` in group chats to start sessions
"""
            
            # Add general action buttons
            keyboard.extend([
                [InlineKeyboardButton("🎯 Create New Event", callback_data='create_event')],
                [InlineKeyboardButton("🔙 Back to Menu", callback_data='back_to_start')]
            ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(events_text, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading events: {str(e)}")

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
        [InlineKeyboardButton("🎯 Create Event", callback_data='create_event')],
        [InlineKeyboardButton("📋 My Events", callback_data='list_events')],
        [InlineKeyboardButton("🐛 Report Bug", callback_data='report_bug')],
        [InlineKeyboardButton("🔙 Back to Menu", callback_data='back_to_start')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(help_text, reply_markup=reply_markup)

async def handle_report_bug_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle bug report button callback."""
    query = update.callback_query
    user = update.effective_user
    chat = update.effective_chat
    
    # Set user state for bug report
    context.user_data['reporting_bug'] = True
    context.user_data['bug_report_chat_type'] = chat.type
    
    bug_report_message = f"""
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
    
    if chat.type == 'private':
        await query.edit_message_text(bug_report_message)
    else:
        # For group chats, send a new message and ask user to continue in DM if sensitive
        await query.answer("Please describe the bug in this chat", show_alert=False)
        await query.message.reply_text(bug_report_message)
    
    logger.info(f"Bug report initiated by user {user.id} in {chat.type} chat {chat.id}")

async def handle_get_hint_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle get hint button callback."""
    query = update.callback_query
    
    hint_message = """
💡 Hint #1 for Current Stage

Look for the tallest structure in Cathedral Square. The monument you're seeking has religious significance and overlooks the main square.

Hint Cost: -5 points
Remaining Hints: 7/10 available

🔍 Still stuck?
The monument commemorates three martyred monks and is visible from most parts of the square.
"""
    
    keyboard = [
        [InlineKeyboardButton("💡 Get Another Hint (-5 pts)", callback_data='get_hint_2')],
        [InlineKeyboardButton("📊 Check Status", callback_data='session_status')],
        [InlineKeyboardButton("🔙 Back", callback_data='back_to_status')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(hint_message, reply_markup=reply_markup)

async def handle_full_progress_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle full progress button callback."""
    query = update.callback_query
    
    progress_message = """
📈 Detailed Progress Report

🎯 Quest: Vilnius Adventure
👥 Team: 4 active members

📋 Stage Completion:
✅ Stage 1: Cathedral Square (50 pts) - 8 min
🔄 Stage 2: Uzupis Republic (In Progress) - 15 min
⏳ Stage 3: Gediminas Tower (Locked)
⏳ Stage 4: Old Town Secrets (Locked)
⏳ Stage 5: Final Challenge (Locked)

📊 Detailed Stats:
• Total Score: 150/500 points
• Hints Used: 2 (cost: -10 pts)
• Time Bonuses: +15 pts
• Average Stage Time: 8 minutes

🏆 Leaderboard Position:
#2 out of 5 active teams

⏱️ Time Remaining:
• Stage Deadline: 25 min
• Quest Deadline: 2h 45min
"""
    
    keyboard = [
        [InlineKeyboardButton("💡 Get Hint", callback_data='get_hint')],
        [InlineKeyboardButton("📊 Simple Status", callback_data='session_status')],
        [InlineKeyboardButton("🔙 Back", callback_data='back_to_status')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(progress_message, reply_markup=reply_markup)

async def handle_event_action_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle event-specific actions."""
    query = update.callback_query
    logger.info(f"🎯 Event action callback: '{data}'")
    
    if data.startswith('event_edit_'):
        event_id = data.split('_')[-1]
        logger.info(f"✏️ Editing event: {event_id}")
        await show_event_editor(query, event_id)
    elif data.startswith('event_session_'):
        event_id = data.split('_')[-1]
        await show_session_creator(query, event_id)
    elif data.startswith('event_stages_'):
        event_id = data.split('_')[-1]
        logger.info(f"🏗️ Managing stages for event: {event_id}")
        await handle_event_stages_callback(update, context, data)

async def handle_stage_action_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle stage-specific actions."""
    query = update.callback_query
    
    # TODO: Implement stage actions
    await query.edit_message_text("🔧 Stage editor coming soon!")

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
        if event.status == 'published':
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
                [InlineKeyboardButton("👁️ View Stages", callback_data=f'list_stages_{event_id}')],
                [InlineKeyboardButton("📋 Copy Event", callback_data=f'copy_event_{event_id}')],
                [InlineKeyboardButton("📤 Export Event", callback_data=f'export_quest_button_{event_id}')],
                [InlineKeyboardButton("🗑️ Delete Event", callback_data=f'delete_event_{event_id}')],
                [InlineKeyboardButton("🔙 Back to Events", callback_data='list_events')]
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
                [InlineKeyboardButton("📝 Edit Title/Description", callback_data=f'event_edit_info_{event_id}')],
                [InlineKeyboardButton("🏗️ Manage Stages", callback_data=f'event_stages_{event_id}')],
                [InlineKeyboardButton("➕ Add Stage", callback_data=f'add_stage_{event_id}')],
                [InlineKeyboardButton("📤 Publish Event", callback_data=f'publish_event_{event_id}')],
                [InlineKeyboardButton("🗑️ Delete Event", callback_data=f'delete_event_{event_id}')],
                [InlineKeyboardButton("🔙 Back to Events", callback_data='list_events')]
            ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(editor_message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading event: {str(e)}")

async def show_session_creator(query, event_id: str) -> None:
    """Show session creation interface."""
    session_message = f"""
🎮 Create Session for Event #{event_id}

Event: Mystery of Old Town
Stages: 3 ready
Status: Published ✅

📋 Session Setup:
1. Add me to your Telegram group
2. Make me an admin in the group  
3. Choose session settings below
4. Start when ready!

⚙️ Session Settings:
"""
    
    keyboard = [
        [InlineKeyboardButton("🏃 Quick Start (Default)", callback_data=f'session_quick_{event_id}')],
        [InlineKeyboardButton("⚙️ Custom Settings", callback_data=f'session_custom_{event_id}')],
        [InlineKeyboardButton("📅 Schedule Later", callback_data=f'session_schedule_{event_id}')],
        [InlineKeyboardButton("🔙 Back to Events", callback_data='list_events')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(session_message, reply_markup=reply_markup)

# ============================================================================
# PHASE 2: PUBLISHING & VERSIONING CALLBACKS
# ============================================================================

async def handle_publish_confirmation_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle publish confirmation callback."""
    query = update.callback_query
    user_id = update.effective_user.id
    
    # Extract event_id from callback data
    event_id = int(data.split('_')[-1])
    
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
        if not validation['valid']:
            error_list = '\n'.join(validation['errors'])
            await query.edit_message_text(f"""
❌ Cannot Publish Event

The following issues must be fixed first:

{error_list}

Use `/list_stages {event_id}` to fix these issues.
""")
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
            [InlineKeyboardButton("👁️ View Event", callback_data=f'list_stages_{event_id}')],
            [InlineKeyboardButton("📋 My Events", callback_data='list_events')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(success_message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"""
❌ Publishing Failed

There was an error publishing your event.
Error: {str(e)}

Please try again or contact support.
""")

async def handle_add_stage_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle add stage button callback."""
    query = update.callback_query
    
    # Extract event_id from callback data
    event_id = int(data.split('_')[-1])
    
    # Start stage creation workflow
    context.user_data['creating_stage'] = True
    context.user_data['stage_event_id'] = event_id
    context.user_data['stage_step'] = 'title'
    
    message = f"""
🏗️ Adding Stage to Event #{event_id}

Let's create your stage step by step!

Step 1/9: Stage Title
Enter a short, descriptive title for this stage:
(e.g., "Find the Cathedral", "Uzupis Mystery")
"""
    
    await query.edit_message_text(message)

async def handle_publish_event_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle publish event button callback."""
    query = update.callback_query
    user_id = update.effective_user.id
    
    # Extract event_id from callback data
    event_id = int(data.split('_')[-1])
    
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
        if event.status == 'published':
            await query.edit_message_text(f"""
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
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🎮 Create Session", callback_data=f'event_session_{event_id}')],
                    [InlineKeyboardButton("👁️ View Event", callback_data=f'event_edit_{event_id}')],
                    [InlineKeyboardButton("📋 My Events", callback_data='list_events')]
                ])
            )
            return
        
        # Validate before publishing
        validation = db_manager.validate_event_for_publishing(event_id)
        
        # Build validation checklist
        checklist_items = []
        checklist_items.append(f"{'✅' if validation['has_title'] else '❌'} Event has title")
        checklist_items.append(f"{'✅' if validation['has_description'] else '❌'} Event has description")
        checklist_items.append(f"{'✅' if validation['has_stages'] else '❌'} Event has stages ({validation['stage_count']})")
        checklist_items.append(f"{'✅' if validation['stages_valid'] else '❌'} All stages are configured")
        
        status_emoji = "✅" if validation['valid'] else "❌"
        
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
        if validation['errors']:
            message += f"\n\n❌ Issues to fix:\n"
            for error in validation['errors']:
                message += f"• {error}\n"
            
            keyboard = [
                [InlineKeyboardButton("🔧 Fix Issues First", callback_data=f'event_stages_{event_id}')],
                [InlineKeyboardButton("🔙 Cancel", callback_data=f'event_edit_{event_id}')]
            ]
        else:
            keyboard = [
                [InlineKeyboardButton("📤 Yes, Publish Event", callback_data=f'confirm_publish_{event_id}')],
                [InlineKeyboardButton("🔧 Review Stages", callback_data=f'event_stages_{event_id}')],
                [InlineKeyboardButton("🔙 Cancel", callback_data=f'event_edit_{event_id}')]
            ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"""
❌ Error Checking Event

There was a problem accessing event #{event_id}.
Error: {str(e)}

Please try again or contact support.
""",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 Back to Event", callback_data=f'event_edit_{event_id}')]
            ])
        )

async def handle_create_session_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle create session button callback."""
    query = update.callback_query
    
    # Extract event_id from callback data
    event_id = data.split('_')[-1]
    
    # Redirect to the session creator
    await show_session_creator(query, event_id)

# ============================================================================
# PHASE 3: SESSION LIFECYCLE CALLBACKS
# ============================================================================

async def handle_session_creation_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle session creation confirmation callback."""
    query = update.callback_query
    user_id = update.effective_user.id
    
    # Extract event_id from callback data
    event_id = int(data.split('_')[-1])
    
    try:
        # Create session from event
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Verify event exists and is published
        event = db_manager.get_event(event_id)
        if not event or event.status != 'published':
            await query.edit_message_text("❌ Event not found or not published")
            return
        
        # Create session
        session = db_manager.create_session_from_event(event_id, 0, user_id)  # chat_id=0 for now
        
        success_message = f"""
🎉 Session Created Successfully!

📊 Session Details:
• Session ID: #{session.id}
• Event: "{event.title}"
• Code: `{session.session_code}`
• Status: Ready to start

🚀 Next Steps:
1. Add me to your group chat as admin
2. Use this command in the group:
   `/session_start session:{session.id}`

Alternative Quick Start:
Use `/session_start event:{event_id}` directly in your group

⚙️ Session Settings:
• Max Teams: {session.settings.get('max_teams', 10)}
• Hint Delay: {session.settings.get('hint_delay_minutes', 5)} minutes
• Auto Progress: {'Yes' if session.settings.get('auto_progress', True) else 'No'}

Ready for adventure! 🏛️
"""
        
        keyboard = [
            [InlineKeyboardButton("📋 Copy Session Command", callback_data=f'copy_session_cmd_{session.id}')],
            [InlineKeyboardButton("⚙️ Session Settings", callback_data=f'session_settings_{session.id}')],
            [InlineKeyboardButton("📊 My Events", callback_data='list_events')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(success_message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"""
❌ Session Creation Failed

There was an error creating the session.
Error: {str(e)}

Please try again or contact support.
""")

async def handle_session_status_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle session status callback."""
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ['administrator', 'creator']:
            await query.answer("❌ Only group administrators can view session status.", show_alert=True)
            return
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user_id} in chat {chat_id}: {e}")
        await query.answer("❌ I need admin permissions to verify your status.", show_alert=True)
        return
    
    # Extract session_id from callback data
    session_id = int(data.split('_')[-1])
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        session = db_manager.get_session_by_id(session_id)
        if not session:
            await query.edit_message_text("❌ Session not found")
            return
        
        # Get session details
        event_version = db_manager.get_event_version(session.event_version_id)
        event_data = event_version.snapshot_data['event']
        teams = db_manager.get_teams(session.id)
        
        # Calculate stats
        active_teams = [t for t in teams if t.status == 'active']
        completed_teams = [t for t in teams if t.status == 'completed']
        
        status_message = f"""
📊 Session Status Report

🎮 Event: "{event_data['title']}"
📊 Session: #{session.id} • {session.status.title()}
🕐 Started: {session.started_at.strftime('%H:%M') if session.started_at else 'Not started'}

👥 Team Statistics:
• Total Teams: {len(teams)}
• Active: {len(active_teams)}
• Completed: {len(completed_teams)}

🏆 Top 3 Teams:
"""
        
        # Add leaderboard
        teams.sort(key=lambda t: t.total_score, reverse=True)
        for i, team in enumerate(teams[:3], 1):
            emoji = "🥇" if i == 1 else "🥈" if i == 2 else "🥉"
            status_emoji = "✅" if team.status == 'completed' else "🎯"
            status_message += f"\n{emoji} {team.name} {status_emoji} - {team.total_score} pts"
        
        if not teams:
            status_message += "\nNo teams have joined yet."
        
        # Build keyboard based on user permissions
        keyboard = [
            [InlineKeyboardButton("🔄 Refresh", callback_data=f'session_status_{session_id}')],
            [InlineKeyboardButton("🏆 Leaderboard", callback_data=f'leaderboard_score_{session_id}'),
             InlineKeyboardButton("📊 Team Progress", callback_data=f'team_progress_{session_id}')]
        ]
        
        # Add admin-only buttons for session creator or super admin
        user_id = update.effective_user.id
        session_creator_id = session.settings.get('creator_id') if session.settings else None
        # Check if user is super admin (Heorhi) or session creator
        heorhi_user_id = 1956170809
        is_admin = user_id == heorhi_user_id or user_id == session_creator_id
        
        # Only show admin controls if session is still running
        if is_admin and session.status == 'running':
            keyboard.extend([
                [InlineKeyboardButton("⏸️ Pause Session", callback_data=f'session_pause_{session_id}')],
                [InlineKeyboardButton("🏁 End Session", callback_data=f'session_end_{session_id}')]
            ])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(status_message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading session status: {str(e)}")

async def handle_session_pause_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle session pause callback."""
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ['administrator', 'creator']:
            await query.answer("❌ Only group administrators can pause sessions.", show_alert=True)
            return
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user_id} in chat {chat_id}: {e}")
        await query.answer("❌ I need admin permissions to verify your status.", show_alert=True)
        return
    
    # Extract session_id from callback data
    session_id = int(data.split('_')[-1])
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        success = db_manager.pause_session(session_id)
        
        if success:
            await query.edit_message_text(f"""
⏸️ Session Paused

Session #{session_id} has been paused successfully.

• Teams can no longer submit answers
• Progress is saved
• You can resume anytime

Resume with: `/session_start session:{session_id}`
""")
        else:
            await query.edit_message_text("❌ Could not pause session")
            
    except Exception as e:
        await query.edit_message_text(f"❌ Error pausing session: {str(e)}")

async def handle_session_end_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle session end callback."""
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ['administrator', 'creator']:
            await query.answer("❌ Only group administrators can manage sessions.", show_alert=True)
            return
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user_id} in chat {chat_id}: {e}")
        await query.answer("❌ I need admin permissions to verify your status.", show_alert=True)
        return
    
    # Extract session_id from callback data
    session_id = int(data.split('_')[-1])
    
    # Confirm end session
    confirm_message = f"""
🏁 End Session #{session_id}?

⚠️ Warning: This will permanently end the session:
• Teams can no longer participate
• Progress will be saved but session cannot be resumed
• Final scores will be recorded

Are you sure?
"""
    
    keyboard = [
        [InlineKeyboardButton("🏁 Yes, End Session", callback_data=f'confirm_end_{session_id}')],
        [InlineKeyboardButton("🔙 Cancel", callback_data=f'session_status_{session_id}')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(confirm_message, reply_markup=reply_markup)

async def handle_confirm_end_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle confirm end session callback."""
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ['administrator', 'creator']:
            await query.answer("❌ Only group administrators can manage sessions.", show_alert=True)
            return
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user_id} in chat {chat_id}: {e}")
        await query.answer("❌ I need admin permissions to verify your status.", show_alert=True)
        return
    
    # Extract session_id from callback data
    session_id = int(data.split('_')[-1])
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Get session details
        session = db_manager.get_session_by_id(session_id)
        if not session:
            await query.answer("❌ Session not found.", show_alert=True)
            return
        
        if session.status in ['finished', 'aborted']:
            await query.answer("❌ Session is already ended.", show_alert=True)
            return
        
        # End the session
        success = db_manager.finish_session(session_id)
        
        if success:
            # Get event details for confirmation
            event_version = db_manager.get_event_version(session.event_version_id)
            event_data = event_version.snapshot_data['event'] if event_version else {}
            
            from datetime import datetime
            
            success_message = f"""
🏁 Session Ended Successfully

✅ Quest session #{session_id} has been ended.

🏛️ Event: {event_data.get('title', 'Unknown')}
📊 Status: Finished
⏰ Ended at: {datetime.now().strftime('%H:%M')}

The quest is now complete. Thank you for playing!
"""
            
            await query.edit_message_text(success_message)
            await query.answer("✅ Session ended successfully!")
            
            logger.info(f"Session #{session_id} ended by admin {user_id} in chat {chat_id}")
        else:
            await query.answer("❌ Failed to end session.", show_alert=True)
            
    except Exception as e:
        logger.error(f"Error ending session {session_id}: {e}")
        await query.answer(f"❌ Error ending session: {str(e)[:100]}", show_alert=True)

# ============================================================================
# PHASE 6: ANALYTICS & LEADERBOARD CALLBACKS
# ============================================================================

async def handle_analytics_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle analytics-related callback queries."""
    query = update.callback_query
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Parse callback data
        parts = data.split('_')
        action = parts[1] if len(parts) > 1 else 'main'
        
        if action == 'refresh':
            # Refresh analytics for specific scope
            scope_id = int(parts[2]) if len(parts) > 2 and parts[2] != '0' else None
            
            if scope_id:
                analytics = db_manager.get_comprehensive_analytics(session_id=scope_id)
                scope_text = f"Session #{scope_id}"
            else:
                analytics = db_manager.get_comprehensive_analytics()
                scope_text = "Global System"
            
            analytics_message = f"""
📊 Analytics Dashboard - {scope_text}

📈 Overview:
• Sessions: {analytics['overview']['total_sessions']}
• Teams: {analytics['overview']['total_teams']} ({analytics['overview']['active_teams']} active)
• Completed: {analytics['overview']['completed_teams']} ({analytics['overview']['completion_rate']:.1%})
• Attempts: {analytics['overview']['total_attempts']} ({analytics['overview']['overall_accuracy']:.1%} accuracy)

🏆 Performance:
• Average Score: {analytics['performance']['average_score']:.1f}
• Average Accuracy: {analytics['performance']['average_accuracy']:.1%}
• Avg Completion: {analytics['performance']['average_completion_time']:.1f} min

📱 Engagement:
• Today: {analytics['engagement']['attempts_today']} attempts
• This Week: {analytics['engagement']['attempts_this_week']} attempts
• Retention: {analytics['engagement']['retention_rate']:.1%}

🔄 Updated: {__import__('datetime').datetime.now().strftime('%H:%M:%S')}
"""
            
            # Add action buttons
            keyboard = [
                [InlineKeyboardButton("🏆 Leaderboards", callback_data=f'leaderboard_menu_{scope_id or 0}')],
                [InlineKeyboardButton("📈 Export Data", callback_data=f'export_menu_{scope_id or 0}')],
                [InlineKeyboardButton("🔄 Refresh", callback_data=f'analytics_refresh_{scope_id or 0}')]
            ]
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(analytics_message, reply_markup=reply_markup)
            
        elif action == 'sessions':
            # Show session selection for analytics
            sessions = db_manager.get_sessions(10)
            
            if not sessions:
                await query.edit_message_text("📊 No sessions found")
                return
            
            session_message = "📊 Select Session for Analytics:\n\n"
            keyboard = []
            
            for session in sessions:
                session_message += f"• Session #{session.id} - {session.status.title()}\n"
                keyboard.append([InlineKeyboardButton(
                    f"📊 Session #{session.id} ({session.status})",
                    callback_data=f'analytics_refresh_{session.id}'
                )])
            
            keyboard.append([InlineKeyboardButton("🔙 Back to Global", callback_data='analytics_refresh_0')])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(session_message, reply_markup=reply_markup)
            
        else:
            await query.edit_message_text("❌ Unknown analytics action")
            
    except Exception as e:
        logger.error(f"Error in analytics callback: {e}")
        await query.edit_message_text("❌ Error loading analytics")

async def handle_leaderboard_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle leaderboard-related callback queries."""
    query = update.callback_query
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Parse callback data: leaderboard_<category>_<session_id> or leaderboard_<session_id>
        parts = data.split('_')
        try:
            if len(parts) == 2:
                # Simple format: leaderboard_<session_id>
                category = 'score'
                session_id = int(parts[1]) if parts[1] != '0' else None
            else:
                # Full format: leaderboard_<category>_<session_id>
                category = parts[1] if len(parts) > 1 else 'score'
                session_id = int(parts[2]) if len(parts) > 2 and parts[2] != '0' else None
            
            logger.info(f"Leaderboard requested for session_id: {session_id}, category: {category}")
        except (ValueError, IndexError) as e:
            logger.error(f"Failed to parse leaderboard callback data '{data}': {e}")
            error_msg = f"❌ Invalid callback data: {data}"
            if query.message.photo:
                await query.message.reply_text(error_msg)
            else:
                await query.edit_message_text(error_msg)
            return
        
        # Handle special cases
        if category == 'menu':
            # Show leaderboard category menu
            keyboard = [
                [InlineKeyboardButton("💰 Score", callback_data=f'leaderboard_score_{session_id or 0}'),
                 InlineKeyboardButton("🎯 Accuracy", callback_data=f'leaderboard_accuracy_{session_id or 0}')],
                [InlineKeyboardButton("⚡ Speed", callback_data=f'leaderboard_speed_{session_id or 0}'),
                 InlineKeyboardButton("🔥 Streak", callback_data=f'leaderboard_streak_{session_id or 0}')],
                [InlineKeyboardButton("🧠 Efficiency", callback_data=f'leaderboard_efficiency_{session_id or 0}')]
            ]
            
            scope_text = f"Session #{session_id}" if session_id else "Global"
            menu_message = f"""
🏆 Leaderboard Categories
📊 Scope: {scope_text}

Choose a ranking category:

💰 Score - Total points earned
🎯 Accuracy - Percentage of correct answers
⚡ Speed - Fastest completion times
🔥 Streak - Consecutive correct answers
🧠 Efficiency - Accuracy per hint ratio
"""
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(menu_message, reply_markup=reply_markup)
            return
        
        elif category == 'refresh':
            # Refresh current leaderboard
            category = parts[2] if len(parts) > 2 else 'score'
            session_id = int(parts[3]) if len(parts) > 3 and parts[3] != '0' else None
        
        # Get leaderboard data
        leaderboard_data = db_manager.get_leaderboard_data(session_id, category, 10)
        
        if not leaderboard_data:
            if query.message.photo:
                await query.message.reply_text("🏆 No teams found for leaderboard")
            else:
                await query.edit_message_text("🏆 No teams found for leaderboard")
            return
        
        # Build simple leaderboard message with timestamp to ensure it's always different
        from datetime import datetime
        refresh_time = datetime.now().strftime("%H:%M:%S")
        scope_text = f"Session #{session_id}" if session_id else "Global"
        
        leaderboard_message = f"""
🏆 Leaderboard
📊 {scope_text}
🕐 Last updated: {refresh_time}

"""
        
        # Add teams with just name and points
        for i, team in enumerate(leaderboard_data, 1):
            position = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            leaderboard_message += f"{position} {team['team_name']} - {team['total_score']} pts\n"
        
        if not leaderboard_data:
            leaderboard_message += "No teams found.\n"
        
        # Simple keyboard with just refresh button
        keyboard = [
            [InlineKeyboardButton("🔄 Refresh", callback_data=f'leaderboard_{session_id or 0}')]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Handle photo messages - send new message instead of editing
        if query.message.photo:
            await query.message.reply_text(leaderboard_message, reply_markup=reply_markup)
        else:
            await query.edit_message_text(leaderboard_message, reply_markup=reply_markup)
        
    except Exception as e:
        logger.error(f"Error in leaderboard callback: {e}")
        # Handle photo messages in error case too
        if query.message.photo:
            await query.message.reply_text("❌ Error loading leaderboard")
        else:
            await query.edit_message_text("❌ Error loading leaderboard")

async def handle_skip_stage_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle skip stage callback queries."""
    query = update.callback_query
    await query.answer()
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Extract team_id and stage_index from callback data: skip_stage_<team_id>_<stage_index>
        parts = data.split('_')
        if len(parts) < 4:
            await query.message.reply_text("❌ Invalid skip request")
            return
            
        team_id = int(parts[2])
        stage_index = int(parts[3])
        
        # Get team and session info
        team = db_manager.get_team(team_id)
        if not team:
            await query.message.reply_text("❌ Team not found")
            return
            
        session = db_manager.get_session_by_id(team.session_id)
        if not session:
            await query.message.reply_text("❌ Session not found")
            return
        
        # Verify the user is part of this team
        user_id = update.effective_user.id
        if not team.members or str(user_id) not in [str(m) for m in team.members]:
            await query.answer("❌ You're not part of this team", show_alert=True)
            return
        
        # Verify this is the current stage (convert order_index to 0-based index)
        current_stage_order_index = team.current_stage_index + 1  # Convert 0-based to 1-based
        if current_stage_order_index != stage_index:
            await query.message.reply_text(f"❌ This stage is no longer active (current: {current_stage_order_index}, requested: {stage_index})")
            return
        
        # Get event version and stages
        event_version = db_manager.get_event_version(session.event_version_id)
        stages = event_version.snapshot_data['stages']
        # Convert order_index (1-based) to array index (0-based)
        stage_array_index = stage_index - 1
        current_stage = stages[stage_array_index] if 0 <= stage_array_index < len(stages) else None
        
        if not current_stage:
            await query.message.reply_text("❌ Stage not found")
            return
        
        # Record skip attempt with 0 points
        db_manager.record_team_attempt(
            team.id, 
            team.current_stage_index,  # Current stage being skipped
            "[SKIPPED]",  # Special marker for skipped stages
            False,  # Not correct since it was skipped
            0  # 0 points for skipped stage
        )
        
        # Skip the stage (advance without points)
        db_manager.advance_team_stage(team.id)
        
        # Send skip confirmation
        skip_message = f"""
⏭️ Stage Skipped

{team.name} has skipped Stage {stage_index}: {current_stage['title']}

📊 No points awarded for skipped stage
🎯 Moving to next challenge...
"""
        
        await query.message.reply_text(skip_message)
        
        # Send next stage if available
        team = db_manager.get_team(team.id)  # Refresh team data
        
        if team.current_stage_index < len(stages):
            next_stage = stages[team.current_stage_index]
            from handlers.command_handlers import send_stage_to_team
            await send_stage_to_team(context.bot, session, team, next_stage)
        else:
            # Quest completed
            await query.message.reply_text(f"""
🎉 Quest Complete!

Congratulations {team.name}! You've completed all stages.

📊 Final Score: {team.total_score} points
🏆 Check the leaderboard to see your final ranking!
""")
            
            # Mark team as completed
            from database.models import Team
            with db_manager.get_session() as db_session:
                team_obj = db_session.query(Team).filter(Team.id == team.id).first()
                if team_obj:
                    team_obj.status = 'completed'
                    db_session.commit()
            
            # Check if all teams completed
            all_teams = db_manager.get_teams(session.id)
            all_completed = all(t.status == 'completed' for t in all_teams)
            
            if all_completed:
                db_manager.update_session_status(session.id, 'completed')
        
    except Exception as e:
        logger.error(f"Error in skip stage callback: {e}")
        await query.message.reply_text(f"❌ Error skipping stage: {str(e)}")

async def handle_hint_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle hint button callback queries."""
    query = update.callback_query
    await query.answer()
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Extract team_id and stage_index from callback data: hint_<team_id>_<stage_index>
        parts = data.split('_')
        if len(parts) < 3:
            await query.message.reply_text("❌ Invalid hint request")
            return
            
        team_id = int(parts[1])
        stage_index = int(parts[2])
        
        # Get team and session info
        team = db_manager.get_team(team_id)
        if not team:
            await query.message.reply_text("❌ Team not found")
            return
            
        session = db_manager.get_session_by_id(team.session_id)
        if not session:
            await query.message.reply_text("❌ Session not found")
            return
        
        # Verify the user is part of this team
        user_id = update.effective_user.id
        if not team.members or str(user_id) not in [str(m) for m in team.members]:
            await query.answer("❌ You're not part of this team", show_alert=True)
            return
        
        # Verify this is the current stage (convert order_index to 0-based index)
        current_stage_order_index = team.current_stage_index + 1  # Convert 0-based to 1-based
        if current_stage_order_index != stage_index:
            await query.message.reply_text(f"❌ This stage is no longer active (current: {current_stage_order_index}, requested: {stage_index})")
            return
        
        # Get event version and current stage
        event_version = db_manager.get_event_version(session.event_version_id)
        stages = event_version.snapshot_data['stages']
        # Convert order_index (1-based) to array index (0-based)
        stage_array_index = stage_index - 1
        current_stage = stages[stage_array_index] if 0 <= stage_array_index < len(stages) else None
        
        if not current_stage:
            await query.message.reply_text("❌ Stage not found")
            return
        
        # Get stage hints
        stage_hints = current_stage.get('hints', [])
        if not stage_hints:
            await query.message.reply_text(f"""
💡 No Hints Available

{team.name}, there are no hints configured for this stage.

🎯 Current Challenge: {current_stage['title']}
💪 Keep trying! You can solve this without hints.
""")
            return
        
        # Check hint delay (first hint is always available)
        hint_delay = current_stage.get('hint_delay_minutes', 5)
        timer_status = db_manager.get_stage_timer_status(team.id, stage_index)
        hints_used = db_manager.get_hints_used(team.id, stage_index)
        
        # First hint is always available, subsequent hints require delay
        if hints_used > 0 and timer_status.get('active'):
            elapsed = timer_status.get('elapsed_minutes', 0)
            if elapsed < hint_delay:
                remaining = hint_delay - elapsed
                await query.message.reply_text(f"""
💡 Next Hint Not Yet Available

{team.name}, additional hints will be available after {hint_delay} minutes.

⏰ Time Elapsed: {elapsed:.1f} minutes
⏰ Next Hint Available: {hint_delay} minutes
💡 Hints Used: {hints_used}/{len(stage_hints)}

🎯 Keep working on the challenge! Next hint coming soon.
""")
                return
        
        # Check if all hints have been used
        if hints_used >= len(stage_hints):
            await query.message.reply_text(f"""
💡 All Hints Used

{team.name}, you've used all {len(stage_hints)} available hints for this stage.

🎯 Current Challenge: {current_stage['title']}
💪 Keep trying! The answer is within reach.
""")
            return
        
        # Provide next hint
        hint_text = stage_hints[hints_used]
        base_points = current_stage.get('base_points', 0)
        hint_penalty = int(base_points * 0.1)  # 10% penalty per hint
        
        # Record hint usage
        hint_result = db_manager.use_hint(team.id, stage_index, hints_used)
        
        if hint_result['success']:
            # Get the updated count from database after recording the hint
            total_hints_used = db_manager.get_hints_used(team.id, stage_index)
            
            await query.message.reply_text(f"""
💡 Hint #{total_hints_used} for {team.name}

🔍 Stage {stage_index}: {current_stage['title']}

💭 Hint: {hint_text}

📊 Hint Impact:
• Cost: -{hint_penalty} points when you answer correctly
• Hints Used: {total_hints_used}/{len(stage_hints)}
• Remaining: {len(stage_hints) - total_hints_used} hints

💪 You're getting closer! Use this clue wisely.
""")
        else:
            await query.message.reply_text(f"""
💡 Hint Error

{team.name}, there was a problem providing the hint. Please try again.
""")
            
    except Exception as e:
        logger.error(f"Error in hint callback: {e}")
        await query.message.reply_text(f"❌ Error getting hint: {str(e)}")

async def handle_export_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle export-related callback queries."""
    query = update.callback_query
    user_id = update.effective_user.id
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Parse callback data
        parts = data.split('_')
        action = parts[1] if len(parts) > 1 else 'menu'
        
        if action == 'menu':
            # Show export options menu
            scope_id = int(parts[2]) if len(parts) > 2 and parts[2] != '0' else None
            
            export_message = f"""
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
                keyboard.append([InlineKeyboardButton(
                    f"📊 Export Session #{scope_id}",
                    callback_data=f'export_session_{scope_id}'
                )])
            else:
                # Show recent sessions for export
                sessions = db_manager.get_sessions(5)
                for session in sessions:
                    keyboard.append([InlineKeyboardButton(
                        f"📊 Export Session #{session.id} ({session.status})",
                        callback_data=f'export_session_{session.id}'
                    )])
            
            keyboard.append([InlineKeyboardButton("🔙 Back", callback_data=f'analytics_refresh_{scope_id or 0}')])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(export_message, reply_markup=reply_markup)
            
        elif action == 'session':
            # Export specific session
            session_id = int(parts[2]) if len(parts) > 2 else None
            
            if not session_id:
                await query.edit_message_text("❌ Invalid session ID")
                return
            
            # Perform export
            export_data = db_manager.export_session_data(session_id)
            
            if 'error' in export_data:
                await query.edit_message_text(f"❌ {export_data['error']}")
                return
            
            # Show export summary
            session_info = export_data['session']
            teams_count = len(export_data['teams'])
            attempts_count = len(export_data['attempts'])
            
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
                [InlineKeyboardButton("📊 View Analytics", callback_data=f'analytics_refresh_{session_id}')],
                [InlineKeyboardButton("🏆 Leaderboard", callback_data=f'leaderboard_score_{session_id}')]
            ]
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(export_summary, reply_markup=reply_markup)
            
        else:
            await query.edit_message_text("❌ Unknown export action")
            
    except Exception as e:
        logger.error(f"Error in export callback: {e}")
        await query.edit_message_text("❌ Error processing export")

# ============================================================================
# ADDITIONAL EVENT MANAGEMENT CALLBACKS
# ============================================================================

async def handle_delete_event_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle event deletion confirmation request."""
    query = update.callback_query
    user_id = update.effective_user.id
    
    # Extract event_id from callback data
    event_id = int(data.split('_')[-1])
    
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
        active_sessions = [s for s in sessions if s.status in ['running', 'paused']]
        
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
            [InlineKeyboardButton("🗑️ Yes, Delete Event", callback_data=f'confirm_delete_{event_id}')],
            [InlineKeyboardButton("🔙 Cancel", callback_data=f'event_edit_{event_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(confirm_message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error preparing deletion: {str(e)}")

async def handle_confirm_delete_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle confirmed event deletion."""
    query = update.callback_query
    user_id = update.effective_user.id
    
    # Extract event_id from callback data
    event_id = int(data.split('_')[-1])
    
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
                [InlineKeyboardButton("📋 My Events", callback_data='list_events')],
                [InlineKeyboardButton("🎯 Create New Event", callback_data='create_event')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(success_message, reply_markup=reply_markup)
        else:
            await query.edit_message_text("❌ Failed to delete event. Please try again.")
            
    except Exception as e:
        await query.edit_message_text(f"❌ Error deleting event: {str(e)}")

async def handle_edit_event_info_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing event title/description."""
    query = update.callback_query
    
    # Extract event_id from callback data
    event_id = int(data.split('_')[-1])
    
    # Set user state for editing
    context.user_data['editing_event'] = True
    context.user_data['edit_event_id'] = event_id
    context.user_data['edit_step'] = 'title'
    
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

async def handle_event_stages_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle event stages management."""
    query = update.callback_query
    
    # Extract event_id from callback data
    event_id = int(data.split('_')[-1])
    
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
                stages_message += f"\n   🎯 {stage.base_points or 50} points • Type: {stage.task_type or 'text'}"
                
                # Add edit button for each stage
                stage_buttons.append([InlineKeyboardButton(f"✏️ Edit Stage {i}", callback_data=f'edit_stage_{event_id}_{stage.id}')])
        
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
        keyboard.extend([
            [InlineKeyboardButton("➕ Add New Stage", callback_data=f'add_stage_{event_id}')],
            [InlineKeyboardButton("🔄 Reorder Stages", callback_data=f'reorder_stages_{event_id}')],
            [InlineKeyboardButton("🔙 Back to Event", callback_data=f'event_edit_{event_id}')]
        ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(stages_message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stages: {str(e)}")

# Removed duplicate function - using the one at the end of file

async def handle_reorder_stages_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle reorder stages callback."""
    query = update.callback_query
    
    # Extract event_id from callback data
    event_id = int(data.split('_')[-1])
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        event = db_manager.get_event(event_id)
        if not event:
            await query.edit_message_text("❌ Event not found")
            return
        
        stages = db_manager.get_stages(event_id)
        
        if len(stages) < 2:
            await query.edit_message_text(f"""
🔄 Stage Reordering

❌ Cannot reorder stages

You need at least 2 stages to reorder them. This event currently has {len(stages)} stage(s).

Add more stages first:
• Use `/add_stage {event_id}` to add stages
• Come back here when you have multiple stages

💡 Tip: Plan your quest flow before adding stages for better organization.
""")
            return
        
        reorder_message = f"""
🔄 Reorder Stages - Event #{event_id}

Event: "{event.title}"
Current Stage Order:

"""
        
        for i, stage in enumerate(stages, 1):
            reorder_message += f"{i}. {stage.title}\n"
            reorder_message += f"    📖 {stage.narrative[:50] + '...' if stage.narrative and len(stage.narrative) > 50 else stage.narrative or 'No description'}\n\n"
        
        reorder_message += "🎯 Use ⬆️⬇️ buttons to reorder stages:\n\n"
        
        keyboard = []
        
        # Create reordering buttons for each stage
        for i, stage in enumerate(stages):
            stage_buttons = []
            
            # Up button (disabled for first stage)
            if i > 0:
                stage_buttons.append(InlineKeyboardButton("⬆️", callback_data=f'move_stage_up_{event_id}_{stage.id}'))
            else:
                stage_buttons.append(InlineKeyboardButton("─", callback_data="disabled"))
            
            # Stage info button
            stage_buttons.append(InlineKeyboardButton(f"{i+1}. {stage.title[:15]}{'...' if len(stage.title) > 15 else ''}", callback_data="stage_info"))
            
            # Down button (disabled for last stage)
            if i < len(stages) - 1:
                stage_buttons.append(InlineKeyboardButton("⬇️", callback_data=f'move_stage_down_{event_id}_{stage.id}'))
            else:
                stage_buttons.append(InlineKeyboardButton("─", callback_data="disabled"))
            
            keyboard.append(stage_buttons)
        
        # Add separator and navigation buttons
        keyboard.append([InlineKeyboardButton("─" * 25, callback_data="separator")])
        keyboard.extend([
            [InlineKeyboardButton("✅ Done Reordering", callback_data=f'event_stages_{event_id}')],
            [InlineKeyboardButton("➕ Add New Stage", callback_data=f'add_stage_{event_id}')],
            [InlineKeyboardButton("🔙 Back to Event", callback_data=f'event_edit_{event_id}')]
        ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(reorder_message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stages: {str(e)}")

async def handle_edit_stages_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle edit stages list callback."""
    query = update.callback_query
    
    # Extract event_id from callback data
    event_id = int(data.split('_')[-1])
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        event = db_manager.get_event(event_id)
        if not event:
            await query.edit_message_text("❌ Event not found")
            return
        
        stages = db_manager.get_stages(event_id)
        
        edit_message = f"""
📝 Edit Stages - Event #{event_id}

Event: "{event.title}"
Total Stages: {len(stages)}

Choose which stage to edit:
"""
        
        keyboard = []
        
        if stages:
            for i, stage in enumerate(stages, 1):
                keyboard.append([InlineKeyboardButton(
                    f"✏️ Edit Stage {i}: {stage.title[:25]}{'...' if len(stage.title) > 25 else ''}", 
                    callback_data=f'edit_stage_{event_id}_{stage.id}'
                )])
        else:
            edit_message += "\nNo stages to edit yet."
        
        # Add navigation buttons
        keyboard.extend([
            [InlineKeyboardButton("➕ Add New Stage", callback_data=f'add_stage_{event_id}')],
            [InlineKeyboardButton("🔙 Back to Stages", callback_data=f'event_stages_{event_id}')]
        ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(edit_message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stages: {str(e)}")

async def handle_edit_single_stage_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing a single stage callback."""
    query = update.callback_query
    
    # Extract event_id and stage_id from callback data
    parts = data.split('_')
    event_id = int(parts[-2])
    stage_id = int(parts[-1])
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(stage_id)
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        event = db_manager.get_event(event_id)
        
        # Get additional stage details for comprehensive display
        materials = stage.materials or {}
        images = materials.get('images', [])
        hints = stage.hints or []
        
        # Show detailed current values for each step
        location_preview = stage.narrative[:80] + '...' if stage.narrative and len(stage.narrative) > 80 else stage.narrative or 'Not set'
        answers_preview = ', '.join(stage.correct_answers[:3]) if stage.correct_answers else 'Not set'
        if stage.correct_answers and len(stage.correct_answers) > 3:
            answers_preview += f' (+{len(stage.correct_answers)-3} more)'
        hints_preview = ', '.join([hint[:20] + '...' if len(hint) > 20 else hint for hint in hints[:2]]) if hints else 'Not set'
        if hints and len(hints) > 2:
            hints_preview += f' (+{len(hints)-2} more)'
        
        edit_message = f"""
✏️ Edit Stage #{stage_id}

Event: "{event.title if event else 'Unknown'}"
Stage: "{stage.title}"

📋 Current Configuration - Click to Edit:

1. 📝 Title: {stage.title}

2. 📍 Location & Description:
{location_preview}

3. ❓ Question/Task: {('Set' if (stage.correct_answers or (stage.narrative and stage.narrative.strip())) else 'Not set')}

4. 🎮 Task Type: {stage.task_type or 'Not set'}

5. ✅ Correct Answers ({len(stage.correct_answers) if stage.correct_answers else 0}):
{answers_preview}

6. 🏆 Points: {stage.base_points or 0}

7. 💡 Hints ({len(hints)}):
{hints_preview}

8. ⏱️ Timer: {stage.time_limit or 'No limit'} {'minutes' if stage.time_limit else ''}

9. 📸 Images: {len(images)} attached

Choose which step to edit:
"""
        
        keyboard = [
            [InlineKeyboardButton("1️⃣ Title", callback_data=f'edit_step_title_{event_id}_{stage_id}'),
             InlineKeyboardButton("2️⃣ Location", callback_data=f'edit_step_narrative_{event_id}_{stage_id}')],
            [InlineKeyboardButton("3️⃣ Question", callback_data=f'edit_step_question_{event_id}_{stage_id}'),
             InlineKeyboardButton("4️⃣ Task Type", callback_data=f'edit_step_task_type_{event_id}_{stage_id}')],
            [InlineKeyboardButton("5️⃣ Answers", callback_data=f'edit_step_answers_{event_id}_{stage_id}'),
             InlineKeyboardButton("6️⃣ Points", callback_data=f'edit_step_points_{event_id}_{stage_id}')],
            [InlineKeyboardButton("7️⃣ Hints", callback_data=f'edit_step_hints_{event_id}_{stage_id}'),
             InlineKeyboardButton("8️⃣ Timer", callback_data=f'edit_step_timer_{event_id}_{stage_id}')],
            [InlineKeyboardButton("9️⃣ Image", callback_data=f'edit_step_image_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🗑️ Delete Stage", callback_data=f'delete_stage_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🔙 Back to Stages", callback_data=f'event_stages_{event_id}')]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(edit_message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stage: {str(e)}")

async def handle_move_stage_up_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle moving a stage up in order."""
    query = update.callback_query
    
    # Extract event_id and stage_id from callback data
    parts = data.split('_')
    event_id = int(parts[-2])
    stage_id = int(parts[-1])
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Move stage up
        success = db_manager.move_stage_up(stage_id)
        
        if success:
            await query.answer("⬆️ Stage moved up!")
            # Refresh the reorder interface
            await handle_reorder_stages_callback(update, context, f'reorder_stages_{event_id}')
        else:
            await query.answer("❌ Cannot move stage up")
        
    except Exception as e:
        await query.answer(f"❌ Error: {str(e)}")

async def handle_move_stage_down_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle moving a stage down in order."""
    query = update.callback_query
    
    # Extract event_id and stage_id from callback data
    parts = data.split('_')
    event_id = int(parts[-2])
    stage_id = int(parts[-1])
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Move stage down
        success = db_manager.move_stage_down(stage_id)
        
        if success:
            await query.answer("⬇️ Stage moved down!")
            # Refresh the reorder interface
            await handle_reorder_stages_callback(update, context, f'reorder_stages_{event_id}')
        else:
            await query.answer("❌ Cannot move stage down")
        
    except Exception as e:
        await query.answer(f"❌ Error: {str(e)}")

async def handle_list_stages_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle list stages (view event) callback."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id from callback data
    event_id = data.split('_')[-1]
    
    try:
        from database.db_manager import DatabaseManager
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        
        db_manager = DatabaseManager()
        
        # Get event
        event = db_manager.get_event(int(event_id))
        if not event:
            await query.edit_message_text("❌ Event not found")
            return
        
        # Get stages
        stages = db_manager.get_stages(int(event_id))
        
        if not stages:
            stages_text = f"""
👁️ Viewing Event #{event_id}

Event: "{event.title}"
Status: {event.status.title()}

📭 No stages configured yet.

"""
            
            keyboard = [
                [InlineKeyboardButton("🔙 Back to Events", callback_data='list_events')]
            ]
        else:
            # Calculate totals
            total_points = sum(stage.base_points or 0 for stage in stages)
            
            if event.status == 'published':
                # Read-only view for published events
                stages_text = f"""
👁️ Viewing Published Event #{event_id}

Event: "{event.title}"
Mode: {event.mode.title()}
Status: {event.status.title()} (Locked) • {len(stages)} stages

📋 Stage List:

"""
                
                keyboard = []
                
                for stage in stages:
                    # Task type emoji
                    type_emoji = "🤖" if stage.task_type == "auto" else "👤" if stage.task_type == "manual" else "🔄"
                    
                    # Status emoji  
                    status_emoji = "✅" if stage.correct_answers and len(stage.correct_answers) > 0 else "🚧"
                    
                    # Answer count
                    answer_count = len(stage.correct_answers) if stage.correct_answers else 0
                    
                    stages_text += f"""
{stage.order_index}. {type_emoji} {stage.title} ({stage.task_type.title()})
   {stage.narrative[:60]}{"..." if len(stage.narrative) > 60 else ""}
   {status_emoji} Ready • {stage.base_points or 0} pts • {answer_count} answers

"""
                
                stages_text += f"""
📊 Total: {total_points} points, {len(stages)} stages

⚠️ This event is published and cannot be edited.
You can only view, copy, or delete it.
"""
                
                # Read-only buttons for published events
                keyboard.extend([
                    [InlineKeyboardButton("📋 Copy Event", callback_data=f'copy_event_{event_id}')],
                    [InlineKeyboardButton("📤 Export Event", callback_data=f'export_quest_button_{event_id}')],
                    [InlineKeyboardButton("🗑️ Delete Event", callback_data=f'delete_event_{event_id}')],
                    [InlineKeyboardButton("🔙 Back to Events", callback_data='list_events')]
                ])
                
            else:
                # Editable view for draft events
                stages_text = f"""
🏗️ Stages for Event #{event_id}

Event: "{event.title}"
Mode: {event.mode.title()}
Status: {event.status.title()} ({len(stages)} stages)

📋 Stage List:

"""
                
                keyboard = []
                
                for stage in stages:
                    # Task type emoji
                    type_emoji = "🤖" if stage.task_type == "auto" else "👤" if stage.task_type == "manual" else "🔄"
                    
                    # Status emoji  
                    status_emoji = "✅" if stage.correct_answers and len(stage.correct_answers) > 0 else "🚧"
                    
                    # Answer count
                    answer_count = len(stage.correct_answers) if stage.correct_answers else 0
                    
                    stages_text += f"""
{stage.order_index}. {type_emoji} {stage.title} ({stage.task_type.title()})
   {stage.narrative[:60]}{"..." if len(stage.narrative) > 60 else ""}
   {status_emoji} Ready • {stage.base_points or 0} pts • {answer_count} answers

"""
                    
                    # Add edit button for each stage
                    keyboard.append([
                        InlineKeyboardButton(f"✏️ Edit Stage {stage.order_index}", callback_data=f'edit_stage_{event_id}_{stage.id}'),
                        InlineKeyboardButton(f"📋 Copy", callback_data=f'duplicate_stage_{event_id}_{stage.id}')
                    ])
                
                stages_text += f"""
📊 Total: {total_points} points, {len(stages)} stages
"""
                
                # Add management buttons for draft events
                keyboard.extend([
                    [InlineKeyboardButton("➕ Add New Stage", callback_data=f'add_stage_{event_id}')],
                    [InlineKeyboardButton("🔄 Reorder Stages", callback_data=f'reorder_stages_{event_id}')],
                    [InlineKeyboardButton("📤 Publish Event", callback_data=f'publish_event_{event_id}')],
                    [InlineKeyboardButton("🔙 Back to Events", callback_data='list_events')]
                ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(stages_text, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stages: {str(e)}")
        logger.error(f"Error loading stages for event {event_id}: {e}")

# ============================================================================
# PHASE 7: EVENT SELECTION AND CONFIRMATION CALLBACKS
# ============================================================================

async def handle_events_page_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle pagination for events menu."""
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ['administrator', 'creator']:
            await query.answer("❌ Only group administrators can start quest sessions.", show_alert=True)
            return
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user_id} in chat {chat_id}: {e}")
        await query.answer("❌ I need admin permissions to verify your status.", show_alert=True)
        return
    
    await query.answer()
    
    logger.info(f"📄 Events page callback: {data}")
    
    try:
        # Extract page number
        page = int(data.split('_')[-1])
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

async def handle_select_event_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle event selection from the menu."""
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ['administrator', 'creator']:
            await query.answer("❌ Only admins can start games", show_alert=True)
            return
    except Exception:
        await query.answer("❌ Admin permission check failed", show_alert=True)
        return
    
    # Extract event and version IDs
    parts = data.split('_')
    event_id = int(parts[2])
    event_version_id = int(parts[3])
    
    try:
        from database.db_manager import DatabaseManager
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        
        db_manager = DatabaseManager()
        
        # Get event and version details
        event = db_manager.get_event(event_id)
        event_version = db_manager.get_event_version(event_version_id)
        
        if not event or not event_version:
            await query.answer("❌ Event not found", show_alert=True)
            return
        
        # Show confirmation dialog
        event_data = event_version.snapshot_data['event']
        stages = event_version.snapshot_data['stages']
        
        # Get group participants using PlayerService
        try:
            from services.player_service import PlayerService
            
            estimated_participants, admin_names, total_members = await PlayerService.get_group_participants(
                context.bot, chat_id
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
                InlineKeyboardButton("✅ Start", callback_data=f"confirm_start_{event_id}_{event_version_id}"),
                InlineKeyboardButton("↩️ Back", callback_data="events_page_0")
            ],
            [InlineKeyboardButton("✖️ Cancel", callback_data="cancel_event_selection")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.answer(f"❌ Error: {str(e)}", show_alert=True)

async def handle_confirm_start_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle confirmation to start the selected event."""
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    logger.info(f"🎯 Confirm start callback: {data} from user {user_id} in chat {chat_id}")
    
    # First check if bot is admin in this group (required to check user status)
    try:
        bot_member = await context.bot.get_chat_member(chat_id, context.bot.id)
        logger.info(f"🤖 Bot status in chat {chat_id}: {bot_member.status}")
        
        if bot_member.status not in ['administrator', 'creator']:
            logger.warning(f"❌ Bot is not admin in chat {chat_id} (status: {bot_member.status})")
            await query.answer("❌ I need to be an admin in this group to start games. Please make me an admin first.", show_alert=True)
            return
    except Exception as e:
        logger.error(f"Bot admin check failed in chat {chat_id}: {e}")
        await query.answer("❌ I need admin permissions to start games. Please make me an admin in this group.", show_alert=True)
        return
    
    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        logger.info(f"🔍 User {user_id} status in chat {chat_id}: {chat_member.status}")
        
        if chat_member.status not in ['administrator', 'creator']:
            logger.warning(f"❌ User {user_id} is not admin (status: {chat_member.status})")
            await query.answer("❌ Only group administrators can start games", show_alert=True)
            return
        
        logger.info(f"✅ User {user_id} confirmed as admin (status: {chat_member.status})")
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user_id} in chat {chat_id}: {e}")
        await query.answer("❌ I need admin permissions to verify your status. Please make me an admin in this group.", show_alert=True)
        return
    
    # Extract event and version IDs
    try:
        parts = data.split('_')
        event_id = int(parts[2])
        event_version_id = int(parts[3])
        logger.info(f"🎯 Parsed IDs: event_id={event_id}, event_version_id={event_version_id}")
    except (ValueError, IndexError) as e:
        logger.error(f"Error parsing callback data: {data}, error: {e}")
        await query.answer("❌ Invalid event data", show_alert=True)
        return
    
    try:
        from database.db_manager import DatabaseManager
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        
        db_manager = DatabaseManager()
        
        # Get event and version details
        event = db_manager.get_event(event_id)
        event_version = db_manager.get_event_version(event_version_id)
        
        if not event or not event_version:
            await query.answer("❌ Event not found", show_alert=True)
            return
        
        # Create session in 'voting' status
        session = db_manager.create_session_from_event(event_id, chat_id, user_id)
        # Set session status to 'voting' instead of 'ready'
        db_manager.update_session_status(session.id, 'voting')
        
        # Get event details
        event_data = event_version.snapshot_data['event']
        stages = event_version.snapshot_data['stages']
        
        # Get group participants using PlayerService
        try:
            from services.player_service import PlayerService
            
            estimated_participants, admin_names, total_members = await PlayerService.get_group_participants(
                context.bot, chat_id
            )
            
            participants_text = f"\n👥 Participants ready: 0 players\n"
            
        except Exception as e:
            logger.error(f"Error loading participants: {e}")
            participants_text = "\n👥 Participants ready: 0 players\n"
        
        # Update message to show voting phase
        message = f"""🗳️ Quest Voting Started!

🏛️ {event_data['title']} v{event_version.version}
📊 Session #{session.id}
🎯 {len(stages)} challenges{participants_text}
⏰ Vote to participate in this quest!

Everyone who wants to play should vote below.
Only voters will become players when quest starts.
"""
        
        keyboard = [
            [InlineKeyboardButton("🎮 I want to play!", callback_data=f'vote_participate_{session.id}')],
            [InlineKeyboardButton("📊 See votes", callback_data=f'show_votes_{session.id}')],
            [InlineKeyboardButton("🚀 Start quest now", callback_data=f'force_start_{session.id}')],
            [InlineKeyboardButton("🛑 Cancel quest", callback_data=f'cancel_quest_{session.id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
        # Send additional message with sticker voting instruction
        await context.bot.send_message(
            chat_id=chat_id,
            text=f"""💡 Alternative voting methods:
• Use buttons above ⬆️
• React with stickers: 👍 = participate, 👎 = skip
• Or type: "I want to play" / "Skip this quest"

⏰ Voting is open! Admin can start the quest anytime."""
        )
        
        # Log the voting session creation
        logger.info(f"Started voting for session #{session.id} for event #{event_id} in group {chat_id} by user {user_id}")
        
    except Exception as e:
        logger.error(f"Error starting voting session: {e}")
        await query.answer(f"❌ Error: {str(e)}", show_alert=True)

async def handle_cancel_event_selection_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle cancellation of event selection."""
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ['administrator', 'creator']:
            await query.answer("❌ Only group administrators can start quest sessions.", show_alert=True)
            return
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user_id} in chat {chat_id}: {e}")
        await query.answer("❌ I need admin permissions to verify your status.", show_alert=True)
        return
    
    await query.answer("Event selection cancelled")
    await query.edit_message_text("❌ Event selection cancelled.")

async def handle_copy_event_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle copying an event."""
    query = update.callback_query
    user_id = update.effective_user.id
    
    # Extract event_id from callback data
    event_id = int(data.split('_')[-1])
    
    try:
        from database.db_manager import DatabaseManager
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        
        db_manager = DatabaseManager()
        
        # Get original event
        original_event = db_manager.get_event(event_id)
        if not original_event:
            await query.answer("❌ Event not found", show_alert=True)
            return
        
        # For published events, anyone can copy
        # For draft events, only creator can copy
        if original_event.status == 'draft' and original_event.creator_id != user_id:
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
            [InlineKeyboardButton("✏️ Edit New Event", callback_data=f'event_edit_{new_event.id}')],
            [InlineKeyboardButton("📋 My Events", callback_data='list_events')],
            [InlineKeyboardButton("🔙 Back to Original", callback_data=f'event_edit_{event_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(success_message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.answer(f"❌ Error copying event: {str(e)}", show_alert=True)
        logger.error(f"Error copying event {event_id}: {e}")

async def handle_session_quick_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle session quick start callback."""
    query = update.callback_query
    user_id = update.effective_user.id
    
    # Extract event_id from callback data
    event_id = int(data.split('_')[-1])
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Verify event exists and is published
        event = db_manager.get_event(event_id)
        if not event:
            await query.edit_message_text("❌ Event not found.")
            return
        
        if event.status != 'published':
            await query.edit_message_text("❌ Event must be published before creating sessions.")
            return
        
        # Create session with default settings
        session = db_manager.create_session_from_event(event_id, 0, user_id)  # chat_id=0 for now
        
        success_message = f"""
🎮 Session Created Successfully!

📊 Session Details:
• Session ID: #{session.id}
• Event: "{event.title}"
• Status: Ready to start
• Settings: Quick Start (Default)

🚀 Next Steps:
1. Add me to your group chat as admin
2. Use this command in the group:
   `/session_start session:{session.id}`

Alternative Quick Start:
Use `/session_start event:{event_id}` directly in your group

⚙️ Default Settings:
• Max Teams: {session.settings.get('max_teams', 10)}
• Hint Delay: {session.settings.get('hint_delay_minutes', 5)} minutes
• Auto Progress: {'Yes' if session.settings.get('auto_progress', True) else 'No'}
• Time Limit: {session.settings.get('time_limit_per_stage') or 'None'}

🎯 Your session is ready to go!
"""
        
        keyboard = [
            [InlineKeyboardButton("📋 Copy Session Command", callback_data=f'copy_session_cmd_{session.id}')],
            [InlineKeyboardButton("⚙️ Session Settings", callback_data=f'session_settings_{session.id}')],
            [InlineKeyboardButton("📊 Session Status", callback_data=f'session_status_{session.id}')],
            [InlineKeyboardButton("📋 My Events", callback_data='list_events')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(success_message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"""
❌ Session Creation Failed

There was an error creating the session.
Error: {str(e)}

Please try again or contact support.
""")

async def handle_session_custom_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle session custom settings callback."""
    query = update.callback_query
    
    # Extract event_id from callback data
    event_id = data.split('_')[-1]
    
    custom_message = f"""
⚙️ Custom Session Settings - Event #{event_id}

🔧 Configure Your Session:

Team Settings:
• Max Teams: 1-20 (default: 10)
• Team Size: 1-8 players (default: 4)
• Late Join: Allow/Disable (default: Allow)

Game Flow:
• Auto Progress: On/Off (default: On)
• Hint Delay: 1-60 minutes (default: 5)
• Stage Time Limit: None/Custom (default: None)

Scoring:
• Base Points: 50-500 per stage (default: 100)
• Time Bonus: On/Off (default: On)
• Hint Penalty: 5-50 points (default: 10)

🔧 Coming Soon!
Custom session configuration interface is under development.

For now, use Quick Start with default settings.
"""
    
    keyboard = [
        [InlineKeyboardButton("🏃 Use Quick Start Instead", callback_data=f'session_quick_{event_id}')],
        [InlineKeyboardButton("🔙 Back to Session Options", callback_data=f'create_session_{event_id}')]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(custom_message, reply_markup=reply_markup)

async def handle_session_schedule_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle session schedule later callback."""
    query = update.callback_query
    
    # Extract event_id from callback data
    event_id = data.split('_')[-1]
    
    schedule_message = f"""
📅 Schedule Session - Event #{event_id}

🕐 Schedule Options:

Quick Schedule:
• Start in 1 hour
• Start at specific time today
• Start tomorrow morning (9:00)

Custom Schedule:
• Pick date and time
• Set reminder notifications
• Auto-start at scheduled time

📋 Requirements:
• Event must be published ✅
• Bot must be admin in target group
• Participants get advance notice

🔧 Coming Soon!
Session scheduling interface is under development.

For now, create the session and start it manually when ready.
"""
    
    keyboard = [
        [InlineKeyboardButton("🏃 Create Session Now", callback_data=f'session_quick_{event_id}')],
        [InlineKeyboardButton("🔙 Back to Session Options", callback_data=f'create_session_{event_id}')]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(schedule_message, reply_markup=reply_markup)

# ============================================================================
# WORKFLOW CONFIRMATION CALLBACKS
# ============================================================================

async def handle_confirm_event_create_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle event creation confirmation."""
    query = update.callback_query
    await query.answer()
    
    try:
        from handlers.message_handlers import create_event_from_data
        await create_event_from_data(update, context)
    except Exception as e:
        await query.edit_message_text(f"❌ Error creating event: {str(e)}")

async def handle_cancel_event_create_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle event creation cancellation."""
    query = update.callback_query
    await query.answer()
    
    # Clear user state
    context.user_data.clear()
    
    await query.edit_message_text("""
❌ Event Creation Cancelled

The event creation process has been cancelled.
All entered data has been cleared.

Use /create_event to start over or /start to return to the main menu.
""")

async def handle_edit_event_draft_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle editing event draft details."""
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text("""
✏️ Edit Event Details

Sorry, editing workflow is not yet implemented.
For now, please:

1. Click "Cancel" to abort
2. Use /create_event to start over with new details

This feature will be added in a future update.
""")

async def handle_confirm_stage_create_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle stage creation confirmation."""
    query = update.callback_query
    await query.answer()
    
    try:
        from handlers.message_handlers import create_stage_from_data
        await create_stage_from_data(update, context)
    except Exception as e:
        await query.edit_message_text(f"❌ Error creating stage: {str(e)}")

async def handle_cancel_stage_create_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle stage creation cancellation."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id from callback data
    event_id = data.split('_')[-1]
    
    # Clear user state
    context.user_data.clear()
    
    message = f"""
❌ Stage Creation Cancelled

The stage creation process has been cancelled.
All entered data has been cleared.

What would you like to do next?
"""
    
    keyboard = [
        [InlineKeyboardButton("➕ Add Another Stage", callback_data=f'add_stage_{event_id}')],
        [InlineKeyboardButton("🏗️ View Stages", callback_data=f'event_stages_{event_id}')],
        [InlineKeyboardButton("📋 Back to Events", callback_data='list_events')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(message, reply_markup=reply_markup)

async def handle_edit_stage_draft_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing stage draft details."""
    query = update.callback_query
    await query.answer()
    
    event_id = data.split('_')[-1]
    
    message = f"""
✏️ Edit Stage Details

Sorry, editing workflow is not yet implemented.
For now, please:

1. Click "Cancel" to abort this stage
2. Use the "Add Another Stage" button to create a new stage

This feature will be added in a future update.
"""
    
    keyboard = [
        [InlineKeyboardButton("❌ Cancel Stage", callback_data=f'cancel_stage_create_{event_id}')],
        [InlineKeyboardButton("➕ Add New Stage", callback_data=f'add_stage_{event_id}')],
        [InlineKeyboardButton("📋 Back to Events", callback_data='list_events')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(message, reply_markup=reply_markup)

async def handle_mode_selection_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle quest mode selection callback."""
    query = update.callback_query
    await query.answer()
    
    # Extract mode from callback data
    mode = data.split('_')[1]  # mode_auto -> auto
    
    # Store mode and move to confirmation
    user_data = context.user_data
    user_data['event_mode'] = mode
    user_data['event_step'] = 'confirm'
    
    # Show summary and confirm
    title = user_data['event_title']
    description = user_data['event_description']
    
    mode_descriptions = {
        'auto': '🤖 Automatic text/number checking',
        'manual': '👤 Admin approves each answer',
        'mixed': '🔄 Some auto, some manual stages'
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
        [InlineKeyboardButton("✅ Yes, Create Event", callback_data='confirm_event_create')],
        [InlineKeyboardButton("❌ Cancel", callback_data='cancel_event_create')],
        [InlineKeyboardButton("✏️ Edit Details", callback_data='edit_event_draft')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(summary, reply_markup=reply_markup)

# ============================================================================
# STAGE EDITING CALLBACKS
# ============================================================================

async def handle_edit_stage_title_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing stage title and description."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        message = f"""
📝 Edit Title & Description - Stage #{stage_id}

Current Title: {stage.title}
Current Description: {stage.narrative[:200] + '...' if stage.narrative and len(stage.narrative) > 200 else stage.narrative or 'No description'}

Available Actions:
"""
        
        keyboard = [
            [InlineKeyboardButton("✏️ Edit Title", callback_data=f'edit_field_title_{event_id}_{stage_id}')],
            [InlineKeyboardButton("📖 Edit Description", callback_data=f'edit_field_narrative_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🔙 Back to Stage Editor", callback_data=f'edit_stage_{event_id}_{stage_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stage: {str(e)}")

async def handle_edit_stage_task_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing stage task and answers."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        answers_count = len(stage.correct_answers) if stage.correct_answers else 0
        
        message = f"""
❓ Edit Task & Answers - Stage #{stage_id}

Current Type: {stage.task_type or 'text'}
Current Answers: {answers_count} configured

Available Actions:
"""
        
        keyboard = [
            [InlineKeyboardButton("🎮 Change Task Type", callback_data=f'edit_field_task_type_{event_id}_{stage_id}')],
            [InlineKeyboardButton("✏️ Edit Answers", callback_data=f'edit_field_answers_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🔙 Back to Stage Editor", callback_data=f'edit_stage_{event_id}_{stage_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stage: {str(e)}")

async def handle_edit_stage_scoring_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing stage scoring and points."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        message = f"""
🏆 Edit Scoring & Points - Stage #{stage_id}

Current Base Points: {stage.base_points or 50}
Scoring Rules: {len(stage.scoring_rules) if stage.scoring_rules else 0} configured

Available Actions:
"""
        
        keyboard = [
            [InlineKeyboardButton("💰 Edit Base Points", callback_data=f'edit_field_points_{event_id}_{stage_id}')],
            [InlineKeyboardButton("⚡ Edit Scoring Rules", callback_data=f'edit_field_scoring_rules_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🔙 Back to Stage Editor", callback_data=f'edit_stage_{event_id}_{stage_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stage: {str(e)}")

async def handle_edit_stage_hints_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing stage hints."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        hints_count = len(stage.hints) if stage.hints else 0
        
        message = f"""
💡 Edit Hints - Stage #{stage_id}

Current Hints: {hints_count} configured
Hint Schedule: {'Configured' if stage.hint_schedule else 'Not set'}

Hint System:
• Players can request hints during gameplay
• Each hint reduces final score
• Progressive hints guide players to solution

Available Actions:
"""
        
        keyboard = [
            [InlineKeyboardButton("✏️ Edit Hints", callback_data=f'edit_field_hints_{event_id}_{stage_id}')],
            [InlineKeyboardButton("⏰ Edit Hint Schedule", callback_data=f'edit_field_hint_schedule_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🔙 Back to Stage Editor", callback_data=f'edit_stage_{event_id}_{stage_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stage: {str(e)}")

async def handle_edit_stage_timers_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing stage timers."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        time_limit = stage.time_limit or 'No limit'
        
        message = f"""
⏱️ Edit Timers - Stage #{stage_id}

Current Time Limit: {time_limit} {'minutes' if isinstance(time_limit, int) else ''}
Timeout Action: {stage.timeout_action or 'stay'}

Timer Features:
• Set stage completion deadlines
• Configure automatic actions on timeout
• Add pressure and excitement to gameplay

Available Actions:
"""
        
        keyboard = [
            [InlineKeyboardButton("⏰ Set Time Limit", callback_data=f'edit_field_time_limit_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🎯 Timeout Action", callback_data=f'edit_field_timeout_action_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🔙 Back to Stage Editor", callback_data=f'edit_stage_{event_id}_{stage_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stage: {str(e)}")

async def handle_edit_stage_materials_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing stage materials (images, files)."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        has_materials = stage.materials and stage.materials.get('images')
        images_count = len(stage.materials.get('images', [])) if stage.materials else 0
        
        message = f"""
📎 Edit Materials - Stage #{stage_id}

Current Images: {images_count} attached
Status: {'✅ Has materials' if has_materials else '❌ No materials'}

Materials Support:
• Upload images to help players
• Images shown when stage starts
• Visual clues and context

Available Actions:
"""
        
        keyboard = [
            [InlineKeyboardButton("📸 Upload New Image", callback_data=f'upload_stage_image_{event_id}_{stage_id}')],
        ]
        
        if has_materials:
            keyboard.append([InlineKeyboardButton("🗑️ Remove Images", callback_data=f'remove_stage_images_{event_id}_{stage_id}')])
            keyboard.append([InlineKeyboardButton("👁️ View Current Images", callback_data=f'view_stage_images_{event_id}_{stage_id}')])
        
        keyboard.append([InlineKeyboardButton("🔙 Back to Stage Editor", callback_data=f'edit_stage_{event_id}_{stage_id}')])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stage: {str(e)}")

async def handle_delete_stage_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle delete stage confirmation."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        event = db_manager.get_event(int(event_id))
        
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        message = f"""
🗑️ Delete Stage Confirmation

⚠️ WARNING: This action cannot be undone!

Event: {event.title if event else 'Unknown'}
Stage to Delete: #{stage_id} - "{stage.title}"
Order: #{stage.order_index}

This will:
• Permanently delete the stage
• Remove all stage data (answers, hints, images)
• Reorder remaining stages automatically

Are you sure you want to delete this stage?
"""
        
        keyboard = [
            [InlineKeyboardButton("⚠️ Yes, Delete Stage", callback_data=f'confirm_delete_stage_{event_id}_{stage_id}')],
            [InlineKeyboardButton("❌ Cancel", callback_data=f'edit_stage_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🔙 Back to Stages", callback_data=f'event_stages_{event_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stage: {str(e)}")

async def handle_confirm_delete_stage_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle confirmed stage deletion."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        stage_title = stage.title
        
        # Delete the stage
        success = db_manager.delete_stage(int(stage_id))
        
        if success:
            message = f"""
✅ Stage Deleted Successfully

Deleted Stage: "{stage_title}"
Event: #{event_id}

The stage has been permanently removed and remaining stages have been reordered.

What would you like to do next?
"""
            
            keyboard = [
                [InlineKeyboardButton("🏗️ View Remaining Stages", callback_data=f'event_stages_{event_id}')],
                [InlineKeyboardButton("➕ Add New Stage", callback_data=f'add_stage_{event_id}')],
                [InlineKeyboardButton("📋 Back to Events", callback_data='list_events')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(message, reply_markup=reply_markup)
        else:
            await query.edit_message_text("❌ Failed to delete stage. Please try again.")
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error deleting stage: {str(e)}")

# ============================================================================
# STAGE MATERIALS MANAGEMENT CALLBACKS
# ============================================================================

async def handle_view_stage_images_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle viewing current stage images."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        materials = stage.materials or {}
        images = materials.get('images', [])
        
        if not images:
            await query.edit_message_text("""
❌ No Images Found

This stage doesn't have any attached images.

Use the "Upload New Image" button to add images to this stage.
""")
            return
        
        # Send each image
        for i, image in enumerate(images, 1):
            file_id = image.get('file_id')
            caption = image.get('caption', '')
            
            if file_id:
                try:
                    await query.message.reply_photo(
                        photo=file_id,
                        caption=f"📸 Stage Image {i}/{len(images)}\n\n{caption}" if caption else f"📸 Stage Image {i}/{len(images)}"
                    )
                except Exception as e:
                    await query.message.reply_text(f"❌ Failed to display image {i}: {str(e)}")
        
        # Show management options
        message = f"""
👁️ Stage Images Displayed

Stage: #{stage_id}
Images: {len(images)} displayed above

Management Options:
"""
        
        keyboard = [
            [InlineKeyboardButton("📸 Upload New Image", callback_data=f'upload_stage_image_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🗑️ Remove All Images", callback_data=f'remove_stage_images_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🔙 Back to Materials", callback_data=f'edit_stage_materials_{event_id}_{stage_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error viewing images: {str(e)}")

async def handle_remove_stage_images_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle removing stage images confirmation."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        materials = stage.materials or {}
        images = materials.get('images', [])
        
        if not images:
            await query.edit_message_text("""
❌ No Images to Remove

This stage doesn't have any attached images.
""")
            return
        
        message = f"""
🗑️ Remove Stage Images

⚠️ WARNING: This action cannot be undone!

Stage: #{stage_id} - "{stage.title}"
Images to Remove: {len(images)} images

This will:
• Permanently delete all attached images
• Remove image data from the stage
• Images will no longer be shown to players

Are you sure you want to remove all images?
"""
        
        keyboard = [
            [InlineKeyboardButton("⚠️ Yes, Remove All Images", callback_data=f'confirm_remove_images_{event_id}_{stage_id}')],
            [InlineKeyboardButton("❌ Cancel", callback_data=f'edit_stage_materials_{event_id}_{stage_id}')],
            [InlineKeyboardButton("👁️ View Images First", callback_data=f'view_stage_images_{event_id}_{stage_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading images: {str(e)}")

async def handle_upload_stage_image_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle uploading new stage image."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    # Set user state for image upload
    context.user_data['editing_stage_image'] = True
    context.user_data['editing_stage_id'] = int(stage_id)
    context.user_data['editing_event_id'] = int(event_id)
    
    message = f"""
📸 Upload Stage Image

Stage: #{stage_id}

Instructions:
1. Send a photo to add it to this stage
2. Add a caption to your photo for additional context (optional)
3. Or type "cancel" to abort

💡 Tips:
• Images will be shown when teams reach this stage
• Maximum file size: 20MB
• Supported formats: JPG, PNG, GIF, WebP
• You can add multiple images to one stage

Ready to upload? Send your photo now!
"""
    
    keyboard = [
        [InlineKeyboardButton("❌ Cancel Upload", callback_data=f'edit_stage_materials_{event_id}_{stage_id}')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(message, reply_markup=reply_markup)

async def handle_confirm_remove_images_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle confirmed image removal."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        materials = stage.materials or {}
        images = materials.get('images', [])
        images_count = len(images)
        
        if not images:
            await query.edit_message_text("❌ No images to remove")
            return
        
        # Remove all images by updating materials to empty
        empty_materials = {}
        success = db_manager.update_stage_materials(int(stage_id), empty_materials)
        
        if success:
            message = f"""
✅ Images Removed Successfully

Stage: #{stage_id}
Removed: {images_count} images

All images have been permanently removed from this stage.
Players will no longer see any images when they reach this stage.

What would you like to do next?
"""
            
            keyboard = [
                [InlineKeyboardButton("📸 Upload New Image", callback_data=f'upload_stage_image_{event_id}_{stage_id}')],
                [InlineKeyboardButton("🔙 Back to Materials", callback_data=f'edit_stage_materials_{event_id}_{stage_id}')],
                [InlineKeyboardButton("✏️ Back to Stage Editor", callback_data=f'edit_stage_{event_id}_{stage_id}')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(message, reply_markup=reply_markup)
        else:
            await query.edit_message_text("❌ Failed to remove images. Please try again.")
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error removing images: {str(e)}")

# ============================================================================
# INDIVIDUAL STEP EDITING CALLBACKS (9 STEPS)
# ============================================================================

async def handle_edit_step_title_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing step 1 - Title."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    # Clear any conflicting user states first
    context.user_data.clear()
    
    # Set user state for title editing
    context.user_data['editing_field'] = 'title'
    context.user_data['editing_stage_id'] = int(stage_id)
    context.user_data['editing_event_id'] = int(event_id)
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        message = f"""
📝 Edit Step 1: Title

Current Title: {stage.title}

Instructions:
Send a new title for this stage or type "cancel" to abort.

Examples:
• "Cathedral Square Challenge"
• "Old Town Mystery"
• "Uzupis Adventure"

Tips:
• Keep it short and memorable
• Use descriptive names
• Avoid special characters
"""
        
        keyboard = [
            [InlineKeyboardButton("❌ Cancel", callback_data=f'edit_stage_{event_id}_{stage_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")

async def handle_edit_step_narrative_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing step 2 - Location & Description."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    # Clear any conflicting user states first
    context.user_data.clear()
    
    # Set user state for narrative editing
    context.user_data['editing_field'] = 'narrative'
    context.user_data['editing_stage_id'] = int(stage_id)
    context.user_data['editing_event_id'] = int(event_id)
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        message = f"""
📍 Edit Step 2: Location & Description

Current Description: {stage.narrative or 'Not set'}

Instructions:
Send a new location description or type "cancel" to abort.

Examples:
• "Go to Cathedral Square. Find the monument with three crosses."
• "Visit the Uzupis Republic sign. Look for the angel statue."
• "Head to the Gediminas Tower. Count the windows on the main facade."

Tips:
• Be specific about the location
• Include clear directions
• Tell players what to look for
"""
        
        keyboard = [
            [InlineKeyboardButton("❌ Cancel", callback_data=f'edit_stage_{event_id}_{stage_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")

async def handle_edit_step_question_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing step 3 - Question."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    # Clear any conflicting user states first
    context.user_data.clear()
    
    # Set user state for question editing
    context.user_data['editing_field'] = 'question'
    context.user_data['editing_stage_id'] = int(stage_id)
    context.user_data['editing_event_id'] = int(event_id)
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        # Note: Question is not stored separately in the database, it's part of the narrative
        # We'll store it as a special field for this editing session
        
        # Show current answers to give context about the question
        current_answers = stage.correct_answers or []
        answers_context = f"Current answers: {', '.join(current_answers[:3])}" if current_answers else "No answers set yet"
        if current_answers and len(current_answers) > 3:
            answers_context += f" (+{len(current_answers)-3} more)"
        
        message = f"""
❓ Edit Step 3: Question/Task

🔍 Current Stage: {stage.title}
🔍 Current Location: {stage.narrative[:100] + '...' if stage.narrative and len(stage.narrative) > 100 else stage.narrative or 'Not set'}
🔍 {answers_context}

Instructions:
Send the question/task players should complete at this location or type "cancel" to abort.

Examples:
• "What year was this monument erected?"
• "How many windows are on the front facade?"
• "Count the number of statues and multiply by 2"
• "What is written on the inscription?"

Tips:
• Make it clear and specific
• Ensure the answer can be found at the location
• Match the question to your current answers
• Avoid ambiguous questions
"""
        
        keyboard = [
            [InlineKeyboardButton("❌ Cancel", callback_data=f'edit_stage_{event_id}_{stage_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")

async def handle_edit_step_task_type_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing step 4 - Task Type."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        current_answers = stage.correct_answers or []
        
        message = f"""
🎮 Edit Step 4: Task Type

🔍 Current Type: {stage.task_type or 'Not set'}
🔍 Current Answers: {len(current_answers)} configured
🔍 Stage: {stage.title}

How should answers be validated?

Auto - Automatic text checking
• Fast validation
• Exact text matching
• Good for factual answers
• Requires predefined answers

Manual - Admin reviews each answer  
• Flexible validation
• Human judgment
• Good for creative/photo tasks
• No predefined answers needed

Mixed - Some auto validation + admin review
• Best of both worlds
• Auto for exact matches, manual for edge cases
• Requires predefined answers
"""
        
        keyboard = [
            [InlineKeyboardButton("🤖 Auto", callback_data=f'set_task_type_auto_{event_id}_{stage_id}')],
            [InlineKeyboardButton("👤 Manual", callback_data=f'set_task_type_manual_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🔄 Mixed", callback_data=f'set_task_type_mixed_{event_id}_{stage_id}')],
            [InlineKeyboardButton("❌ Cancel", callback_data=f'edit_stage_{event_id}_{stage_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")

async def handle_edit_step_answers_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing step 5 - Answers."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    # Clear any conflicting user states first
    context.user_data.clear()
    
    # Set user state for answers editing
    context.user_data['editing_field'] = 'answers'
    context.user_data['editing_stage_id'] = int(stage_id)
    context.user_data['editing_event_id'] = int(event_id)
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        current_answers = stage.correct_answers or []
        answers_text = '\n'.join(current_answers) if current_answers else 'No answers set'
        
        message = f"""
✅ Edit Step 5: Correct Answers

Current Answers ({len(current_answers)}):
{answers_text}

Instructions:
Send new correct answers (one per line) or type "cancel" to abort.

Example:
1997
nineteen ninety seven
1997 year

Tips:
• Each line is one valid answer
• Case doesn't matter for auto validation
• Use synonyms for better player experience
• Include numbers in both digit and word form
"""
        
        keyboard = [
            [InlineKeyboardButton("❌ Cancel", callback_data=f'edit_stage_{event_id}_{stage_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")

async def handle_edit_step_points_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing step 6 - Points."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    # Clear any conflicting user states first
    context.user_data.clear()
    
    # Set user state for points editing
    context.user_data['editing_field'] = 'points'
    context.user_data['editing_stage_id'] = int(stage_id)
    context.user_data['editing_event_id'] = int(event_id)
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        message = f"""
🏆 Edit Step 6: Points

Current Points: {stage.base_points or 0}

Instructions:
Send new base points for this stage or type "cancel" to abort.

💡 Standard values:
• Easy stages: 25-50 points
• Medium stages: 50-100 points  
• Hard stages: 100-200 points

Examples:
• 50
• 75
• 100

Tips:
• Points should reflect difficulty
• Higher points for harder challenges
• Keep points consistent across similar stages
"""
        
        keyboard = [
            [InlineKeyboardButton("25 pts", callback_data=f'set_points_25_{event_id}_{stage_id}'),
             InlineKeyboardButton("50 pts", callback_data=f'set_points_50_{event_id}_{stage_id}')],
            [InlineKeyboardButton("75 pts", callback_data=f'set_points_75_{event_id}_{stage_id}'),
             InlineKeyboardButton("100 pts", callback_data=f'set_points_100_{event_id}_{stage_id}')],
            [InlineKeyboardButton("❌ Cancel", callback_data=f'edit_stage_{event_id}_{stage_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")

async def handle_edit_step_hints_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing step 7 - Hints."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    # Clear any conflicting user states first
    context.user_data.clear()
    
    # Set user state for hints editing
    context.user_data['editing_field'] = 'hints'
    context.user_data['editing_stage_id'] = int(stage_id)
    context.user_data['editing_event_id'] = int(event_id)
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        current_hints = stage.hints or []
        hints_text = '\n'.join([f"{i+1}. {hint}" for i, hint in enumerate(current_hints)]) if current_hints else 'No hints set'
        
        message = f"""
💡 Edit Step 7: Hints

Current Hints ({len(current_hints)}):
{hints_text}

Instructions:
Send new hints separated by semicolons (;) or type "cancel" to abort.

Example:
Look for statues;Count the windows;Check the inscription

Tips:
• Hints are revealed progressively
• Each hint costs points
• Start vague, get more specific
• Keep hints helpful but not too obvious
"""
        
        keyboard = [
            [InlineKeyboardButton("🗑️ Remove All Hints", callback_data=f'clear_hints_{event_id}_{stage_id}')],
            [InlineKeyboardButton("❌ Cancel", callback_data=f'edit_stage_{event_id}_{stage_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")

async def handle_edit_step_timer_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing step 8 - Timer."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        stage = db_manager.get_stage(int(stage_id))
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return
        
        current_timer = stage.time_limit or 'No limit'
        timeout_action = stage.timeout_action or 'stay'
        
        message = f"""
⏱️ Edit Step 8: Timer

🔍 Current Timer: {current_timer} {'minutes' if isinstance(current_timer, int) else ''}
🔍 Timeout Action: {timeout_action.title()}
🔍 Stage: {stage.title}

Set time limit for this stage:

Timer Features:
• Add pressure and excitement
• Automatic actions on timeout
• Keep gameplay moving

Timeout Actions:
• Stay - Keep team on this stage
• Advance - Move to next stage automatically

Recommended:
• Easy stages: 20-30 minutes
• Medium stages: 15-25 minutes
• Hard stages: 10-20 minutes
"""
        
        keyboard = [
            [InlineKeyboardButton("10 min", callback_data=f'set_timer_10_{event_id}_{stage_id}'),
             InlineKeyboardButton("15 min", callback_data=f'set_timer_15_{event_id}_{stage_id}')],
            [InlineKeyboardButton("20 min", callback_data=f'set_timer_20_{event_id}_{stage_id}'),
             InlineKeyboardButton("30 min", callback_data=f'set_timer_30_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🚫 No Limit", callback_data=f'set_timer_none_{event_id}_{stage_id}')],
            [InlineKeyboardButton("❌ Cancel", callback_data=f'edit_stage_{event_id}_{stage_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")

async def handle_edit_step_image_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle editing step 9 - Image."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    # Redirect to the existing materials editor
    await handle_edit_stage_materials_callback(update, context, f'edit_stage_materials_{event_id}_{stage_id}')

# ============================================================================
# QUICK BUTTON ACTION CALLBACKS
# ============================================================================

async def handle_set_task_type_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle setting task type via buttons."""
    query = update.callback_query
    await query.answer()
    
    # Extract task_type, event_id and stage_id
    parts = data.split('_')
    task_type = parts[3]  # auto, manual, mixed
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Update the task type
        stage = db_manager.update_stage_details(int(stage_id), task_type=task_type)
        
        message = f"""
✅ Task Type Updated

Stage: #{stage_id}
New Task Type: {task_type.title()}

Settings:
• Auto - Automatic text checking
• Manual - Admin reviews each answer  
• Mixed - Some auto validation + admin review
"""
        
        keyboard = [
            [InlineKeyboardButton("✏️ Back to Stage Editor", callback_data=f'edit_stage_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🔙 Back to Stages", callback_data=f'event_stages_{event_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error updating task type: {str(e)}")

async def handle_set_points_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle setting points via buttons."""
    query = update.callback_query
    await query.answer()
    
    # Extract points, event_id and stage_id
    parts = data.split('_')
    points = int(parts[2])  # 25, 50, 75, 100
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Update the points
        stage = db_manager.update_stage_details(int(stage_id), base_points=points)
        
        message = f"""
✅ Points Updated

Stage: #{stage_id}
New Points: {points}

Point Guidelines:
• Easy stages: 25-50 points
• Medium stages: 50-100 points  
• Hard stages: 100-200 points

This stage is now classified as {'Easy' if points <= 50 else 'Medium' if points <= 100 else 'Hard'}.
"""
        
        keyboard = [
            [InlineKeyboardButton("✏️ Back to Stage Editor", callback_data=f'edit_stage_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🔙 Back to Stages", callback_data=f'event_stages_{event_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error updating points: {str(e)}")

async def handle_set_timer_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle setting timer via buttons."""
    query = update.callback_query
    await query.answer()
    
    # Extract timer, event_id and stage_id
    parts = data.split('_')
    timer_str = parts[2]  # 10, 15, 20, 30, none
    event_id = parts[-2]
    stage_id = parts[-1]
    
    # Convert timer value
    time_limit = None if timer_str == 'none' else int(timer_str)
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Update the timer
        stage = db_manager.update_stage_details(int(stage_id), time_limit=time_limit)
        
        timer_display = 'No limit' if time_limit is None else f'{time_limit} minutes'
        
        message = f"""
✅ Timer Updated

Stage: #{stage_id}
New Timer: {timer_display}

Timer Effects:
{'• No time pressure - players can take their time' if time_limit is None else f'• {time_limit} minute limit adds pressure and urgency'}
{'• Relaxed gameplay experience' if time_limit is None else '• Keeps gameplay moving at good pace'}
{'• Good for complex or exploration stages' if time_limit is None else '• Good for focused challenges'}
"""
        
        keyboard = [
            [InlineKeyboardButton("✏️ Back to Stage Editor", callback_data=f'edit_stage_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🔙 Back to Stages", callback_data=f'event_stages_{event_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error updating timer: {str(e)}")

async def handle_clear_hints_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle clearing all hints via button."""
    query = update.callback_query
    await query.answer()
    
    # Extract event_id and stage_id
    parts = data.split('_')
    event_id = parts[-2]
    stage_id = parts[-1]
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Clear hints by setting empty list
        stage = db_manager.update_stage_details(int(stage_id), hints=[])
        
        message = f"""
✅ Hints Cleared

Stage: #{stage_id}
Hints: All removed

Players will no longer have access to hints for this stage.
You can always add new hints later by editing this step.
"""
        
        keyboard = [
            [InlineKeyboardButton("✏️ Back to Stage Editor", callback_data=f'edit_stage_{event_id}_{stage_id}')],
            [InlineKeyboardButton("7️⃣ Add New Hints", callback_data=f'edit_step_hints_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🔙 Back to Stages", callback_data=f'event_stages_{event_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error clearing hints: {str(e)}")

# ============================================================================
# IMPORT/EXPORT CALLBACKS
# ============================================================================

async def handle_cancel_import_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle import cancellation."""
    query = update.callback_query
    await query.answer()
    
    # Clear import state
    user_data = context.user_data
    user_data.pop('importing_quest', None)
    user_data.pop('import_data', None)
    
    # Clean up temporary file
    temp_file = user_data.pop('import_file_path', None)
    if temp_file:
        try:
            import os
            os.remove(temp_file)
        except:
            pass
    
    await query.edit_message_text("""
❌ Import Cancelled

The quest import has been cancelled and temporary files have been cleaned up.

Use `/import_quest` to start a new import or `/start` to return to the main menu.
""")

async def handle_confirm_import_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle confirmed quest import."""
    query = update.callback_query
    await query.answer()
    
    user_data = context.user_data
    import_data = user_data.get('import_data')
    
    if not import_data:
        await query.edit_message_text("❌ Import data not found. Please start over with `/import_quest`.")
        return
    
    try:
        await query.edit_message_text("""
📥 Importing Quest...

Creating new event and stages in the database...
This may take a moment for large quests.
""")
        
        # Import the quest
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        new_event = db_manager.import_quest_from_json(
            import_data, 
            update.effective_user.id, 
            "new"
        )
        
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
            [InlineKeyboardButton("🏗️ View Stages", callback_data=f'event_stages_{new_event.id}')],
            [InlineKeyboardButton("✏️ Edit Event", callback_data=f'event_edit_info_{new_event.id}')],
            [InlineKeyboardButton("📋 My Events", callback_data='list_events')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(success_message, reply_markup=reply_markup)
        
        # Clean up
        user_data.pop('importing_quest', None)
        user_data.pop('import_data', None)
        
        temp_file = user_data.pop('import_file_path', None)
        if temp_file:
            try:
                import os
                os.remove(temp_file)
            except:
                pass
        
    except Exception as e:
        await query.edit_message_text(f"""
❌ Import Failed

There was an error importing the quest:
Error: {str(e)}

Please try again or contact support if the problem persists.
""")

async def handle_view_import_details_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle viewing detailed import information."""
    query = update.callback_query
    await query.answer()
    
    user_data = context.user_data
    import_data = user_data.get('import_data')
    
    if not import_data:
        await query.edit_message_text("❌ Import data not found. Please start over with `/import_quest`.")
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
        [InlineKeyboardButton("✅ Import as New Quest", callback_data='confirm_import_new')],
        [InlineKeyboardButton("🔙 Back to Preview", callback_data='back_to_preview')],
        [InlineKeyboardButton("❌ Cancel Import", callback_data='cancel_import')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(details_message, reply_markup=reply_markup)

async def handle_analytics_general_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle general analytics button."""
    query = update.callback_query
    await query.answer()
    
    # Redirect to analytics command
    from .command_handlers import analytics_command
    await analytics_command(update, context)

async def handle_leaderboard_menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle leaderboard menu button."""
    query = update.callback_query
    await query.answer()
    
    # Redirect to leaderboard command
    from .command_handlers import leaderboard_command
    await leaderboard_command(update, context)

async def handle_team_progress_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle team progress callback queries."""
    query = update.callback_query
    await query.answer()
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Extract session_id from callback data: team_progress_<session_id>
        try:
            session_id = int(data.split('_')[-1])
            logger.info(f"Team progress requested for session_id: {session_id}")
        except (ValueError, IndexError) as e:
            logger.error(f"Failed to parse session_id from callback data '{data}': {e}")
            error_msg = f"❌ Invalid session ID in callback data: {data}"
            if query.message.photo:
                await query.message.reply_text(error_msg)
            else:
                await query.edit_message_text(error_msg)
            return
        
        # Get session and teams
        session = db_manager.get_session_by_id(session_id)
        if not session:
            logger.warning(f"Session {session_id} not found in database")
            error_msg = f"❌ Session #{session_id} not found"
            if query.message.photo:
                await query.message.reply_text(error_msg)
            else:
                await query.edit_message_text(error_msg)
            return
        
        teams = db_manager.get_teams(session_id)
        if not teams:
            if query.message.photo:
                await query.message.reply_text("❌ No teams found in this session")
            else:
                await query.edit_message_text("❌ No teams found in this session")
            return
        
        # Get event data for stage information
        event_version = db_manager.get_event_version(session.event_version_id)
        stages = event_version.snapshot_data['stages']
        total_stages = len(stages)
        
        # Build progress message with timestamp to ensure it's always different
        from datetime import datetime
        refresh_time = datetime.now().strftime("%H:%M:%S")
        
        progress_message = f"""
📊 Team Progress Report
🎮 Event: "{event_version.snapshot_data['event']['title']}"
📊 Session: #{session_id} • {session.status.title()}
🕐 Last updated: {refresh_time}

👥 Team Details ({len(teams)} teams):

"""
        
        # Sort teams by progress (stage index) then by score
        teams.sort(key=lambda t: (t.current_stage_index, t.total_score), reverse=True)
        
        for i, team in enumerate(teams, 1):
            # Status emoji
            if team.status == 'completed':
                status_emoji = "🏆"
                progress_text = f"COMPLETED ({total_stages}/{total_stages})"
            elif team.status == 'active':
                status_emoji = "🎯"
                progress_text = f"Stage {team.current_stage_index}/{total_stages}"
            else:
                status_emoji = "⏸️"
                progress_text = f"PAUSED ({team.current_stage_index}/{total_stages})"
            
            # Get timer info if available
            timer_status = db_manager.get_stage_timer_status(team.id, team.current_stage_index)
            timer_text = ""
            if timer_status.get('active') and timer_status.get('remaining_minutes', 0) > 0:
                remaining = timer_status['remaining_minutes']
                timer_text = f" • ⏰ {remaining:.1f}min left"
            
            progress_message += f"""
{i}. {status_emoji} {team.name}
   📊 {progress_text} • {team.total_score} pts{timer_text}
"""
        
        # Add navigation buttons
        keyboard = [
            [InlineKeyboardButton("🔄 Refresh", callback_data=f'team_progress_{session_id}')],
            [InlineKeyboardButton("🏆 Leaderboard", callback_data=f'leaderboard_score_{session_id}'),
             InlineKeyboardButton("📊 Session Status", callback_data=f'session_status_{session_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Handle photo messages - send new message instead of editing
        if query.message.photo:
            await query.message.reply_text(progress_message, reply_markup=reply_markup)
        else:
            await query.edit_message_text(progress_message, reply_markup=reply_markup)
        
    except Exception as e:
        logger.error(f"Error in team progress callback: {e}")
        # Handle photo messages in error case too
        if query.message.photo:
            await query.message.reply_text(f"❌ Error loading team progress: {str(e)}")
        else:
            await query.edit_message_text(f"❌ Error loading team progress: {str(e)}")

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
        [InlineKeyboardButton("🎯 Create New Event", callback_data='create_event')],
        [InlineKeyboardButton("📋 My Events", callback_data='list_events')],
        [InlineKeyboardButton("📥 Import Quest", callback_data='import_quest_start')],
        [InlineKeyboardButton("❓ Help", callback_data='help')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(welcome_message, reply_markup=reply_markup)

async def handle_import_quest_start_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle import quest button."""
    query = update.callback_query
    await query.answer()
    
    # Check admin access first
    from .command_handlers import check_admin_access, send_access_denied
    if not await check_admin_access(update):
        await query.edit_message_text("❌ You don't have permission to import quests.")
        return
    
    # Set user state for import
    context.user_data['importing_quest'] = True
    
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
    
    keyboard = [
        [InlineKeyboardButton("❌ Cancel Import", callback_data='cancel_import')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(message, reply_markup=reply_markup)

async def handle_export_quest_menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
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
                [InlineKeyboardButton("🎯 Create New Event", callback_data='create_event')],
                [InlineKeyboardButton("🔙 Back to Menu", callback_data='back_to_start')]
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
                status_emoji = "🏗️" if event.status == 'draft' else "📤"
                
                keyboard.append([InlineKeyboardButton(
                    f"{status_emoji} {event.title} ({stage_count} stages)",
                    callback_data=f'export_quest_button_{event.id}'
                )])
            
            message += "\n💡 Tip: Exported files can be shared with other admins or used as backups."
            
            keyboard.extend([
                [InlineKeyboardButton("📋 My Events", callback_data='list_events')],
                [InlineKeyboardButton("🔙 Back to Menu", callback_data='back_to_start')]
            ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"❌ Error loading export menu: {str(e)}")

async def handle_export_quest_button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle individual event export button."""
    query = update.callback_query
    await query.answer()
    
    # Extract event ID from callback data
    event_id = int(data.split('_')[-1])
    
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
        
        await query.edit_message_text(f"""
📤 Exporting Quest

Event: {event.title}
Stages: {len(stages)} configured
Status: {event.status}

Generating JSON export file...
""")
        
        # Export the quest
        export_data = db_manager.export_quest_to_json(event_id, update.effective_user.id)
        
        if not export_data:
            await query.edit_message_text("❌ Failed to export quest data")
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
"""
            )
        
        # Update the message with success and navigation
        keyboard = [
            [InlineKeyboardButton("📤 Export Another", callback_data='export_quest_menu')],
            [InlineKeyboardButton("📋 My Events", callback_data='list_events')],
            [InlineKeyboardButton("🔙 Back to Menu", callback_data='back_to_start')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(f"""
✅ Export Successful!

Event: {event.title}
File: {filename}

The JSON file has been sent above. You can now:
• Share it with other admins
• Use it as a backup
• Import it in other bot instances

What would you like to do next?
""", reply_markup=reply_markup)
        
        # Clean up temporary file
        try:
            os.remove(temp_path)
        except:
            pass
            
    except Exception as e:
        await query.edit_message_text(f"""
❌ Export Failed

There was an error exporting the quest.
Error: {str(e)}

Please try again or contact support.
""")

# VOTING HANDLERS
async def handle_vote_participate_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle participation vote."""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    # Extract session ID
    session_id = int(data.split('_')[-1])
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Check if session exists and is in voting status
        session = db_manager.get_session_by_id(session_id)
        if not session or session.status != 'voting':
            await query.answer("❌ Voting is no longer active", show_alert=True)
            return
        
        # Check if user is admin (admins can't vote)
        try:
            chat_member = await context.bot.get_chat_member(chat_id, user_id)
            if chat_member.status in ['administrator', 'creator']:
                await query.answer("ℹ️ Admins moderate quests and don't participate as players", show_alert=True)
                return
        except Exception:
            pass  # If we can't check status, allow voting
        
        # Add vote
        db_manager.add_vote(session_id, user_id, 'participate', 'button')
        
        # Get vote stats
        stats = db_manager.get_vote_stats(session_id)
        
        # Get event details to update the voting message
        event_version = db_manager.get_event_version(session.event_version_id)
        event_data = event_version.snapshot_data['event']
        stages = event_version.snapshot_data['stages']
        
        # Update the voting message with current vote count
        message = f"""🗳️ Quest Voting Started!

🏛️ {event_data['title']} v{event_version.version}
📊 Session #{session_id}
🎯 {len(stages)} challenges
👥 Participants ready: {stats['participate']} players

⏰ Vote to participate in this quest!

Everyone who wants to play should vote below.
Only voters will become players when quest starts.
"""
        
        keyboard = [
            [InlineKeyboardButton("🎮 I want to play!", callback_data=f'vote_participate_{session_id}')],
            [InlineKeyboardButton("📊 See votes", callback_data=f'show_votes_{session_id}')],
            [InlineKeyboardButton("🚀 Start quest now", callback_data=f'force_start_{session_id}')],
            [InlineKeyboardButton("🛑 Cancel quest", callback_data=f'cancel_quest_{session_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Update the voting message
        await query.edit_message_text(message, reply_markup=reply_markup)
        
        await query.answer(f"✅ Your vote to participate has been recorded!", show_alert=False)
        
        logger.info(f"User {user_id} voted to participate in session {session_id}")
        
    except Exception as e:
        logger.error(f"Error handling participate vote: {e}")
        await query.answer("❌ Error recording vote", show_alert=True)

async def handle_vote_skip_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle skip vote."""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    # Extract session ID
    session_id = int(data.split('_')[-1])
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Check if session exists and is in voting status
        session = db_manager.get_session_by_id(session_id)
        if not session or session.status != 'voting':
            await query.answer("❌ Voting is no longer active", show_alert=True)
            return
        
        # Add vote
        db_manager.add_vote(session_id, user_id, 'skip', 'button')
        
        # Get vote stats
        stats = db_manager.get_vote_stats(session_id)
        
        await query.answer(f"✅ Your vote to skip has been recorded! ({stats['skip']} skip votes)", show_alert=False)
        
        logger.info(f"User {user_id} voted to skip session {session_id}")
        
    except Exception as e:
        logger.error(f"Error handling skip vote: {e}")
        await query.answer("❌ Error recording vote", show_alert=True)

async def handle_show_votes_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Show current voting statistics."""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    # Extract session ID
    session_id = int(data.split('_')[-1])
    
    try:
        from database.db_manager import DatabaseManager
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        
        db_manager = DatabaseManager()
        
        # Check if session exists
        session = db_manager.get_session_by_id(session_id)
        if not session:
            await query.answer("❌ Session not found", show_alert=True)
            return
        
        # Get vote stats and participants list
        stats = db_manager.get_vote_stats(session_id)
        participate_votes = db_manager.get_participate_votes(session_id)
        
        # Get event details
        event_version = db_manager.get_event_version(session.event_version_id)
        event_data = event_version.snapshot_data['event']
        
        # Format participant names (get first names from Telegram if possible)
        participant_names = []
        for vote in participate_votes:
            try:
                chat_member = await context.bot.get_chat_member(chat_id, vote.user_id)
                name = chat_member.user.first_name
                if len(name) > 15:
                    name = name[:12] + "..."
                participant_names.append(name)
            except:
                participant_names.append(f"User {vote.user_id}")
        
        message = f"""📊 Voting Results
        
🏛️ Quest: {event_data['title']}
📊 Session: #{session_id}

🗳️ Votes Summary:
• 🎮 Want to play: {stats['participate']} players

🎮 Players ready to participate:
{chr(10).join(f"• {name}" for name in participant_names[:10])}
{f"... and {len(participant_names) - 10} more" if len(participant_names) > 10 else ""}"""
        
        keyboard = [
            [InlineKeyboardButton("🎮 I want to play!", callback_data=f'vote_participate_{session_id}')],
            [InlineKeyboardButton("🔄 Refresh", callback_data=f'show_votes_{session_id}')],
            [InlineKeyboardButton("🚀 Start quest now", callback_data=f'force_start_{session_id}')],
            [InlineKeyboardButton("🛑 Cancel quest", callback_data=f'cancel_quest_{session_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        logger.error(f"Error showing votes: {e}")
        await query.answer("❌ Error loading vote data", show_alert=True)

async def handle_force_start_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle admin force start of quest."""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    # Extract session ID
    session_id = int(data.split('_')[-1])
    
    try:
        # Check if user is admin
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ['administrator', 'creator']:
            await query.answer("❌ Only admins can force start the quest", show_alert=True)
            return
    except Exception:
        await query.answer("❌ Admin permission check failed", show_alert=True)
        return
    
    try:
        from database.db_manager import DatabaseManager
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        
        db_manager = DatabaseManager()
        
        # Check if session exists and is in voting status
        session = db_manager.get_session_by_id(session_id)
        if not session or session.status != 'voting':
            await query.answer("❌ Session is not in voting mode", show_alert=True)
            return
        
        # Get participants (only those who voted to participate)
        participate_votes = db_manager.get_participate_votes(session_id)
        participant_count = len(participate_votes)
        
        if participant_count == 0:
            # Allow starting with 0 participants but warn admin
            await query.answer("⚠️ Starting quest with 0 participants (empty session)", show_alert=True)
        
        # Create a single team with all participants
        team = db_manager.create_team(session_id, chat_id, "Quest Team")
        
        # Add all participants to the team
        for vote in participate_votes:
            db_manager.join_team(team.id, vote.user_id)
        
        # Start the session
        db_manager.update_session_status(session_id, 'running')
        
        # Get event details
        event_version = db_manager.get_event_version(session.event_version_id)
        event_data = event_version.snapshot_data['event']
        stages = event_version.snapshot_data['stages']
        
        # Update message
        message = f"""🎉 Quest Started!

🏛️ {event_data['title']} v{event_version.version}
📊 Session #{session_id}
🎯 {len(stages)} challenges
👥 {participant_count} players ready

🚀 Quest is running!"""
        
        keyboard = [
            [InlineKeyboardButton("📊 Session Status", callback_data=f'session_status_{session_id}')]
        ]
        
        # Only show admin controls if session is still running
        if session.status == 'running':
            keyboard.extend([
                [InlineKeyboardButton("⏸️ Pause Session", callback_data=f'session_pause_{session_id}')],
                [InlineKeyboardButton("🏁 End Session", callback_data=f'session_end_{session_id}')]
            ])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        
        # Send first stage to the team
        if stages:
            from handlers.command_handlers import send_stage_to_team
            await send_stage_to_team(context.bot, session, team, stages[0])
            
            # Send confirmation message only if there are participants
        
        logger.info(f"Admin {user_id} force started session #{session_id} with {participant_count} participants")
        
    except Exception as e:
        logger.error(f"Error force starting session: {e}")
        await query.answer(f"❌ Error: {str(e)}", show_alert=True)

async def handle_cancel_quest_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle admin quest cancellation."""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    # Extract session ID
    session_id = int(data.split('_')[-1])
    
    try:
        # Check if user is admin
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ['administrator', 'creator']:
            await query.answer("❌ Only admins can cancel the quest", show_alert=True)
            return
    except Exception:
        await query.answer("❌ Admin permission check failed", show_alert=True)
        return
    
    try:
        from database.db_manager import DatabaseManager
        
        db_manager = DatabaseManager()
        
        # Check if session exists
        session = db_manager.get_session_by_id(session_id)
        if not session:
            await query.answer("❌ Session not found", show_alert=True)
            return
        
        # Update session status to aborted
        db_manager.update_session_status(session_id, 'aborted')
        
        # Update message
        message = f"""🛑 Quest Cancelled
        
The quest voting has been cancelled by an admin.
Session #{session_id} has been aborted.

You can start a new quest anytime with /event start"""
        
        await query.edit_message_text(message)
        
        logger.info(f"Admin {user_id} cancelled quest session #{session_id}")
        
    except Exception as e:
        logger.error(f"Error cancelling quest: {e}")
        await query.answer(f"❌ Error: {str(e)}", show_alert=True)

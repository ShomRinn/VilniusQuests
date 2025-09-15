"""
Callback handlers for inline keyboard interactions
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle callback queries from inline keyboards."""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    logger.info(f"🔘 Button callback received: '{data}' from user {update.effective_user.id}")
    
    if data == 'create_event':
        await handle_create_event_callback(update, context)
    elif data == 'list_events':
        await handle_list_events_callback(update, context)
    elif data == 'help':
        await handle_help_callback(update, context)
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
    elif data.startswith('analytics_'):
        await handle_analytics_callback(update, context, data)
    elif data.startswith('leaderboard_'):
        await handle_leaderboard_callback(update, context, data)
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
        await handle_edit_single_stage_callback(update, context, data)
    elif data.startswith('move_stage_up_'):
        await handle_move_stage_up_callback(update, context, data)
    elif data.startswith('move_stage_down_'):
        await handle_move_stage_down_callback(update, context, data)
    elif data.startswith('list_stages_'):
        await handle_list_stages_callback(update, context, data)
    elif data.startswith('session_quick_'):
        await handle_session_quick_callback(update, context, data)
    elif data.startswith('session_custom_'):
        await handle_session_custom_callback(update, context, data)
    elif data.startswith('session_schedule_'):
        await handle_session_schedule_callback(update, context, data)
    elif data == 'back_to_start':
        await handle_back_to_start_callback(update, context)
    elif data in ['separator', 'stage_info', 'disabled']:
        # Ignore informational button clicks
        await query.answer()
    else:
        await query.edit_message_text("❌ Unknown action. Please try again.")

async def handle_create_event_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle create event button callback."""
    query = update.callback_query
    
    # Set user state for event creation
    context.user_data['creating_event'] = True
    context.user_data['event_step'] = 'title'
    
    message = """
🎯 **Creating New Quest Event**

Let's create your quest step by step!

**Step 1/4: Event Title**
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
        
        # Get user's events
        events = db_manager.get_events_by_creator(user_id)
        
        if not events:
            events_text = """
📋 **Your Quest Events**

🎯 **No events created yet**

Start building your first Vilnius quest adventure!
Create engaging stages with puzzles, challenges, and discoveries around the beautiful city of Vilnius.
"""
            keyboard = [
                [InlineKeyboardButton("🎯 Create New Event", callback_data='create_event')],
                [InlineKeyboardButton("🔙 Back to Menu", callback_data='back_to_start')]
            ]
        else:
            events_text = f"""
📋 **Your Quest Events**

🎯 **Your Events ({len(events)}):**

"""
            keyboard = []
            
            for i, event in enumerate(events, 1):
                # Get stage count
                stages = db_manager.get_stages(event.id)
                stage_count = len(stages)
                
                # Status emoji
                status_emoji = "🏗️" if event.status == 'draft' else "📤" if event.status == 'published' else "🔒"
                
                events_text += f"""
**{i}.** {status_emoji} **{event.title}** ({event.status.title()})
*{event.description}*
📊 {stage_count} stages • Mode: Auto

"""
                
                # Add action buttons for each event
                keyboard.append([
                    InlineKeyboardButton(f"✏️ Edit Event {event.id}", callback_data=f'event_edit_{event.id}'),
                    InlineKeyboardButton(f"📤 Publish", callback_data=f'publish_event_{event.id}') if event.status == 'draft' else InlineKeyboardButton(f"🎮 Create Session", callback_data=f'event_session_{event.id}')
                ])
            
            events_text += """
**Commands:**
• Use `/add_stage <event_id>` to add stages
• Use `/publish_event <event_id>` to publish
• Use `/create_session <event_id>` for group play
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
📖 **Quick Help**

🎯 **Getting Started:**
1. Create an event with /create_event
2. Add stages with tasks and challenges  
3. Publish your event when ready
4. Create a session in your group
5. Start the adventure!

**💡 Pro Tips:**
• Use inline buttons for easier navigation
• Add me to groups to create sessions
• All admin operations work in private chat
• You can run multiple sessions of the same event

**🔗 Useful Commands:**
• /create_event - Start building
• /list_events - View your quests
• /help - Full command list
"""
    
    keyboard = [
        [InlineKeyboardButton("🎯 Create Event", callback_data='create_event')],
        [InlineKeyboardButton("📋 My Events", callback_data='list_events')],
        [InlineKeyboardButton("🔙 Back to Menu", callback_data='back_to_start')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(help_text, reply_markup=reply_markup)

async def handle_get_hint_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle get hint button callback."""
    query = update.callback_query
    
    hint_message = """
💡 **Hint #1 for Current Stage**

Look for the tallest structure in Cathedral Square. The monument you're seeking has religious significance and overlooks the main square.

**Hint Cost:** -5 points
**Remaining Hints:** 7/10 available

**🔍 Still stuck?**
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
📈 **Detailed Progress Report**

**🎯 Quest:** Vilnius Adventure
**👥 Team:** 4 active members

**📋 Stage Completion:**
✅ Stage 1: Cathedral Square (50 pts) - 8 min
🔄 Stage 2: Uzupis Republic (In Progress) - 15 min
⏳ Stage 3: Gediminas Tower (Locked)
⏳ Stage 4: Old Town Secrets (Locked)
⏳ Stage 5: Final Challenge (Locked)

**📊 Detailed Stats:**
• Total Score: 150/500 points
• Hints Used: 2 (cost: -10 pts)
• Time Bonuses: +15 pts
• Average Stage Time: 8 minutes

**🏆 Leaderboard Position:**
#2 out of 5 active teams

**⏱️ Time Remaining:**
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
        
        editor_message = f"""
✏️ **Editing Event #{event_id}: {event.title}**

**Current Settings:**
• **Title:** {event.title}
• **Description:** {event.description}
• **Stages:** {stages_count} configured
• **Status:** {event.status.title()}
• **Created:** {event.created_at.strftime('%Y-%m-%d %H:%M')}

**📝 What would you like to edit?**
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
🎮 **Create Session for Event #{event_id}**

**Event:** Mystery of Old Town
**Stages:** 3 ready
**Status:** Published ✅

**📋 Session Setup:**
1. Add me to your Telegram group
2. Make me an admin in the group  
3. Choose session settings below
4. Start when ready!

**⚙️ Session Settings:**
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
❌ **Cannot Publish Event**

The following issues must be fixed first:

{error_list}

Use `/list_stages {event_id}` to fix these issues.
""")
            return
        
        # Create event version (this also updates event status to published)
        event_version = db_manager.create_event_version(event_id)
        
        success_message = f"""
🎉 **Event Published Successfully!**

**📤 Event Details:**
• **Event:** "{event.title}"
• **Version:** v{event_version.version}
• **Status:** Published & Locked
• **Stages:** {validation['stage_count']} configured

**✅ What happened:**
• Event content locked (no more edits)
• Immutable version snapshot created
• Sessions can now be created
• Event is reusable across groups

**🚀 Next Steps:**
1. Use `/create_session {event_id}` to create sessions
2. Add bot to group chats as admin
3. Start quests with `/session_start` in groups
4. Monitor progress and moderate as needed

**🎮 Ready for Adventure!**
Your Vilnius quest is now live and ready for players!
"""
        
        keyboard = [
            [InlineKeyboardButton("🎮 Create Session", callback_data=f'create_session_{event_id}')],
            [InlineKeyboardButton("👁️ View Event", callback_data=f'list_stages_{event_id}')],
            [InlineKeyboardButton("📋 My Events", callback_data='list_events')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(success_message, reply_markup=reply_markup)
        
    except Exception as e:
        await query.edit_message_text(f"""
❌ **Publishing Failed**

There was an error publishing your event.
**Error:** {str(e)}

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
🏗️ **Adding Stage to Event #{event_id}**

Let's create your stage step by step!

**Step 1/6: Stage Title**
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
✅ **Event Already Published**

Event "{event.title}" is already published and locked.

**Current Status:**
• Status: Published
• Content: Locked for editing
• Sessions: Can be created

**Actions Available:**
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
📤 **Publish Event #{event_id}**

**Event:** "{event.title}"
**Mode:** {event.mode.title()}
**Status:** Draft → Publishing

**📋 Pre-publish Checklist:**
{chr(10).join(checklist_items)}

**Publishing will:**
• Lock the event content (no more edits)
• Create immutable version snapshot  
• Enable session creation
• Make event reusable across groups

{status_emoji} **Ready to publish?**
"""
        
        # Add validation errors if any
        if validation['errors']:
            message += f"\n\n❌ **Issues to fix:**\n"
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
❌ **Error Checking Event**

There was a problem accessing event #{event_id}.
**Error:** {str(e)}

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
🎉 **Session Created Successfully!**

**📊 Session Details:**
• **Session ID:** #{session.id}
• **Event:** "{event.title}"
• **Code:** `{session.session_code}`
• **Status:** Ready to start

**🚀 Next Steps:**
1. Add me to your group chat as admin
2. Use this command in the group:
   `/session_start session:{session.id}`

**Alternative Quick Start:**
Use `/session_start event:{event_id}` directly in your group

**⚙️ Session Settings:**
• Max Teams: {session.settings.get('max_teams', 10)}
• Hint Delay: {session.settings.get('hint_delay_minutes', 5)} minutes
• Auto Progress: {'Yes' if session.settings.get('auto_progress', True) else 'No'}

**Ready for adventure! 🏛️**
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
❌ **Session Creation Failed**

There was an error creating the session.
**Error:** {str(e)}

Please try again or contact support.
""")

async def handle_session_status_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle session status callback."""
    query = update.callback_query
    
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
📊 **Session Status Report**

**🎮 Event:** "{event_data['title']}"
**📊 Session:** #{session.id} • {session.status.title()}
**🕐 Started:** {session.started_at.strftime('%H:%M') if session.started_at else 'Not started'}

**👥 Team Statistics:**
• **Total Teams:** {len(teams)}
• **Active:** {len(active_teams)}
• **Completed:** {len(completed_teams)}

**🏆 Top 3 Teams:**
"""
        
        # Add leaderboard
        teams.sort(key=lambda t: t.total_score, reverse=True)
        for i, team in enumerate(teams[:3], 1):
            emoji = "🥇" if i == 1 else "🥈" if i == 2 else "🥉"
            status_emoji = "✅" if team.status == 'completed' else "🎯"
            status_message += f"\n{emoji} **{team.name}** {status_emoji} - {team.total_score} pts"
        
        if not teams:
            status_message += "\nNo teams have joined yet."
        
        # Build keyboard based on user permissions
        keyboard = [
            [InlineKeyboardButton("🔄 Refresh", callback_data=f'session_status_{session_id}')]
        ]
        
        # Add admin-only buttons for session creator or super admin
        user_id = update.effective_user.id
        session_creator_id = session.settings.get('creator_id') if session.settings else None
        is_admin = user_id == 1956170809 or user_id == session_creator_id  # Super admin or session creator
        
        if is_admin:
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
    
    # Extract session_id from callback data
    session_id = int(data.split('_')[-1])
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        success = db_manager.pause_session(session_id)
        
        if success:
            await query.edit_message_text(f"""
⏸️ **Session Paused**

Session #{session_id} has been paused successfully.

• Teams can no longer submit answers
• Progress is saved
• You can resume anytime

**Resume with:** `/session_start session:{session_id}`
""")
        else:
            await query.edit_message_text("❌ Could not pause session")
            
    except Exception as e:
        await query.edit_message_text(f"❌ Error pausing session: {str(e)}")

async def handle_session_end_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle session end callback."""
    query = update.callback_query
    
    # Extract session_id from callback data
    session_id = int(data.split('_')[-1])
    
    # Confirm end session
    confirm_message = f"""
🏁 **End Session #{session_id}?**

⚠️ **Warning:** This will permanently end the session:
• Teams can no longer participate
• Progress will be saved but session cannot be resumed
• Final scores will be recorded

**Are you sure?**
"""
    
    keyboard = [
        [InlineKeyboardButton("🏁 Yes, End Session", callback_data=f'confirm_end_{session_id}')],
        [InlineKeyboardButton("🔙 Cancel", callback_data=f'session_status_{session_id}')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(confirm_message, reply_markup=reply_markup)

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
📊 **Analytics Dashboard - {scope_text}**

**📈 Overview:**
• **Sessions:** {analytics['overview']['total_sessions']}
• **Teams:** {analytics['overview']['total_teams']} ({analytics['overview']['active_teams']} active)
• **Completed:** {analytics['overview']['completed_teams']} ({analytics['overview']['completion_rate']:.1%})
• **Attempts:** {analytics['overview']['total_attempts']} ({analytics['overview']['overall_accuracy']:.1%} accuracy)

**🏆 Performance:**
• **Average Score:** {analytics['performance']['average_score']:.1f}
• **Average Accuracy:** {analytics['performance']['average_accuracy']:.1%}
• **Avg Completion:** {analytics['performance']['average_completion_time']:.1f} min

**📱 Engagement:**
• **Today:** {analytics['engagement']['attempts_today']} attempts
• **This Week:** {analytics['engagement']['attempts_this_week']} attempts
• **Retention:** {analytics['engagement']['retention_rate']:.1%}

🔄 **Updated:** {__import__('datetime').datetime.now().strftime('%H:%M:%S')}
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
            
            session_message = "📊 **Select Session for Analytics:**\n\n"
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
        
        # Parse callback data: leaderboard_<category>_<session_id>
        parts = data.split('_')
        category = parts[1] if len(parts) > 1 else 'score'
        session_id = int(parts[2]) if len(parts) > 2 and parts[2] != '0' else None
        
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
🏆 **Leaderboard Categories**
📊 **Scope:** {scope_text}

Choose a ranking category:

💰 **Score** - Total points earned
🎯 **Accuracy** - Percentage of correct answers
⚡ **Speed** - Fastest completion times
🔥 **Streak** - Consecutive correct answers
🧠 **Efficiency** - Accuracy per hint ratio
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
            await query.edit_message_text("🏆 No teams found for leaderboard")
            return
        
        # Build leaderboard message
        category_names = {
            'score': 'Total Score', 'accuracy': 'Accuracy Rate', 'speed': 'Completion Speed',
            'streak': 'Current Streak', 'efficiency': 'Efficiency Rating'
        }
        
        category_name = category_names.get(category, 'Score')
        scope_text = f"Session #{session_id}" if session_id else "Global"
        
        leaderboard_message = f"""
🏆 **{category_name} Leaderboard**
📊 **Scope:** {scope_text}

"""
        
        # Add top teams (condensed for callback)
        for i, team in enumerate(leaderboard_data[:8], 1):
            position = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            status_emoji = "✅" if team['status'] == 'completed' else "🎯"
            
            if category == 'score':
                value = f"{team['total_score']} pts"
            elif category == 'accuracy':
                value = f"{team['accuracy']:.1%}"
            elif category == 'speed' and team['completion_time']:
                value = f"{team['completion_time']:.1f} min"
            elif category == 'streak':
                value = f"{team['current_streak']} ✅"
            elif category == 'efficiency':
                efficiency = team.get('efficiency_score', team['accuracy'] / max(1, team['hints_used']))
                value = f"{efficiency:.2f}"
            else:
                value = f"{team['total_score']} pts"
            
            leaderboard_message += f"{position} **{team['team_name']}** {status_emoji} - {value}\n"
        
        if len(leaderboard_data) > 8:
            leaderboard_message += f"\n... and {len(leaderboard_data) - 8} more teams"
        
        # Add navigation buttons
        categories = ['score', 'accuracy', 'speed', 'streak', 'efficiency']
        category_buttons = []
        
        for cat in categories:
            if cat != category:
                emoji = {"score": "💰", "accuracy": "🎯", "speed": "⚡", "streak": "🔥", "efficiency": "🧠"}
                category_buttons.append(InlineKeyboardButton(
                    f"{emoji.get(cat, '📊')} {cat.title()}", 
                    callback_data=f'leaderboard_{cat}_{session_id or 0}'
                ))
        
        keyboard = []
        for i in range(0, len(category_buttons), 2):
            keyboard.append(category_buttons[i:i+2])
        
        keyboard.append([
            InlineKeyboardButton("🔄 Refresh", callback_data=f'leaderboard_refresh_{category}_{session_id or 0}'),
            InlineKeyboardButton("📊 Analytics", callback_data=f'analytics_refresh_{session_id or 0}')
        ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(leaderboard_message, reply_markup=reply_markup)
        
    except Exception as e:
        logger.error(f"Error in leaderboard callback: {e}")
        await query.edit_message_text("❌ Error loading leaderboard")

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
📤 **Data Export Options**

**Available Exports:**
• Session performance data
• Team analytics & statistics
• Complete attempt history
• Scoring breakdowns
• Engagement metrics

**Formats:** JSON (structured data)

**Note:** Exports include comprehensive analytics suitable for external analysis tools.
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
📤 **Export Complete**

**📊 Session #{session_id}:**
• **Status:** {session_info['status'].title()}
• **Teams:** {teams_count}
• **Attempts:** {attempts_count}
• **Hints Used:** {len(export_data['hints'])}

**📋 Data Categories:**
✅ Session configuration
✅ Team rosters & performance
✅ Complete attempt history
✅ Hint usage patterns
✅ Detailed scoring data

**📊 Analytics Ready**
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
            warning_text = f"\n⚠️ **WARNING:** This event has {len(active_sessions)} active session(s). Deleting will end them!"
        
        confirm_message = f"""
🗑️ **Delete Event #{event_id}?**

**Event:** "{event.title}"
**Status:** {event.status.title()}
**Stages:** {len(db_manager.get_stages(event_id))}
{warning_text}

**⚠️ This action cannot be undone!**

**Are you sure you want to delete this event?**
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
✅ **Event Deleted Successfully**

**Event:** "{event.title}" has been permanently deleted.

**🗑️ Removed:**
• Event configuration
• All stages and content
• Associated sessions (if any)
• Progress data

**📋 Your remaining events:**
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
📝 **Editing Event #{event_id}**

**Current Title:** "{event.title}"
**Current Description:** "{event.description}"

**Step 1/2: New Title**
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
🏗️ **Manage Stages - Event #{event_id}**

**Event:** "{event.title}"
**Total Stages:** {len(stages)}

**📋 Current Stages:**
"""
        
        # Build keyboard with individual stage edit buttons
        stage_buttons = []
        
        if stages:
            for i, stage in enumerate(stages, 1):
                stages_message += f"\n{i}. **{stage.title}**"
                stages_message += f"\n   📖 {stage.narrative[:50] + '...' if stage.narrative and len(stage.narrative) > 50 else stage.narrative or 'No description'}"
                stages_message += f"\n   🎯 {stage.base_points or 50} points • Type: {stage.task_type or 'text'}"
                
                # Add edit button for each stage
                stage_buttons.append([InlineKeyboardButton(f"✏️ Edit Stage {i}", callback_data=f'edit_stage_{event_id}_{stage.id}')])
        
            stages_message += f"\n\n**🔧 Stage Actions:**"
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

async def handle_back_to_start_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle back to start menu."""
    query = update.callback_query
    user = update.effective_user
    
    welcome_message = f"""
🏰 Welcome back to VilniusQuests, {user.first_name}!

🎯 **Admin Access Confirmed**
• Create immersive quest events
• Manage teams and scoring
• Track progress in real-time
• Moderate sessions

📝 **Quick Actions:**
"""
    
    keyboard = [
        [InlineKeyboardButton("🎯 Create New Event", callback_data='create_event')],
        [InlineKeyboardButton("📋 My Events", callback_data='list_events')],
        [InlineKeyboardButton("📊 Analytics", callback_data='analytics_refresh_0')],
        [InlineKeyboardButton("❓ Help", callback_data='help')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(welcome_message, reply_markup=reply_markup)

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
🔄 **Stage Reordering**

❌ **Cannot reorder stages**

You need at least 2 stages to reorder them. This event currently has {len(stages)} stage(s).

**Add more stages first:**
• Use `/add_stage {event_id}` to add stages
• Come back here when you have multiple stages

**💡 Tip:** Plan your quest flow before adding stages for better organization.
""")
            return
        
        reorder_message = f"""
🔄 **Reorder Stages - Event #{event_id}**

**Event:** "{event.title}"
**Current Stage Order:**

"""
        
        for i, stage in enumerate(stages, 1):
            reorder_message += f"**{i}.** {stage.title}\n"
            reorder_message += f"    📖 {stage.narrative[:50] + '...' if stage.narrative and len(stage.narrative) > 50 else stage.narrative or 'No description'}\n\n"
        
        reorder_message += "**🎯 Use ⬆️⬇️ buttons to reorder stages:**\n\n"
        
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
📝 **Edit Stages - Event #{event_id}**

**Event:** "{event.title}"
**Total Stages:** {len(stages)}

**Choose which stage to edit:**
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
        
        edit_message = f"""
✏️ **Edit Stage #{stage_id}**

**Event:** "{event.title if event else 'Unknown'}"
**Stage:** "{stage.title}"

**Current Details:**
📖 **Description:** {stage.narrative[:100] + '...' if stage.narrative and len(stage.narrative) > 100 else stage.narrative or 'No description'}
🎯 **Points:** {stage.base_points or 50}
🎮 **Type:** {stage.task_type or 'text'}

**What would you like to edit?**
"""
        
        keyboard = [
            [InlineKeyboardButton("📝 Title & Description", callback_data=f'edit_stage_title_{event_id}_{stage_id}')],
            [InlineKeyboardButton("❓ Task & Answers", callback_data=f'edit_stage_task_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🏆 Scoring & Points", callback_data=f'edit_stage_scoring_{event_id}_{stage_id}')],
            [InlineKeyboardButton("💡 Hints", callback_data=f'edit_stage_hints_{event_id}_{stage_id}')],
            [InlineKeyboardButton("⏱️ Timers", callback_data=f'edit_stage_timers_{event_id}_{stage_id}')],
            [InlineKeyboardButton("📎 Materials", callback_data=f'edit_stage_materials_{event_id}_{stage_id}')],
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
    
    # Extract event_id from callback data
    event_id = data.split('_')[-1]
    
    # Redirect to event editor (which shows event details)
    await show_event_editor(query, event_id)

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
🎮 **Session Created Successfully!**

**📊 Session Details:**
• **Session ID:** #{session.id}
• **Event:** "{event.title}"
• **Status:** Ready to start
• **Settings:** Quick Start (Default)

**🚀 Next Steps:**
1. Add me to your group chat as admin
2. Use this command in the group:
   `/session_start session:{session.id}`

**Alternative Quick Start:**
Use `/session_start event:{event_id}` directly in your group

**⚙️ Default Settings:**
• Max Teams: {session.settings.get('max_teams', 10)}
• Hint Delay: {session.settings.get('hint_delay_minutes', 5)} minutes
• Auto Progress: {'Yes' if session.settings.get('auto_progress', True) else 'No'}
• Time Limit: {session.settings.get('time_limit_per_stage') or 'None'}

**🎯 Your session is ready to go!**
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
❌ **Session Creation Failed**

There was an error creating the session.
**Error:** {str(e)}

Please try again or contact support.
""")

async def handle_session_custom_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, data: str) -> None:
    """Handle session custom settings callback."""
    query = update.callback_query
    
    # Extract event_id from callback data
    event_id = data.split('_')[-1]
    
    custom_message = f"""
⚙️ **Custom Session Settings - Event #{event_id}**

**🔧 Configure Your Session:**

**Team Settings:**
• Max Teams: 1-20 (default: 10)
• Team Size: 1-8 players (default: 4)
• Late Join: Allow/Disable (default: Allow)

**Game Flow:**
• Auto Progress: On/Off (default: On)
• Hint Delay: 1-60 minutes (default: 5)
• Stage Time Limit: None/Custom (default: None)

**Scoring:**
• Base Points: 50-500 per stage (default: 100)
• Time Bonus: On/Off (default: On)
• Hint Penalty: 5-50 points (default: 10)

**🔧 Coming Soon!**
Custom session configuration interface is under development.

**For now, use Quick Start with default settings.**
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
📅 **Schedule Session - Event #{event_id}**

**🕐 Schedule Options:**

**Quick Schedule:**
• Start in 1 hour
• Start at specific time today
• Start tomorrow morning (9:00)

**Custom Schedule:**
• Pick date and time
• Set reminder notifications
• Auto-start at scheduled time

**📋 Requirements:**
• Event must be published ✅
• Bot must be admin in target group
• Participants get advance notice

**🔧 Coming Soon!**
Session scheduling interface is under development.

**For now, create the session and start it manually when ready.**
"""
    
    keyboard = [
        [InlineKeyboardButton("🏃 Create Session Now", callback_data=f'session_quick_{event_id}')],
        [InlineKeyboardButton("🔙 Back to Session Options", callback_data=f'create_session_{event_id}')]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(schedule_message, reply_markup=reply_markup)

"""
Command handlers for the VilniusQuests Telegram Bot
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)

async def check_admin_access(update: Update) -> bool:
    """Check if user has admin access for private chat commands."""
    user = update.effective_user
    chat = update.effective_chat
    
    logger.info(f"🔍 Admin check: user_id={user.id}, chat_type={chat.type}, first_name={user.first_name}")
    
    # Admin commands only work in private chats
    if chat.type != 'private':
        logger.info(f"❌ Admin commands only work in private chats")
        return False
    
    # In private chats, only allow admins
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Ensure user exists in database
        db_manager.ensure_user(user.id, user.username)
        
        # Check admin status
        is_admin = db_manager.is_admin(user.id)
        
        if is_admin:
            logger.info(f"✅ Database admin access granted for user {user.id}")
            return True
        else:
            logger.info(f"❌ No admin access for user {user.id}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error checking admin access: {e}")
        return False

async def check_group_admin_access(update: Update) -> bool:
    """Check if user is a group administrator."""
    user = update.effective_user
    chat = update.effective_chat
    
    if chat.type not in ['group', 'supergroup']:
        return False
    
    try:
        # Check if user is group admin
        chat_member = await update.get_bot().get_chat_member(chat.id, user.id)
        return chat_member.status in ['administrator', 'creator']
    except Exception as e:
        logger.error(f"Error checking group admin access: {e}")
        return False

async def send_access_denied(update: Update, context: ContextTypes.DEFAULT_TYPE = None) -> None:
    """Send access denied message to non-admin users."""
    user = update.effective_user
    chat = update.effective_chat
    
    # Get locale from appropriate context
    from bot.i18n import t, get_lang
    locale = get_lang(context)
    
    message = t('access_denied_full', locale, name=user.first_name)
    
    await update.message.reply_text(message)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /start command."""
    user = update.effective_user
    chat = update.effective_chat
    args = context.args
    
    # Get locale from appropriate context
    from bot.i18n import t, get_lang
    locale = get_lang(context)
    
    # Handle group chats - automatic session creation from quest ID
    if chat.type in ['group', 'supergroup']:
        return await handle_group_start(update, context, args)
    
    # Handle private chats - admin interface
    if chat.type == 'private':
        # Check admin access
        if await check_admin_access(update):
            # Admin access granted - show admin interface
            welcome_message = t('welcome_admin', locale, name=user.first_name)
            
            keyboard = [
                [InlineKeyboardButton(t('create_event_button', locale), callback_data='create_event')],
                [InlineKeyboardButton(t('my_events_button', locale), callback_data='list_events')],
                [InlineKeyboardButton(t('import_quest_button', locale), callback_data='import_quest_start')],
                [InlineKeyboardButton(t('help_button', locale), callback_data='help')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(welcome_message, reply_markup=reply_markup)
            return
        else:
            # For non-admin users, show access denied
            await send_access_denied(update, context)
            return

async def auto_register_group_members(bot, chat_id: int, session_id: int) -> int:
    """Auto-register all group members (excluding admins and bots) for the quest session."""
    from database.db_manager import DatabaseManager
    db_manager = DatabaseManager()
    
    try:
        # Get group administrators first
        admins = await bot.get_chat_administrators(chat_id)
        admin_ids = {admin.user.id for admin in admins}
        
        # Get all group members (this works for groups up to 200 members)
        try:
            members = []
            async for member in bot.get_chat_members(chat_id):
                # Skip admins, bots, and restricted users
                if (member.user.id not in admin_ids and 
                    not member.user.is_bot and 
                    member.status not in ['restricted', 'left', 'kicked'] and
                    member.status not in ['administrator', 'creator']):
                    members.append(member.user.id)
            
            # Create a single team representing the entire group
            team = db_manager.create_team(session_id, chat_id, "Group Players")
            
            # Register all members at once
            db_manager.update_team_members(team.id, members)
            
            logger.info(f"Auto-registered {len(members)} group members for session {session_id}")
            return len(members)
            
        except Exception as e:
            # Fallback: create team without pre-registering members
            # Members will be added as they interact
            team = db_manager.create_team(session_id, chat_id, "Group Players")
            db_manager.update_team_members(team.id, [])
            
            logger.info(f"Created group team for session {session_id} (members will register on interaction)")
            return 0  # Will grow as members interact
        
    except Exception as e:
        logger.error(f"Error auto-registering group members: {e}")
        raise

async def send_stage_to_all_members(bot, session, stage_data):
    """Send stage to all registered group members via the group chat."""
    try:
        # Send stage to the group chat where all members can see it
        stage_message = f"""
🎯 Stage {stage_data['order_index']}: {stage_data['title']}

📝 Challenge:
{stage_data['narrative']}

🎮 Task Type: {stage_data['task_type'].title()}
🏆 Points: {stage_data.get('points', 10)}

💡 How to Answer:
• Reply directly to this message with your answer
• For photos: Send photo as reply
• For locations: Share your location as reply

⏰ Time Limit: {stage_data.get('time_limit', 'No limit')}
"""
        
        # Check for and send stage image first if it exists
        stage_materials = stage_data.get('materials', {})
        if stage_materials and 'images' in stage_materials and stage_materials['images']:
            # Send the first image
            image_info = stage_materials['images'][0]
            await bot.send_photo(
                chat_id=session.tg_chat_id,
                photo=image_info['file_id'],
                caption=stage_message,
                parse_mode='Markdown'
            )
        else:
            # Send text message only
            await bot.send_message(
                chat_id=session.tg_chat_id,
                text=stage_message,
                parse_mode='Markdown'
            )
            
        logger.info(f"Sent stage {stage_data['order_index']} to group {session.tg_chat_id}")
        
    except Exception as e:
        logger.error(f"Error sending stage to group: {e}")
        raise

async def handle_group_start(update: Update, context: ContextTypes.DEFAULT_TYPE, args: list) -> None:
    """Handle /start command in group chats for automatic session creation."""
    user = update.effective_user
    chat = update.effective_chat
    
    try:
        # Check if user is admin in this group
        chat_member = await context.bot.get_chat_member(chat.id, user.id)
        if chat_member.status not in ['administrator', 'creator']:
            await update.message.reply_text(
                "❌ Only group administrators can start quest sessions."
            )
            return
    except Exception:
        await update.message.reply_text(
            "❌ I need admin permissions to check your status. Please make me an admin in this group."
        )
        return
    
    # Check if quest ID provided
    if not args:
        await update.message.reply_text("""
🎮 Start a Quest Session

Usage: `/start #quest_id`

Example: `/start #123`

📋 Steps:
1. Get Quest ID from published quest
2. Add me to your group as admin
3. Use `/start #quest_id` in the group
4. Quest starts automatically!

💡 Need Quest ID? Ask the quest creator for the published quest number.
""")
        return
    
    # Parse quest ID (support both #123 and 123 formats)
    quest_arg = args[0]
    if quest_arg.startswith('#'):
        quest_arg = quest_arg[1:]
    
    try:
        quest_id = int(quest_arg)
    except ValueError:
        await update.message.reply_text("""
❌ Invalid Quest ID

Please use a valid quest number:
• `/start #123`
• `/start 123`

💡 Need Quest ID? Ask the quest creator for the published quest number.
""")
        return
    
    # Check for existing session in this group
    from database.db_manager import DatabaseManager
    db_manager = DatabaseManager()
    
    existing_session = db_manager.get_session_by_chat(chat.id)
    if existing_session:
        await update.message.reply_text(f"""
⚠️ Session Already Active

This group already has an active quest session:
• Session ID: #{existing_session.id}
• Status: {existing_session.status.title()}

Options:
• Continue with current session
• Use `/session_end` to end current session first
• Use `/session_status` to check details
""")
        return
    
    # Check if quest exists and is published
    event = db_manager.get_event(quest_id)
    if not event:
        await update.message.reply_text(f"""
❌ Quest Not Found

Quest #{quest_id} doesn't exist.

Please check:
• Quest ID is correct
• Quest has been published
• Ask quest creator for the right ID
""")
        return
    
    if event.status != 'published':
        await update.message.reply_text(f"""
❌ Quest Not Published

Quest #{quest_id} "{event.title}" is not published yet.

Status: {event.status.title()}

Ask the quest creator to publish it first.
""")
        return
    
    # Create session automatically
    session = db_manager.create_session_from_event(quest_id, user.id)
    
    # Auto-register all group members (excluding admins and bots)
    try:
        member_count = await auto_register_group_members(context.bot, chat.id, session.id)
    except Exception as e:
        logger.warning(f"Could not register all group members: {e}")
        member_count = 0
    
    # Get event details
    event_version = db_manager.get_event_version(session.event_version_id)
    event_data = event_version.snapshot_data['event']
    stages = event_version.snapshot_data['stages']
    
    message = f"""
🎮 Quest Started!

🏛️ Quest: "{event_data['title']}"
📊 Session ID: #{session.id}
🎯 Stages: {len(stages)} challenges ahead
🏆 Mode: {event_data['mode'].title()}
👥 Players: {member_count} group members ready

📋 How to Play:
• All group members participate automatically (admins excluded)
• Answer challenges directly in this chat
• Everyone competes for the highest score!

📱 Commands:
• `/hint` - Request a hint (costs points)
• `/progress` - See your progress
• `/leaderboard` - View rankings
• `/status` - Check quest status

🚀 Let's start the adventure!
The first challenge will appear below.
"""
    
    keyboard = [
        [InlineKeyboardButton("📊 Session Status", callback_data=f'session_status_{session.id}')],
        [InlineKeyboardButton("▶️ Start Quest", callback_data=f'session_start_{session.id}')],
        [InlineKeyboardButton("⏸️ Pause Session", callback_data=f'session_pause_{session.id}')],
        [InlineKeyboardButton("🏁 End Session", callback_data=f'session_end_{session.id}')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(message, reply_markup=reply_markup)
    
    # Auto-start the session and send first stage to all members
    if member_count > 0:
        # Start the session (this will be started in the group when /session_start is called)
        # db_manager.start_session(session.id, chat.id)  # Will be called in group
        
        # Send first stage to all registered members
        if stages:
            await send_stage_to_all_members(context.bot, session, stages[0])
            await update.message.reply_text(
                f"📩 First challenge sent to all {member_count} players!\n\n"
                "Players can now start solving the quest."
            )
    
    # Log the session creation
    logger.info(f"Auto-created session #{session.id} for quest #{quest_id} in group {chat.id} by user {user.id}, registered {member_count} members")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /help command - role-aware."""
    user_id = update.effective_user.id
    chat = update.effective_chat
    
    # Get locale from appropriate context
    from bot.i18n import t, get_lang
    locale = get_lang(context)
    
    # Ensure user exists
    from database.db_manager import DatabaseManager
    db_manager = DatabaseManager()
    db_manager.ensure_user(user_id, update.effective_user.username, update.effective_user.first_name)
    
    if chat.type == 'private':
        # Private chat - check if admin
        is_admin = await check_admin_access(update)
        if is_admin:
            # Admin help
            help_text = t('help_text', locale)
            keyboard = [
                [InlineKeyboardButton(t('create_event_button', locale), callback_data='create_event')],
                [InlineKeyboardButton(t('my_events_button', locale), callback_data='list_events')],
                [InlineKeyboardButton(t('language_settings_button', locale), callback_data='set_lang_menu')],
                [InlineKeyboardButton(t('back_to_start_button', locale), callback_data='back_to_start')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
        else:
            # Non-admin in private - show player help
            help_text = t('player_help_private', locale)
            keyboard = [
                [InlineKeyboardButton(t('language_settings_button', locale), callback_data='set_lang_menu')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
    else:
        # Group chat - show player help
        help_text = t('player_help_group', locale)
        keyboard = [
            [InlineKeyboardButton(t('join_team_button', locale), callback_data='join_team')],
            [InlineKeyboardButton(t('session_status_button', locale), callback_data='session_status')],
            [InlineKeyboardButton(t('language_settings_button', locale), callback_data='set_lang_menu')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(help_text, reply_markup=reply_markup)

async def create_event_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /create_event command."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update, context)
        return
        
    user_id = update.effective_user.id
    
    # Store user state for event creation
    context.user_data['creating_event'] = True
    context.user_data['event_step'] = 'title'
    
    message = """
🎯 Creating New Quest Event

Let's create your quest step by step!

Step 1/4: Event Title
Enter a catchy title for your quest (e.g. "Mystery of Old Town"):
"""
    
    await update.message.reply_text(message)

async def list_events_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /list_events command."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update, context)
        return
        
    user_id = update.effective_user.id
    
    try:
        # Get events from database
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        events = db_manager.get_events_by_creator(user_id)
        
        if not events:
            events_text = """
📋 Your Quest Events

🎯 No events created yet

Ready to create your first Vilnius quest?

Getting Started:
1. Use `/create_event` to build your quest
2. Add stages with challenges and tasks  
3. Publish when ready for groups
4. Create sessions to start playing!

💡 Tips:
• Start with 3-5 stages for your first quest
• Mix different challenge types for variety
• Test with friends before publishing
"""
            
            keyboard = [
                [InlineKeyboardButton("🎯 Create Your First Event", callback_data='create_event')],
                [InlineKeyboardButton("❓ Help & Examples", callback_data='help')]
            ]
        else:
            events_text = f"""
📋 Your Quest Events

🎯 Your Events ({len(events)}):

"""
            
            keyboard = []
            
            for event in events:
                # Get stage count for each event
                stages = db_manager.get_stages(event.id)
                stage_count = len(stages)
                
                # Status emoji
                status_emoji = "✅" if event.status == 'published' else "🚧"
                
                events_text += f"""
{event.id}. {status_emoji} {event.title} ({event.status.title()})
   {event.description[:60]}{"..." if len(event.description) > 60 else ""}
   📊 {stage_count} stages • Mode: {event.mode.title()}

"""
                
                # Add buttons for each event
                if event.status == 'draft':
                    keyboard.append([
                        InlineKeyboardButton(f"✏️ Edit Event {event.id}", callback_data=f'event_edit_{event.id}'),
                        InlineKeyboardButton(f"📤 Publish", callback_data=f'publish_event_{event.id}')
                    ])
                else:
                    keyboard.append([
                        InlineKeyboardButton(f"👁️ View Event {event.id}", callback_data=f'list_stages_{event.id}'),
                        InlineKeyboardButton(f"🎮 Create Session", callback_data=f'create_session_{event.id}')
                    ])
            
            events_text += """
Commands:
• Use `/add_stage <event_id>` to add stages
• Use `/publish_event <event_id>` to publish
• Use `/create_session <event_id>` for group play
"""
            
            # Add general action buttons
            keyboard.append([InlineKeyboardButton("🎯 Create New Event", callback_data='create_event')])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(events_text, reply_markup=reply_markup)
        
    except Exception as e:
        await update.message.reply_text(f"""
❌ Error Loading Events

There was a problem loading your events from the database.
Error: {str(e)}

Please try again or contact support.
""")

async def create_session_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /create_session command."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update, context)
        return
        
    args = context.args
    user_id = update.effective_user.id
    chat_type = update.effective_chat.type
    
    if not args:
        await update.message.reply_text(
            "❌ Please specify event ID: `/create_session <event_id>`\n"
            "Example: `/create_session 12345`\n\n"
            "💡 Use `/list_events` to see your published events"
        )
        return
    
    try:
        event_id = int(args[0])
    except ValueError:
        await update.message.reply_text("❌ Event ID must be a number")
        return
    
    try:
        # Validate event exists and is published
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        event = db_manager.get_event(event_id)
        if not event:
            await update.message.reply_text(f"❌ Event #{event_id} not found")
            return
        
        if event.status != 'published':
            await update.message.reply_text(f"""
❌ Event Not Published

Event #{event_id} "{event.title}" is still in draft status.
You need to publish it first before creating sessions.

Use `/publish_event {event_id}` to publish the event.
""")
            return
        
        # Get latest published version
        event_version = db_manager.get_latest_event_version(event_id)
        if not event_version:
            await update.message.reply_text(f"❌ No published version found for event #{event_id}")
            return
        
        # Check if this is a group chat (recommended)
        if chat_type == 'private':
            message = f"""
⚠️ Private Chat Session

You're creating a session in a private chat. While this works for testing, sessions are designed for group chats where teams can compete.

📱 For the best experience:
1. Add me to a Telegram group
2. Make me an admin in that group
3. Run this command there instead

Continue anyway?
"""
        else:
            message = f"""
🎮 Creating Session for Event #{event_id}

Event: "{event.title}"
Version: v{event_version.version}
Status: Published ✅
Stages: {len(event_version.snapshot_data.get('stages', []))} configured

📋 Session Settings:
• Mode: {event.mode.title()}
• Teams: Up to 10 teams (configurable)
• Duration: No time limit (configurable)
• Hints: Available with delay (configurable)

⚙️ Ready to Create Session?
This will generate a unique session that teams can join and start playing immediately.
"""
        
        keyboard = [
            [InlineKeyboardButton("🎮 Create Session", callback_data=f'confirm_session_{event_id}')],
            [InlineKeyboardButton("⚙️ Session Settings", callback_data=f'session_settings_{event_id}')],
            [InlineKeyboardButton("🔙 Back to Events", callback_data='list_events')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await update.message.reply_text(f"""
❌ Error Creating Session

There was a problem accessing event #{event_id}.
Error: {str(e)}

Please try again or contact support.
""")

async def session_start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /session_start command."""
    chat = update.effective_chat
    user = update.effective_user
    
    # Session start requires admin access regardless of chat type
    if chat.type == 'private' and not await check_admin_access(update):
        await send_access_denied(update, context)
        return
    args = context.args
    
    if chat.type == 'private':
        await update.message.reply_text(
            "❌ This command should be used in a group chat where you want to run the quest.\n\n"
            "💡 Add me to a group and make me admin to start sessions there."
        )
        return
    
    # Check if user is admin
    try:
        chat_member = await context.bot.get_chat_member(chat.id, user.id)
        if chat_member.status not in ['administrator', 'creator']:
            await update.message.reply_text(
                "❌ Only group administrators can start quest sessions."
            )
            return
    except Exception:
        await update.message.reply_text(
            "❌ I need admin permissions to check your status. Please make me an admin in this group."
        )
        return
    
    try:
        # Check for existing session in this chat
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        existing_session = db_manager.get_active_session_for_chat(chat.id)
        if existing_session:
            # Resume existing session
            event_version = db_manager.get_event_version(existing_session.event_version_id)
            event_data = event_version.snapshot_data['event']
            
            await update.message.reply_text(f"""
🔄 Resuming Active Session

Event: "{event_data['title']}"
Session ID: #{existing_session.id}
Status: {existing_session.status.title()}
Teams: {len(db_manager.get_teams(existing_session.id))} registered

Use `/session_status` to see current progress.
""")
            return
        
        # No existing session - need session ID or event ID
        if not args:
            await update.message.reply_text("""
❌ No Active Session

To start a new session, you need to provide either:
• Session ID: `/session_start session:<session_id>`
• Event ID: `/session_start event:<event_id>`

💡 How to get these:
1. Create a session with `/create_session <event_id>` in private chat
2. Use the generated session ID here, or
3. Use the event ID directly for quick start

Example:
`/session_start event:123` - Start new session for event 123
""")
            return
        
        # Parse argument (session:123 or event:123)
        arg = args[0].lower()
        if arg.startswith('session:'):
            session_id = int(arg.split(':')[1])
            # Load existing session
            session = db_manager.get_session_by_id(session_id)
            if not session:
                await update.message.reply_text(f"❌ Session #{session_id} not found")
                return
            
            # Start the session in this chat
            session = db_manager.start_session(session_id, chat.id)
            
        elif arg.startswith('event:'):
            event_id = int(arg.split(':')[1])
            # Create new session from event
            session = db_manager.create_session_from_event(event_id, user.id)
            
        else:
            await update.message.reply_text("""
❌ Invalid Format

Use one of these formats:
• `/session_start event:123` - Start from event ID
• `/session_start session:456` - Use existing session ID
""")
            return
        
        # Get event details
        event_version = db_manager.get_event_version(session.event_version_id)
        event_data = event_version.snapshot_data['event']
        stages = event_version.snapshot_data['stages']
        
        message = f"""
🎮 Quest Session Started!

🏛️ Event: "{event_data['title']}"
📍 Location: Vilnius, Lithuania
📊 Session ID: #{session.id}
🎯 Stages: {len(stages)} challenges ahead
🏆 Mode: {event_data['mode'].title()}

📋 How to Play:
1. Type `join team [name]` to create/join a team
2. Teams will receive challenges one by one  
3. Submit answers to progress through stages
4. Compete for the highest score!

📱 Team Commands:
• `join team TeamName` - Join or create a team
• `hint` - Request a hint (costs points)
• `progress` - See your team's current status
• `leaderboard` - View team rankings

🚀 Ready to explore Vilnius!
Teams can start joining now. The first stage will begin automatically.
"""
        
        keyboard = [
            [InlineKeyboardButton("📊 Session Status", callback_data=f'session_status_{session.id}')],
            [InlineKeyboardButton("⏸️ Pause Session", callback_data=f'session_pause_{session.id}')],
            [InlineKeyboardButton("🏁 End Session", callback_data=f'session_end_{session.id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(message, reply_markup=reply_markup)
        
        # Send first stage to any existing teams (in case of restart)
        teams = db_manager.get_teams(session.id)
        if teams:
            for team in teams:
                await send_stage_to_team(context.bot, session, team, stages[0])
        
    except ValueError as e:
        await update.message.reply_text(f"❌ Invalid ID format: {str(e)}")
    except Exception as e:
        await update.message.reply_text(f"""
❌ Error Starting Session

There was a problem starting the quest session.
Error: {str(e)}

Please try again or contact support.
""")

async def join_team_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /join command for player registration."""
    chat = update.effective_chat
    user = update.effective_user
    
    # Only works in groups
    if chat.type == 'private':
        await update.message.reply_text(
            "❌ Player registration only works in group chats during active quest sessions."
        )
        return
    
    # Check for active session
    from database.db_manager import DatabaseManager
    db_manager = DatabaseManager()
    
    session = db_manager.get_session_by_chat(chat.id)
    if not session:
        await update.message.reply_text("""
❌ No Active Quest Session

This group doesn't have an active quest session.

To start a quest:
• Ask admin to use `/start #quest_id`
• Need Quest ID? Ask the quest creator
""")
        return
    
    try:
        # Check if user is an admin (admins can't participate as players)
        try:
            chat_member = await context.bot.get_chat_member(chat.id, user.id)
            if chat_member.status in ['administrator', 'creator']:
                await update.message.reply_text("""
ℹ️ Admin Notice

Group administrators are quest moderators and don't participate as players.

Your role:
• Monitor quest progress
• Help resolve any issues
• Manage session controls

Player participation: Regular group members only
""")
                return
        except Exception:
            pass  # If we can't check status, allow joining
        
        # Register user as a player
        success = db_manager.add_team_member(session.id, chat.id, user.id)
        
        if success:
            # Get team info for confirmation
            team = db_manager.get_team_by_chat(session.id, chat.id)
            member_count = len(team.members) if team and team.members else 0
            
            await update.message.reply_text(f"""
🎯 You're now registered as a player!

👤 Player: {user.first_name}
📊 Session: #{session.id}
👥 Total Players: {member_count}

📱 Player Commands:
• `/hint` - Request a hint (costs points)
• `/progress` - See your current progress  
• `/leaderboard` - View player rankings
• `/status` - Check quest status

🚀 You're ready to play!
Challenges will appear in this group chat.
""")
            
            # If this is the first player and session is running, ensure they get current stage
            if session.status == 'running':
                event_version = db_manager.get_event_version(session.event_version_id)
                stages = event_version.snapshot_data['stages']
                if stages and session.current_stage_index < len(stages):
                    current_stage = stages[session.current_stage_index]
                    # Send a reminder about current stage
                    await update.message.reply_text(f"""
📝 Current Challenge:

🎯 Stage {current_stage['order_index']}: {current_stage['title']}

You can now participate! See the challenge above and submit your answer.
""")
        else:
            await update.message.reply_text("""
⚠️ Already Registered

You're already registered as a player in this quest.

Status: Ready to play
Current progress: Check with `/progress`
""")
    
    except Exception as e:
        await update.message.reply_text(f"""
❌ Registration Error

There was a problem registering you as a player.
Error: {str(e)}

Please try again or contact an admin.
""")

async def session_status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /session_status command."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update, context)
        return
        
    chat = update.effective_chat
    
    # TODO: Get real session data from database
    status_message = f"""
📊 Session Status

Quest: Vilnius Adventure
Group: {chat.title if chat.type != 'private' else 'Private Chat'}
Status: 🟢 Running

📈 Progress:
• Current Stage: 2/5 - "Historical Hunt"
• Completed: Welcome, Cathedral Square
• Next: Uzupis Republic

👥 Team Stats:
• Members: 4 active players
• Score: 150 points
• Hints used: 2/10

⏱️ Timing:
• Started: 15 minutes ago
• Stage deadline: 25 minutes remaining

🎯 Current Task:
Find the angel statue in Uzupis and answer: "What year was the republic declared?"
"""
    
    keyboard = [
        [InlineKeyboardButton("💡 Get Hint", callback_data='get_hint')],
        [InlineKeyboardButton("📋 Full Progress", callback_data='full_progress')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(status_message, reply_markup=reply_markup)

# ============================================================================
# PHASE 1: STAGE MANAGEMENT COMMANDS
# ============================================================================

async def add_stage_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /add_stage <event_id> command."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update, context)
        return
        
    # Handle both regular and edited messages
    message = update.message or update.edited_message
    if not message:
        return
        
    args = context.args
    user_id = update.effective_user.id
    
    if not args:
        await message.reply_text(
            "❌ Please specify event ID: `/add_stage <event_id>`\n"
            "Example: `/add_stage 12345`"
        )
        return
    
    try:
        event_id = int(args[0])
    except ValueError:
        await message.reply_text("❌ Event ID must be a number")
        return
    
    # TODO: Validate event exists and user owns it
    
    # Start stage creation workflow
    context.user_data['creating_stage'] = True
    context.user_data['stage_event_id'] = event_id
    context.user_data['stage_step'] = 'title'
    
    stage_message = f"""
🏗️ Adding Stage to Event #{event_id}

Let's create your stage step by step!

Step 1/9: Stage Title
Enter a short, descriptive title for this stage:
(e.g., "Find the Cathedral", "Uzupis Mystery")
"""
    
    await message.reply_text(stage_message)

async def edit_stage_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /edit_stage <event_id> <stage_id> command."""
    args = context.args
    
    if len(args) < 2:
        await update.message.reply_text(
            "❌ Please specify both IDs: `/edit_stage <event_id> <stage_id>`\n"
            "Example: `/edit_stage 12345 1`"
        )
        return
    
    try:
        event_id = int(args[0])
        stage_id = int(args[1])
    except ValueError:
        await update.message.reply_text("❌ Both IDs must be numbers")
        return
    
    # TODO: Load stage from database
    
    message = f"""
✏️ Editing Stage #{stage_id} in Event #{event_id}

Current Stage: "Sample Stage Title"

What would you like to edit?
"""
    
    keyboard = [
        [InlineKeyboardButton("📝 Title & Narrative", callback_data=f'edit_stage_title_{event_id}_{stage_id}')],
        [InlineKeyboardButton("❓ Task & Answers", callback_data=f'edit_stage_task_{event_id}_{stage_id}')],
        [InlineKeyboardButton("💡 Hints", callback_data=f'edit_stage_hints_{event_id}_{stage_id}')],
        [InlineKeyboardButton("🏆 Scoring", callback_data=f'edit_stage_scoring_{event_id}_{stage_id}')],
        [InlineKeyboardButton("⏱️ Timers", callback_data=f'edit_stage_timers_{event_id}_{stage_id}')],
        [InlineKeyboardButton("📎 Materials", callback_data=f'edit_stage_materials_{event_id}_{stage_id}')],
        [InlineKeyboardButton("🔙 Back to Stages", callback_data=f'list_stages_{event_id}')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(message, reply_markup=reply_markup)

async def list_stages_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /list_stages <event_id> command."""
    args = context.args
    user_id = update.effective_user.id
    
    if not args:
        await update.message.reply_text(
            "❌ Please specify event ID: `/list_stages <event_id>`\n"
            "Example: `/list_stages 12345`"
        )
        return
    
    try:
        event_id = int(args[0])
    except ValueError:
        await update.message.reply_text("❌ Event ID must be a number")
        return
    
    try:
        # Load event and stages from database
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        event = db_manager.get_event(event_id)
        if not event:
            await update.message.reply_text(f"❌ Event #{event_id} not found")
            return
        
        if event.creator_id != user_id:
            await update.message.reply_text(f"❌ You don't have permission to view event #{event_id}")
            return
        
        stages = db_manager.get_stages(event_id)
        
        if not stages:
            stages_text = f"""
🏗️ Stages for Event #{event_id}

Event: "{event.title}"
Mode: {event.mode.title()}
Status: {event.status.title()} (0 stages)

📋 No stages created yet

Ready to add your first stage?

💡 Stage Ideas for Vilnius:
• Cathedral Square exploration
• Uzupis Republic discovery
• Gediminas Tower challenge
• Old Town treasure hunt
• Traditional market quest

Each stage needs:
• Title and narrative
• Task for players
• Correct answers
• Point value
"""
            
            keyboard = [
                [InlineKeyboardButton("➕ Add First Stage", callback_data=f'add_stage_{event_id}')],
                [InlineKeyboardButton("🔙 Back to Events", callback_data='list_events')]
            ]
        else:
            # Calculate totals
            total_points = sum(stage.base_points or 0 for stage in stages)
            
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
            
            # Add management buttons
            keyboard.extend([
                [InlineKeyboardButton("➕ Add New Stage", callback_data=f'add_stage_{event_id}')],
                [InlineKeyboardButton("🔄 Reorder Stages", callback_data=f'reorder_stages_{event_id}')],
            ])
            
            # Publishing button
            if event.status == 'draft':
                keyboard.append([InlineKeyboardButton("📤 Publish Event", callback_data=f'publish_event_{event_id}')])
            else:
                keyboard.append([InlineKeyboardButton("👁️ Event Published", callback_data=f'event_info_{event_id}')])
            
            keyboard.append([InlineKeyboardButton("🔙 Back to Events", callback_data='list_events')])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(stages_text, reply_markup=reply_markup)
        
    except Exception as e:
        await update.message.reply_text(f"""
❌ Error Loading Stages

There was a problem loading stages for event #{event_id}.
Error: {str(e)}

Please try again or contact support.
""")

async def delete_stage_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /delete_stage <event_id> <stage_id> command."""
    args = context.args
    
    if len(args) < 2:
        await update.message.reply_text(
            "❌ Please specify both IDs: `/delete_stage <event_id> <stage_id>`\n"
            "Example: `/delete_stage 12345 3`"
        )
        return
    
    try:
        event_id = int(args[0])
        stage_id = int(args[1])
    except ValueError:
        await update.message.reply_text("❌ Both IDs must be numbers")
        return
    
    # TODO: Load stage details for confirmation
    
    message = f"""
🗑️ Delete Stage #{stage_id}

⚠️ Warning: This action cannot be undone!

Stage: "Sample Stage Title"
Event: Event #{event_id}

This will:
• Remove the stage permanently
• Renumber following stages
• Update stage transitions

Are you sure?
"""
    
    keyboard = [
        [InlineKeyboardButton("❌ Yes, Delete Stage", callback_data=f'confirm_delete_stage_{event_id}_{stage_id}')],
        [InlineKeyboardButton("🔙 Cancel", callback_data=f'list_stages_{event_id}')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(message, reply_markup=reply_markup)

async def duplicate_stage_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /duplicate_stage <event_id> <stage_id> command."""
    args = context.args
    
    if len(args) < 2:
        await update.message.reply_text(
            "❌ Please specify both IDs: `/duplicate_stage <event_id> <stage_id>`\n"
            "Example: `/duplicate_stage 12345 2`"
        )
        return
    
    try:
        event_id = int(args[0])
        stage_id = int(args[1])
    except ValueError:
        await update.message.reply_text("❌ Both IDs must be numbers")
        return
    
    # TODO: Duplicate stage in database
    
    await update.message.reply_text(f"""
📋 Stage Duplicated Successfully!

Original: Stage #{stage_id}
Copy: Stage #{stage_id + 1} "Sample Stage Title (Copy)"

✅ Copied:
• Title and narrative
• Task and answers  
• Hints and penalties
• Scoring settings
• Timer settings
• Materials

Use `/edit_stage {event_id} {stage_id + 1}` to customize the copy.
""")

# ============================================================================
# PHASE 2: EVENT PUBLISHING & VERSIONING
# ============================================================================

# ============================================================================
# PHASE 3: SESSION LIFECYCLE HELPERS
# ============================================================================

async def send_stage_to_team(bot, session, team, stage_data):
    """Send a stage challenge to a team via the session chat."""
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Start timer for this stage
        stage_index = stage_data['order_index']
        time_limit = stage_data.get('time_limit')
        if time_limit:
            db_manager.start_stage_timer(team.id, stage_index, time_limit)
        
        # Build stage message
        stage_message = f"""
🎯 Stage {stage_data['order_index']}: {stage_data['title']}

📖 Story:
{stage_data['narrative']}

🎮 Your Mission:
{stage_data.get('task_description', 'Complete the challenge described above')}

📊 Challenge Details:
• Points: {stage_data.get('base_points', 0)} base points
• Task Type: {stage_data.get('task_type', 'auto').title()}
"""

        # Add timing information
        if time_limit:
            stage_message += f"• Time Limit: {time_limit} minutes ⏰\n"
        
        # Add hint information
        hints = stage_data.get('hints', [])
        if hints:
            hint_delay = stage_data.get('hint_delay_minutes', 5)
            stage_message += f"• Hints Available: {len(hints)} (after {hint_delay} min)\n"
        
        # Add scoring details
        stage_message += f"""
💰 Scoring System:
• Base Points: {stage_data.get('base_points', 0)}
• Speed Bonus: Up to 50% for quick answers ⚡
• Streak Bonus: 20% per consecutive correct answer 🔥
• Hint Penalty: -10% per hint used 💡
"""

        if time_limit:
            stage_message += f"• Time Bonus: Full bonus if completed under 5 minutes\n"

        stage_message += f"""
📝 How to Answer:
Simply type your answer in this chat. The bot will automatically check it!

💡 Team Commands:
• Type `hint` for a clue (costs points)
• Type `progress` to see your stats
• Type `leaderboard` to see rankings

🚀 Timer started! Good luck {team.name}!
"""
        
        keyboard = [
            [InlineKeyboardButton("💡 Get Hint", callback_data=f'hint_{team.id}_{stage_data["order_index"]}')],
            [InlineKeyboardButton("📊 Team Progress", callback_data=f'team_progress_{team.id}')],
            [InlineKeyboardButton("🏆 Leaderboard", callback_data=f'leaderboard_{session.id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Send stage image first if available
        materials = stage_data.get('materials', {})
        images = materials.get('images', [])
        
        if images:
            try:
                # Send the first image with the stage message as caption
                image = images[0]
                file_id = image.get('file_id')
                caption = image.get('caption', '')
                
                if file_id:
                    # Try to send using Telegram file_id first (faster)
                    await bot.send_photo(
                        chat_id=session.tg_chat_id,
                        photo=file_id,
                        caption=caption or f"📸 Stage {stage_data['order_index']}: {stage_data['title']}\n\n{stage_data['narrative'][:100]}{'...' if len(stage_data['narrative']) > 100 else ''}"
                    )
                    
                    # Send the full stage message separately
                    await bot.send_message(
                        chat_id=session.tg_chat_id,
                        text=stage_message,
                        reply_markup=reply_markup
                    )
                else:
                    # Fallback: send message without image
                    logger.warning(f"No file_id found for stage image in stage {stage_data['order_index']}")
                    await bot.send_message(
                        chat_id=session.tg_chat_id,
                        text=stage_message,
                        reply_markup=reply_markup
                    )
                    
            except Exception as e:
                logger.error(f"Error sending stage image: {e}")
                # Fallback: send message without image
                await bot.send_message(
                    chat_id=session.tg_chat_id,
                    text=stage_message,
                    reply_markup=reply_markup
                )
        else:
            # No image, send message normally
            await bot.send_message(
                chat_id=session.tg_chat_id,
                text=stage_message,
                reply_markup=reply_markup
            )
        
        # Send timer warning if there's a time limit
        if time_limit and time_limit <= 30:  # Only for shorter challenges
            import asyncio
            
            # Schedule warning at 75% of time limit
            warning_time = time_limit * 0.75 * 60  # Convert to seconds
            
            async def send_warning():
                await asyncio.sleep(warning_time)
                try:
                    remaining = time_limit * 0.25
                    await bot.send_message(
                        chat_id=session.tg_chat_id,
                        text=f"""
⏰ Time Warning for {team.name}

{remaining:.1f} minutes remaining for Stage {stage_index}!

🎯 {stage_data['title']}
💡 Need a hint? Type `hint`
"""
                    )
                except Exception as e:
                    logger.error(f"Error sending timer warning: {e}")
            
            # Start warning task in background
            asyncio.create_task(send_warning())
        
    except Exception as e:
        logger.error(f"Error sending stage to team {team.id}: {e}")

# ============================================================================
# PHASE 4: ADMIN COMMANDS & MODERATION
# ============================================================================

# Admin commands removed - keeping only minimal functionality

# ============================================================================
# PHASE 6: ANALYTICS, LEADERBOARDS & DATA EXPORT
# ============================================================================

# Analytics, leaderboard, and export commands removed - keeping only minimal functionality

# ============================================================================
# PHASE 2: EVENT PUBLISHING & VERSIONING (CONTINUED)
# ============================================================================

async def create_session_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /create_session <event_id> command."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update, context)
        return
        
    args = context.args
    user_id = update.effective_user.id
    chat = update.effective_chat
    
    if not args:
        await update.message.reply_text(
            "❌ Please specify event ID: `/create_session <event_id>`\n"
            "Example: `/create_session 12345`"
        )
        return
    
    try:
        event_id = int(args[0])
    except ValueError:
        await update.message.reply_text("❌ Event ID must be a number")
        return
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Check if event exists and is published
        event = db_manager.get_event(event_id)
        if not event:
            await update.message.reply_text(f"❌ Event #{event_id} not found")
            return
        
        if event.status != 'published':
            await update.message.reply_text(f"""
❌ Event Not Published

Event #{event_id} "{event.title}" is not published yet.

Status: {event.status.title()}
Required: Published

Use `/publish_event {event_id}` to publish the event first.
""")
            return
        
        # Create session (status 'ready', tg_chat_id=None)
        session = db_manager.create_session_from_event(event_id, user_id)
        
        success_message = f"""
🎮 Session Created Successfully!

📋 Session Details:
• Session ID: #{session.id}
• Event: "{event.title}"
• Status: Ready
• Creator: {update.effective_user.first_name}

🚀 Next Steps:
1. Add me to your group chat as admin
2. Use `/session_start session:{session.id}` in the group
3. Players can join and start playing!

💡 Session Code: {session.settings.get('session_code', 'N/A')}
"""
        
        # Create interactive buttons
        keyboard = [
            [InlineKeyboardButton("🎮 Start Session", callback_data=f'session_start_{session.id}')],
            [InlineKeyboardButton("📊 Session Status", callback_data=f'session_status_{session.id}')],
            [InlineKeyboardButton("📋 My Sessions", callback_data='list_sessions')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(success_message, reply_markup=reply_markup)
        
    except Exception as e:
        await update.message.reply_text(f"""
❌ Error Creating Session

There was a problem creating the session.
Error: {str(e)}

Please try again or contact support.
""")

async def session_start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /session_start command with robust parsing."""
    args = context.args
    user_id = update.effective_user.id
    chat = update.effective_chat
    
    # Get locale from appropriate context
    from bot.i18n import t, get_lang
    locale = get_lang(context)
    
    # Ensure user exists
    from database.db_manager import DatabaseManager
    db_manager = DatabaseManager()
    db_manager.ensure_user(user_id, update.effective_user.username, update.effective_user.first_name)
    
    # Check permissions based on chat type
    if chat.type == 'private':
        # Private chat - admin only
        if not await check_admin_access(update):
            await send_access_denied(update, context)
            return
    elif chat.type in ['group', 'supergroup']:
        # Group chat - group admin only
        if not await check_group_admin_access(update):
            await update.message.reply_text(t('permission_denied', locale))
            return
    else:
        await update.message.reply_text(t('error_generic', locale, error="This command only works in private or group chats"))
        return
    
    if not args:
        await update.message.reply_text(t('session_start_usage', locale))
        return
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Parse argument with robust validation
        arg = args[0].strip()
        
        # Parse session:<id> format
        if arg.startswith('session:'):
            try:
                session_id = int(arg.split(':')[1])
                if session_id <= 0:
                    raise ValueError("Invalid session ID")
            except (ValueError, IndexError):
                await update.message.reply_text(t('session_start_invalid_format', locale, 
                    format_type="session", example="session:123"))
                return
            
            # Start existing session
            session = db_manager.get_session_by_id(session_id)
            if not session:
                await update.message.reply_text(t('session_not_found', locale, session_id=session_id))
                return
            
            # Check if user is the creator
            if session.settings.get('creator_id') != user_id:
                await update.message.reply_text(t('session_creator_only', locale))
                return
            
            # Start the session
            started_session = db_manager.start_session(session_id, chat.id)
            
            # Get event details for the message
            event_version = db_manager.get_event_version(started_session.event_version_id)
            event_data = event_version.snapshot_data['event']
            
            # Create success message with join CTA
            await _send_session_start_success(update, context, started_session, event_data, is_new_session=False)
            
        # Parse event:<id> format
        elif arg.startswith('event:'):
            try:
                event_id = int(arg.split(':')[1])
                if event_id <= 0:
                    raise ValueError("Invalid event ID")
            except (ValueError, IndexError):
                await update.message.reply_text(t('session_start_invalid_format', locale,
                    format_type="event", example="event:123"))
                return
            
            # Check if event exists and is published
            event = db_manager.get_event(event_id)
            if not event:
                await update.message.reply_text(t('event_not_found', locale, event_id=event_id))
                return
            
            if event.status != 'published':
                await update.message.reply_text(t('event_not_published_session', locale,
                    event_id=event_id, title=event.title, status=event.status.title()))
                return
            
            # Create and start new session immediately
            session = db_manager.create_session_from_event(event_id, user_id)
            started_session = db_manager.start_session(session.id, chat.id)
            
            # Create success message with join CTA
            await _send_session_start_success(update, context, started_session, {'title': event.title}, is_new_session=True)
            
        # Backward compatibility - treat as session ID (deprecated)
        else:
            try:
                session_id = int(arg)
                if session_id <= 0:
                    raise ValueError("Invalid session ID")
            except ValueError:
                await update.message.reply_text(t('session_start_invalid_format_generic', locale))
                return
            
            session = db_manager.get_session_by_id(session_id)
            if not session:
                await update.message.reply_text(t('session_not_found', locale, session_id=session_id))
                return
            
            if session.settings.get('creator_id') != user_id:
                await update.message.reply_text(t('session_creator_only', locale))
                return
            
            started_session = db_manager.start_session(session_id, chat.id)
            
            # Get event details
            event_version = db_manager.get_event_version(started_session.event_version_id)
            event_data = event_version.snapshot_data['event']
            
            # Create success message with join CTA
            await _send_session_start_success(update, context, started_session, event_data, is_new_session=False)
            
    except Exception as e:
        logger.error(f"Error in session_start_command: {e}")
        await update.message.reply_text(t('session_start_error', locale, error=str(e)))

async def session_end_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /session_end command."""
    user_id = update.effective_user.id
    chat = update.effective_chat
    
    # Get locale from appropriate context
    from bot.i18n import t, get_lang
    locale = get_lang(context)
    
    # Ensure user exists
    from database.db_manager import DatabaseManager
    db_manager = DatabaseManager()
    db_manager.ensure_user(user_id, update.effective_user.username, update.effective_user.first_name)
    
    # Check permissions based on chat type
    if chat.type == 'private':
        # Private chat - admin only
        if not await check_admin_access(update):
            await send_access_denied(update, context)
            return
    elif chat.type in ['group', 'supergroup']:
        # Group chat - group admin only
        if not await check_group_admin_access(update):
            await update.message.reply_text(t('permission_denied', locale))
            return
    else:
        await update.message.reply_text(t('error_generic', locale, error="This command only works in private or group chats"))
        return
    
    try:
        # Get active session for this chat
        session = db_manager.get_active_session_for_chat(chat.id)
        if not session:
            await update.message.reply_text(t('no_active_session_end', locale))
            return
        
        # End the session
        from datetime import datetime
        session.status = 'ended'
        session.ended_at = datetime.utcnow()
        
        with db_manager.get_session() as db_session:
            db_session.merge(session)
            db_session.commit()
        
        await update.message.reply_text(t('session_ended', locale,
            session_id=session.id,
            event_title=session.name or "Unknown Event"
        ))
        
        logger.info(f"Session {session.id} ended by user {user_id} in chat {chat.id}")
        
    except Exception as e:
        logger.error(f"Error in session_end_command: {e}")
        await update.message.reply_text(t('session_end_error', locale, error=str(e)))

async def _send_session_start_success(update: Update, context: ContextTypes.DEFAULT_TYPE, 
                                    started_session, event_data: dict, is_new_session: bool) -> None:
    """Send session start success message with join CTA."""
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    from bot.i18n import t, get_lang
    
    # Get locale from appropriate context
    locale = get_lang(context)
    
    # Create join CTA with inline keyboard
    keyboard = [
        [InlineKeyboardButton(t('join_team_button', locale), callback_data=f'join_team_{started_session.id}')],
        [InlineKeyboardButton(t('session_status_button', locale), callback_data=f'session_status_{started_session.id}')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    # Choose appropriate message based on whether it's a new session
    if is_new_session:
        message = t('session_created_started', locale,
            session_id=started_session.id,
            event_title=event_data['title'],
            player_instructions=t('session_start_player_instructions', locale))
    else:
        message = t('session_started', locale,
            session_id=started_session.id,
            event_title=event_data['title'],
            player_instructions=t('session_start_player_instructions', locale))
    
    await update.message.reply_text(message, reply_markup=reply_markup)
    
    # Post first stage to group if this is a group chat
    if update.effective_chat.type in ['group', 'supergroup']:
        try:
            from database.db_manager import DatabaseManager
            db_manager = DatabaseManager()
            
            # Get event version and stages
            event_version = db_manager.get_event_version(started_session.event_version_id)
            stages = event_version.snapshot_data.get('stages', [])
            
            if stages:
                # Post first stage to group
                await send_stage_to_all_members(context.bot, started_session, stages[0])
                logger.info(f"Posted first stage to group {started_session.tg_chat_id}")
            else:
                logger.warning(f"No stages found for session {started_session.id}")
        except Exception as e:
            logger.error(f"Error posting first stage: {e}")

async def session_status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /session_status command."""
    user_id = update.effective_user.id
    chat = update.effective_chat
    
    # Get locale from appropriate context
    from bot.i18n import t, get_lang
    locale = get_lang(context)
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        if chat.type == 'private':
            # Check admin access for private chats
            if not await check_admin_access(update):
                await send_access_denied(update, context)
                return
            
            # Show sessions created by this admin
            sessions = db_manager.get_sessions_by_creator(user_id)
            
            if not sessions:
                await update.message.reply_text(t('no_sessions_created', locale))
                return
            
            sessions_text = t('your_sessions_header', locale, count=len(sessions))
            
            keyboard = []
            
            for session in sessions:
                # Get event details
                event_version = db_manager.get_event_version(session.event_version_id)
                event_title = event_version.snapshot_data['event']['title']
                
                # Get team count
                teams = db_manager.get_teams(session.id)
                team_count = len(teams)
                
                # Status emoji
                status_emoji = {
                    'ready': '🟡',
                    'running': '🟢', 
                    'paused': '🟠',
                    'finished': '🔴'
                }.get(session.status, '⚪')
                
                # Format chat info
                chat_info = f"Chat {session.tg_chat_id}" if session.tg_chat_id else "Not started"
                
                sessions_text += t('session_list_item', locale,
                    session_id=session.id,
                    status_emoji=status_emoji,
                    event_title=event_title,
                    status=session.status.title(),
                    team_count=team_count,
                    chat_info=chat_info,
                    created_date=session.created_at.strftime('%m-%d %H:%M')
                )
                
                keyboard.append([
                    InlineKeyboardButton(t('session_button', locale, session_id=session.id), callback_data=f'session_status_{session.id}'),
                    InlineKeyboardButton(t('manage_button', locale), callback_data=f'session_manage_{session.id}')
                ])
            
            keyboard.append([InlineKeyboardButton(t('back_to_menu', locale), callback_data='back_to_start')])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(sessions_text, reply_markup=reply_markup)
            
        else:
            # Show session for this group - select by tg_chat_id
            session = db_manager.get_active_session_for_chat(chat.id)
            
            if not session:
                await update.message.reply_text(t('no_active_session_group', locale))
                return
            
            # Get session details
            event_version = db_manager.get_event_version(session.event_version_id)
            event_title = event_version.snapshot_data['event']['title']
            
            # Get team count
            teams = db_manager.get_teams(session.id)
            team_count = len(teams)
            
            # Status emoji
            status_emoji = {
                'ready': '🟡 Ready',
                'running': '🟢 Running', 
                'paused': '🟠 Paused',
                'finished': '🔴 Finished'
            }.get(session.status, '⚪ Unknown')
            
            # Format started time
            started_time = session.started_at.strftime('%Y-%m-%d %H:%M') if session.started_at else t('not_started', locale)
            
            session_text = t('group_session_status', locale,
                session_id=session.id,
                event_title=event_title,
                status_emoji=status_emoji,
                team_count=team_count,
                chat_title=chat.title if chat.title else f"Chat {chat.id}",
                created_date=session.created_at.strftime('%Y-%m-%d %H:%M'),
                started_time=started_time,
                session_code=session.settings.get('session_code', 'N/A')
            )
            
            keyboard = [
                [InlineKeyboardButton(t('full_status_button', locale), callback_data=f'session_status_{session.id}')],
                [InlineKeyboardButton(t('leaderboard_button', locale), callback_data=f'leaderboard_score_{session.id}')],
                [InlineKeyboardButton(t('teams_button', locale), callback_data=f'session_teams_{session.id}')]
            ]
            
            if session.status == 'running':
                keyboard.append([InlineKeyboardButton(t('pause_button', locale), callback_data=f'session_pause_{session.id}')])
            elif session.status == 'paused':
                keyboard.append([InlineKeyboardButton(t('resume_button', locale), callback_data=f'session_resume_{session.id}')])
            
            if session.status in ['running', 'paused']:
                keyboard.append([InlineKeyboardButton(t('end_session_button', locale), callback_data=f'session_end_{session.id}')])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(session_text, reply_markup=reply_markup)
            
    except Exception as e:
        await update.message.reply_text(t('session_status_error', locale, error=str(e)))

async def join_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /join command."""
    user = update.effective_user
    chat = update.effective_chat
    
    # Get locale from appropriate context
    from bot.i18n import t, get_lang
    locale = get_lang(context)
    
    # Only works in group chats
    if chat.type == 'private':
        await update.message.reply_text(t('join_private_chat_error', locale))
        return
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Ensure user exists
        db_manager.ensure_user(user.id, user.username, user.first_name)
        
        # Get running session for this chat
        session_info = db_manager.get_running_session_by_chat(chat.id)
        
        if not session_info:
            await update.message.reply_text(t('no_active_session_join', locale))
            return
        
        # Check if player already joined
        existing_player_id = db_manager.get_player_by_session_and_user(session_info['id'], user.id)
        
        if existing_player_id:
            await update.message.reply_text(t('already_joined', locale))
            return
        
        # Join the session
        player_id = db_manager.join_session(
            session_id=session_info['id'],
            user_id=user.id,
            username=user.username,
            first_name=user.first_name
        )
        
        # Get session details for confirmation
        event_version = db_manager.get_event_version(session_info['event_version_id'])
        event_data = event_version.snapshot_data['event']
        
        await update.message.reply_text(t('join_success', locale,
            player_name=user.first_name,
            event_title=event_data['title'],
            team_name="Default Team",
            session_id=session_info['id'],
            player_count=1  # Simplified for now
        ))
        
    except ValueError as e:
        await update.message.reply_text(t('join_error', locale, error=str(e)))
    except Exception as e:
        await update.message.reply_text(t('join_error_generic', locale, error=str(e)))

async def set_lang_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /set_lang command for language switching."""
    args = context.args
    chat = update.effective_chat
    
    # Get current locale for this command
    from bot.i18n import t, get_lang
    current_locale = get_lang(context)
    
    if not args:
        await update.message.reply_text(t('set_lang_usage', current_locale))
        return
    
    language = args[0].lower()
    
    if language not in ['en', 'ru']:
        await update.message.reply_text(t('set_lang_invalid', current_locale))
        return
    
    # Set language for context
    from bot.i18n import set_language_for_context
    set_language_for_context(context, language)
    
    # Get localized confirmation message using the NEW language
    language_name = 'English' if language == 'en' else 'Русский'
    message = t('set_lang_success', language, language=language_name)
    
    await update.message.reply_text(message)

async def publish_event_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /publish_event <event_id> command."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update, context)
        return
        
    args = context.args
    user_id = update.effective_user.id
    
    if not args:
        await update.message.reply_text(
            "❌ Please specify event ID: `/publish_event <event_id>`\n"
            "Example: `/publish_event 12345`"
        )
        return
    
    try:
        event_id = int(args[0])
    except ValueError:
        await update.message.reply_text("❌ Event ID must be a number")
        return
    
    try:
        # Validate event and get details
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        event = db_manager.get_event(event_id)
        if not event:
            await update.message.reply_text(f"❌ Event #{event_id} not found")
            return
        
        if event.creator_id != user_id:
            await update.message.reply_text(f"❌ You don't have permission to publish event #{event_id}")
            return
        
        if event.status == 'published':
            await update.message.reply_text(f"❌ Event #{event_id} is already published")
            return
        
        # Validate event is ready for publishing
        validation = db_manager.validate_event_for_publishing(event_id)
        
        # Build checklist
        checklist_items = []
        
        # Event basics
        if event.title and event.title.strip():
            checklist_items.append("✅ Event has title")
        else:
            checklist_items.append("❌ Event has no title")
        
        if event.description and event.description.strip():
            checklist_items.append("✅ Event has description")
        else:
            checklist_items.append("⚠️ Event has no description")
        
        # Stages
        if validation['stage_count'] > 0:
            checklist_items.append(f"✅ {validation['stage_count']} stage(s) configured")
        else:
            checklist_items.append("❌ No stages configured")
        
        # Validation results
        if len(validation['errors']) == 0:
            checklist_items.append("✅ All stages have valid configuration")
        else:
            checklist_items.append("❌ Some stages have configuration errors")
        
        # Build message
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
                [InlineKeyboardButton("🔧 Fix Issues First", callback_data=f'list_stages_{event_id}')],
                [InlineKeyboardButton("🔙 Cancel", callback_data='list_events')]
            ]
        else:
            keyboard = [
                [InlineKeyboardButton("📤 Yes, Publish Event", callback_data=f'confirm_publish_{event_id}')],
                [InlineKeyboardButton("🔧 Review Stages", callback_data=f'list_stages_{event_id}')],
                [InlineKeyboardButton("🔙 Cancel", callback_data='list_events')]
            ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(message, reply_markup=reply_markup)
        
    except Exception as e:
        await update.message.reply_text(f"""
❌ Error Checking Event

There was a problem accessing event #{event_id}.
Error: {str(e)}

Please try again or contact support.
""")

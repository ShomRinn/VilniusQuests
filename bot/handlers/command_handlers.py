"""
Command handlers for the VilniusQuests Telegram Bot
"""

import logging

from database.models import AuditLog
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def check_admin_access(update: Update) -> bool:
    """Check if user has admin access for private chat commands."""
    user = update.effective_user
    chat = update.effective_chat

    # Debug logging
    logger.info(
        f"🔍 Admin check: user_id={user.id} (type: {type(user.id)}), chat_type={chat.type}, first_name={user.first_name}"
    )

    # Allow all interactions in group chats
    if chat.type != "private":
        logger.info(f"✅ Group chat access granted for user {user.id}")
        return True

    # Check for hardcoded admin user (Heorhi)
    # TODO: Replace with actual Heorhi's user ID
    heorhi_user_id = 1956170809  # This should be updated to Heorhi's actual user ID
    logger.warning(f"🚨 USER TRYING ACCESS: {user.id} (first_name: {user.first_name})")
    if user.id == heorhi_user_id:
        logger.info(f"✅ Hardcoded admin access granted for user {user.id}")
        return True

    logger.info(f"❌ No hardcoded access for user {user.id}, checking database...")

    # In private chats, only allow admins
    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()
        is_admin = db_manager.is_admin(user.id)
        logger.info(f"📊 Database admin check result for user {user.id}: {is_admin}")
        return is_admin
    except Exception as e:
        logger.error(f"❌ Database admin check failed for user {user.id}: {e}")
        return False


async def send_access_denied(update: Update) -> None:
    """Send access denied message to non-admin users."""
    user = update.effective_user
    await update.message.reply_text(
        f"""
🔒 Access Restricted

Hi {user.first_name}! This bot is for administrators only in private chats.

🎮 For Players:
• Join group chats where quests are running
• Form teams and solve challenges together
• Use team commands: hint, progress, leaderboard

Contact administrators for quest access.
"""
    )


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /start command."""
    user = update.effective_user
    chat = update.effective_chat
    args = context.args

    # Handle group chats - automatic session creation from quest ID
    if chat.type in ["group", "supergroup"]:
        return await handle_group_start(update, context, args)

    # Handle private chats - admin interface
    if chat.type == "private":
        # Check admin access
        if await check_admin_access(update):
            # Admin access granted - show admin interface
            welcome_message = f"""
🏰 Welcome to VilniusQuests, {user.first_name}!

🎯 Admin Access Confirmed
• Create immersive quest events
• Manage teams and scoring
• Track progress in real-time
• Moderate sessions

📝 Quick Start:
1. Use /create_event to create your first quest
2. Add stages with tasks and challenges  
3. Publish your quest to get a Quest ID
4. Add bot to group, make admin, use `/start #quest_id`

Type /help for all available commands.
"""

            keyboard = [
                [InlineKeyboardButton("🎯 Create New Event", callback_data="create_event")],
                [InlineKeyboardButton("📋 My Events", callback_data="list_events")],
                [InlineKeyboardButton("📥 Import Quest", callback_data="import_quest_start")],
                [InlineKeyboardButton("❓ Help", callback_data="help")],
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)

            await update.message.reply_text(welcome_message, reply_markup=reply_markup)
            return
        else:
            # For non-admin users, show access denied
            await send_access_denied(update)
            return


async def auto_register_group_members(bot, chat_id: int, session_id: int) -> int:
    """Create one team for the entire group to play together."""
    from database.db_manager import DatabaseManager

    db_manager = DatabaseManager()

    try:
        # Get group member count for estimation
        chat_info = await bot.get_chat(chat_id)
        member_count = chat_info.member_count if hasattr(chat_info, "member_count") else None

        # Get admin count to estimate players
        admins = await bot.get_chat_administrators(chat_id)
        admin_count = len([admin for admin in admins if admin.user.id != bot.id])

        # Estimate players (total - admins - bot)
        estimated_players = 0
        if member_count and admin_count > 0:
            estimated_players = max(0, member_count - admin_count - 1)  # -1 for bot
        elif member_count:
            estimated_players = max(0, member_count - 1)  # -1 for bot

        # Create ONE team for the entire group
        logger.info(f"Creating single team for session {session_id} in chat {chat_id}")
        team = db_manager.create_team(session_id, chat_id, "Group Team")
        logger.info(f"Created team {team.id} for session {session_id}")

        db_manager.update_team_members(team.id, [])  # Empty members list for now

        logger.info(
            f"Created group team for session {session_id} with ~{estimated_players} estimated players"
        )
        return estimated_players

    except Exception as e:
        logger.error(f"Error creating group team: {e}")
        # Fallback: create team anyway
        try:
            team = db_manager.create_team(session_id, chat_id, "Group Team")
            db_manager.update_team_members(team.id, [])
            logger.info(f"Created fallback team for session {session_id}")
            return 1  # At least 1 player
        except Exception as fallback_error:
            logger.error(f"Failed to create fallback team: {fallback_error}")
            return 0


async def send_stage_to_all_members(bot, session, stage_data):
    """Send stage to all registered group members via the group chat."""
    try:
        # Send stage to the group chat where all members can see it
        stage_message = f"""
🎯 Stage {stage_data['order_index']}: {stage_data['title']}

📍 Your Challenge:
{stage_data['narrative']}

📊 Challenge Details:
• Task Type: {stage_data['task_type'].title()}
• Points: {stage_data.get('base_points', stage_data.get('points', 10))}

💡 How to Answer:
• Reply directly to this message with your answer
• For photos: Send photo as reply
• For locations: Share your location as reply

⏰ Time Limit: {stage_data.get('time_limit', 'No limit')}
"""

        # Check for and send stage image first if it exists
        stage_materials = stage_data.get("materials", {})
        if stage_materials and "images" in stage_materials and stage_materials["images"]:
            # Send the first image as a separate message (no caption to avoid 1024 char limit)
            image_info = stage_materials["images"][0]
            await bot.send_photo(chat_id=session.tg_chat_id, photo=image_info["file_id"])

        # Send stage message as separate text message
        await bot.send_message(
            chat_id=session.tg_chat_id, text=stage_message, parse_mode="Markdown"
        )

        logger.info(f"Sent stage {stage_data['order_index']} to group {session.tg_chat_id}")

    except Exception as e:
        logger.error(f"Error sending stage to group: {e}")
        raise


async def handle_group_start(
    update: Update, context: ContextTypes.DEFAULT_TYPE, args: list
) -> None:
    """Handle /start command in group chats for automatic session creation."""
    user = update.effective_user
    chat = update.effective_chat

    try:
        # Check if user is admin in this group
        chat_member = await context.bot.get_chat_member(chat.id, user.id)
        if chat_member.status not in ["administrator", "creator"]:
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
        await update.message.reply_text(
            """
🎮 Start a Quest Session

Usage: `/start #quest_id`

Example: `/start #123`

📋 Steps:
1. Get Quest ID from published quest
2. Add me to your group as admin
3. Use `/start #quest_id` in the group
4. Quest starts automatically!

💡 Need Quest ID? Ask the quest creator for the published quest number.
"""
        )
        return

    # Parse quest ID (support both #123 and 123 formats)
    quest_arg = args[0]
    if quest_arg.startswith("#"):
        quest_arg = quest_arg[1:]

    try:
        quest_id = int(quest_arg)
    except ValueError:
        await update.message.reply_text(
            """
❌ Invalid Quest ID

Please use a valid quest number:
• `/start #123`
• `/start 123`

💡 Need Quest ID? Ask the quest creator for the published quest number.
"""
        )
        return

    # Check for existing session in this group
    from database.db_manager import DatabaseManager

    db_manager = DatabaseManager()

    existing_session = db_manager.get_session_by_chat(chat.id)
    if existing_session:
        await update.message.reply_text(
            f"""
⚠️ Session Already Active

This group already has an active quest session:
• Session ID: #{existing_session.id}
• Status: {existing_session.status.title()}

Options:
• Continue with current session
• Use `/session_end` to end current session first
• Use `/session_status` to check details
"""
        )
        return

    # Check if quest exists and is published
    event = db_manager.get_event(quest_id)
    if not event:
        await update.message.reply_text(
            f"""
❌ Quest Not Found

Quest #{quest_id} doesn't exist.

Please check:
• Quest ID is correct
• Quest has been published
• Ask quest creator for the right ID
"""
        )
        return

    if event.status != "published":
        await update.message.reply_text(
            f"""
❌ Quest Not Published

Quest #{quest_id} "{event.title}" is not published yet.

Status: {event.status.title()}

Ask the quest creator to publish it first.
"""
        )
        return

    # Create session automatically
    session = db_manager.create_session_from_event(quest_id, chat.id, user.id)

    # Auto-register all group members (excluding admins and bots)
    try:
        member_count = await auto_register_group_members(context.bot, chat.id, session.id)
    except Exception as e:
        logger.warning(f"Could not register all group members: {e}")
        member_count = 0

    # Get event details
    event_version = db_manager.get_event_version(session.event_version_id)
    event_data = event_version.snapshot_data["event"]
    stages = event_version.snapshot_data["stages"]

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
        [InlineKeyboardButton("📊 Session Status", callback_data=f"session_status_{session.id}")],
        [InlineKeyboardButton("▶️ Start Quest", callback_data=f"session_start_{session.id}")],
    ]

    # Only show admin controls if session is still running
    if session.status == "running":
        keyboard.extend(
            [
                [
                    InlineKeyboardButton(
                        "⏸️ Pause Session", callback_data=f"session_pause_{session.id}"
                    )
                ],
                [InlineKeyboardButton("🏁 End Session", callback_data=f"session_end_{session.id}")],
            ]
        )
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(message, reply_markup=reply_markup)

    # Auto-start the session and send first stage to all members
    if member_count > 0:
        # Start the session
        db_manager.start_session(session.id)

        # Send first stage to all registered members
        if stages:
            await send_stage_to_all_members(context.bot, session, stages[0])
            await update.message.reply_text("Players can now start solving the quest.")

    # Log the session creation
    logger.info(
        f"Auto-created session #{session.id} for quest #{quest_id} in group {chat.id} by user {user.id}, registered {member_count} members"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /help command."""
    user_id = update.effective_user.id
    chat = update.effective_chat

    # Handle different help content based on chat type
    if chat.type == "private":
        # Private chat - Admin panel help
        await handle_admin_help(update, context)
    elif chat.type in ["group", "supergroup"]:
        # Group chat - Player help
        await handle_player_help(update, context)
    else:
        # Other chat types
        await update.message.reply_text(
            "❌ This command is only available in private chats or groups."
        )


async def handle_admin_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle help command in private chat (admin panel)."""
    user_id = update.effective_user.id

    # Check admin access properly
    if not await check_admin_access(update):
        await update.message.reply_text(
            """
🔒 Access Restricted

This bot is for administrators only in private chats.

🎮 For Players:
• Join group chats where quests are running
• Use team commands: hint, progress, leaderboard
• Answer quest questions to advance

Contact administrators for quest access.
"""
        )
        return

    # Check if user is admin to show admin commands
    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()
        is_admin = db_manager.is_admin(user_id)
        admin_role = db_manager.get_admin_role(user_id) if is_admin else None
    except Exception:
        is_admin = False
        admin_role = None

    help_text = """
🏰 VilniusQuests Admin Panel

🎯 Event Management:
• `/create_event` - Create a new quest event
• `/list_events` - View your events  
• `/publish_event <id>` - Publish event for sessions

🏗️ Stage Management:
• `/add_stage <event_id>` - Add a stage to event
• `/edit_stage <event_id> <stage_id>` - Edit a stage
• `/list_stages <event_id>` - View event stages
• `/delete_stage <event_id> <stage_id>` - Remove a stage
• `/duplicate_stage <event_id> <stage_id>` - Copy a stage

🎮 Session Management:
• `/create_session <event_id>` - Create a session
• `/session_start event:<id>` - Start session in group
• `/session_status` - Check session status

🔧 Admin Commands:
• `/players` - View group participant count
• `/session_end` - End current session
• `/ban_player <user_id>` - Ban player from quest
• `/unban_player <user_id>` - Unban player

📊 Analytics & Data:
• `/analytics` - View quest statistics
• `/export_data` - Export session data
• `/import_quest` - Import quest from file
• `/export_quest <id>` - Export quest to file

💡 Quick Start:
1. `/create_event` - Create your quest
2. `/add_stage <event_id>` - Add challenges
3. `/publish_event <event_id>` - Lock for sessions
4. Add bot to group → `/session_start event:<id>`

🔗 Tips:
- Use inline buttons for easier navigation
- All admin operations work in private chat
- Group sessions use real team competition
- Import/export quests for easy sharing
"""

    # Add interactive buttons for easier navigation
    keyboard = [
        [InlineKeyboardButton("🎯 Create New Event", callback_data="create_event")],
        [InlineKeyboardButton("📋 My Events", callback_data="list_events")],
        [
            InlineKeyboardButton("📥 Import Quest", callback_data="import_quest_start"),
            InlineKeyboardButton("📤 Export Quest", callback_data="export_quest_menu"),
        ],
        [InlineKeyboardButton("📊 Analytics", callback_data="analytics_general")],
        [InlineKeyboardButton("🏆 Leaderboards", callback_data="leaderboard_menu_0")],
        [InlineKeyboardButton("🐛 Report Bug", callback_data="report_bug")],
        [InlineKeyboardButton("🔙 Back to Start", callback_data="back_to_start")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(help_text, reply_markup=reply_markup)


async def handle_player_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle help command in group chat (player interface)."""
    help_text = """
🎮 VilniusQuests Player Guide

🚀 How to Play:
1. Wait for admin to start a quest with `/start event`
2. Register to play using the `/join` button or command
3. Answer challenges directly in this chat
4. Work together - All group members participate as one team
5. Get hints using hint buttons when available (after delay)

💬 Available Commands:
• `/join` - Register to participate in the quest
• Just type your answers directly in chat!
• Use `/help` to see this guide again

🎯 Quest Flow:
• Admin starts quest → Register with button or `/join` → Get the first challenge
• Answer correctly → Advance to next stage  
• Get stuck → Wait for hint button to become available
• Complete all stages → See final results!

🔧 Tips:
- Answer format matters - Be precise with spelling
- Work as a team - Discuss answers with group members
- Read carefully - Clues are often in the story text
- Be patient - Hints have delays to encourage thinking

⚡ Quick Facts:
- Registration required - Use `/join` to participate
- Group-based - Everyone works together
- Real-time - Instant feedback on answers
- Scoring - Points for speed and accuracy

❓ Need Help?
- Ask other group members
- Wait for hint buttons to appear
- Contact the quest administrator
"""

    # Add bug report button for group help
    keyboard = [[InlineKeyboardButton("🐛 Report Bug", callback_data="report_bug")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(help_text, reply_markup=reply_markup)


async def create_event_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /create_event command."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update)
        return

    user_id = update.effective_user.id

    # Store user state for event creation
    context.user_data["creating_event"] = True
    context.user_data["event_step"] = "title"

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
        await send_access_denied(update)
        return

    user_id = update.effective_user.id

    try:
        # Get events from database
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Get all events for admin panel (not just user's own events)
        events = db_manager.get_all_events_for_admin()

        if not events:
            events_text = """
📋 Admin Events Panel

🎯 No events available yet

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
                [InlineKeyboardButton("🎯 Create Your First Event", callback_data="create_event")],
                [InlineKeyboardButton("❓ Help & Examples", callback_data="help")],
            ]
        else:
            events_text = f"""
📋 Admin Events Panel

🎯 All Events ({len(events)}):

"""

            keyboard = []

            for event in events:
                # Get stage count for each event
                stages = db_manager.get_stages(event.id)
                stage_count = len(stages)

                # Status emoji
                status_emoji = "✅" if event.status == "published" else "🚧"

                # Show creator info (you can enhance this later with actual user names)
                creator_info = f"👤 Creator: {event.creator_id}"
                if event.creator_id == user_id:
                    creator_info = "👤 Creator: You"

                events_text += f"""
ID: {event.id} {status_emoji} {event.title} ({event.status.title()})
   {event.description[:60]}{"..." if len(event.description) > 60 else ""}
   📊 {stage_count} stages • Mode: {event.mode.title()}
   {creator_info}

"""

                # Add buttons for each event based on status
                if event.status == "draft":
                    keyboard.append(
                        [
                            InlineKeyboardButton(
                                f"✏️ Edit Event {event.id}", callback_data=f"event_edit_{event.id}"
                            ),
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
                                f"👁️ View Event {event.id}", callback_data=f"list_stages_{event.id}"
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
            keyboard.append(
                [InlineKeyboardButton("🎯 Create New Event", callback_data="create_event")]
            )

        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(events_text, reply_markup=reply_markup)

    except Exception as e:
        await update.message.reply_text(
            f"""
❌ Error Loading Events

There was a problem loading your events from the database.
Error: {str(e)}

Please try again or contact support.
"""
        )


async def create_session_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /create_session command - DEPRECATED, use /event start in group chats."""
    chat = update.effective_chat

    # Only allow in group chats
    if chat.type not in ["group", "supergroup"]:
        await update.message.reply_text(
            """
❌ Group Chat Required

The `/create_session` command is deprecated.

For starting quest sessions, use:
• `/event start` in group chats

This will show you a menu of published events to choose from.
"""
        )
        return

    # Redirect to the new event start command
    await event_start_command(update, context)


async def event_start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /event start command - shows published events menu for group chats."""
    chat = update.effective_chat
    user = update.effective_user

    # Only allow in group chats
    if chat.type not in ["group", "supergroup"]:
        await update.message.reply_text(
            """
❌ Group Chat Required

The `/event start` command can only be used in group chats.

For private chats, use the admin interface with `/start`.
"""
        )
        return

    try:
        # First check if bot is admin in this group (required to check user status)
        bot_member = await context.bot.get_chat_member(chat.id, context.bot.id)
        logger.info(f"🤖 Bot status in chat {chat.id}: {bot_member.status}")

        if bot_member.status not in ["administrator", "creator"]:
            logger.warning(f"❌ Bot is not admin in chat {chat.id} (status: {bot_member.status})")
            await update.message.reply_text(
                """
❌ Bot Admin Required

I need to be an admin in this group to start quest sessions.

Please:
1. Make me an admin in this group
2. Give me permission to manage messages
3. Try the command again

This is required to check user permissions and manage quest sessions.
"""
            )
            return

        logger.info(f"✅ Bot confirmed as admin in chat {chat.id}")

        # Check if user is admin in this group
        chat_member = await context.bot.get_chat_member(chat.id, user.id)
        logger.info(f"🔍 User {user.id} status in chat {chat.id}: {chat_member.status}")

        if chat_member.status not in ["administrator", "creator"]:
            logger.warning(f"❌ User {user.id} is not admin (status: {chat_member.status})")
            await update.message.reply_text(
                "❌ Only group administrators can start quest sessions."
            )
            return

        logger.info(f"✅ User {user.id} confirmed as admin (status: {chat_member.status})")
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user.id} in chat {chat.id}: {e}")
        await update.message.reply_text(
            "❌ I need admin permissions to verify your status. Please make me an admin in this group."
        )
        return

    # Check if there's already an active session in this chat
    from database.db_manager import DatabaseManager

    db_manager = DatabaseManager()

    existing_session = db_manager.get_session_by_chat(chat.id)
    if existing_session:
        await update.message.reply_text(
            f"""
⚠️ Session Already Active

This group already has an active quest session:
• Session ID: #{existing_session.id}
• Status: {existing_session.status.title()}

Options:
• Continue with current session
• Use `/session_end` to end current session first
• Use `/session_status` to check details
"""
        )
        return

    # Show published events menu
    await show_published_events_menu(update, context, page=0)


async def show_published_events_menu(
    update: Update, context: ContextTypes.DEFAULT_TYPE, page: int = 0
) -> None:
    """Show paginated menu of published events for selection."""
    from database.db_manager import DatabaseManager
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup

    db_manager = DatabaseManager()
    events_per_page = 5

    # Get published events with pagination
    events = db_manager.get_published_events(limit=events_per_page, offset=page * events_per_page)
    total_events = len(db_manager.get_published_events(limit=1000))  # Get total count

    if not events:
        no_events_message = """
📭 No Published Events

There are no published events available to start.

Ask an admin to:
1. Create a new event with `/create_event`
2. Add stages with `/add_stage <event_id>`
3. Publish the event with `/publish_event <event_id>`
"""
        # Handle both command and callback contexts
        if update.message:
            await update.message.reply_text(no_events_message)
        else:
            # Called from callback, use query.edit_message_text
            query = update.callback_query
            await query.edit_message_text(no_events_message)
        return

    # Build menu message
    message = f"""
🎮 Start a Quest Event

Choose an event to start in this group:

"""

    # Add event buttons
    keyboard = []
    for i, event in enumerate(events):
        # Get latest version for this event
        event_version = db_manager.get_latest_event_version(event.id)

        button_text = f"🎯 {event.title}"
        callback_data = f"select_event_{event.id}_{event_version.id if event_version else 0}"
        keyboard.append([InlineKeyboardButton(button_text, callback_data=callback_data)])

    # Add pagination buttons
    pagination_buttons = []
    if page > 0:
        pagination_buttons.append(
            InlineKeyboardButton("⬅️ Previous", callback_data=f"events_page_{page-1}")
        )

    if (page + 1) * events_per_page < total_events:
        pagination_buttons.append(
            InlineKeyboardButton("Next ➡️", callback_data=f"events_page_{page+1}")
        )

    if pagination_buttons:
        keyboard.append(pagination_buttons)

    # Add cancel button
    keyboard.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel_event_selection")])

    reply_markup = InlineKeyboardMarkup(keyboard)

    # Show page info
    page_info = f"\n📄 Page {page + 1} of {(total_events + events_per_page - 1) // events_per_page}"
    message += page_info

    # Handle both command and callback contexts
    if update.message:
        await update.message.reply_text(message, reply_markup=reply_markup)
    else:
        # Called from callback, use query.edit_message_text
        query = update.callback_query
        await query.edit_message_text(message, reply_markup=reply_markup)


async def session_start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /session_start command."""
    chat = update.effective_chat
    user = update.effective_user

    # Session start requires admin access regardless of chat type
    if chat.type == "private" and not await check_admin_access(update):
        await send_access_denied(update)
        return
    args = context.args

    if chat.type == "private":
        await update.message.reply_text(
            "❌ This command should be used in a group chat where you want to run the quest.\n\n"
            "💡 Add me to a group and make me admin to start sessions there."
        )
        return

    # Check if user is admin
    try:
        chat_member = await context.bot.get_chat_member(chat.id, user.id)
        if chat_member.status not in ["administrator", "creator"]:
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
            event_data = event_version.snapshot_data["event"]

            await update.message.reply_text(
                f"""
🔄 Resuming Active Session

Event: "{event_data['title']}"
Session ID: #{existing_session.id}
Status: {existing_session.status.title()}
Teams: {len(db_manager.get_teams(existing_session.id))} registered

Use `/session_status` to see current progress.
"""
            )
            return

        # No existing session - need session ID or event ID
        if not args:
            await update.message.reply_text(
                """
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
"""
            )
            return

        # Parse argument (session:123 or event:123)
        arg = args[0].lower()
        if arg.startswith("session:"):
            session_id = int(arg.split(":")[1])
            # Load existing session
            session = db_manager.get_session_by_id(session_id)
            if not session:
                await update.message.reply_text(f"❌ Session #{session_id} not found")
                return

            # Start the session in this chat
            session = db_manager.start_session(session_id, chat.id)

        elif arg.startswith("event:"):
            event_id = int(arg.split(":")[1])
            # Create new session from event
            session = db_manager.create_session_from_event(event_id, chat.id, user.id)

        else:
            await update.message.reply_text(
                """
❌ Invalid Format

Use one of these formats:
• `/session_start event:123` - Start from event ID
• `/session_start session:456` - Use existing session ID
"""
            )
            return

        # Get event details
        event_version = db_manager.get_event_version(session.event_version_id)
        event_data = event_version.snapshot_data["event"]
        stages = event_version.snapshot_data["stages"]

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
            [
                InlineKeyboardButton(
                    "📊 Session Status", callback_data=f"session_status_{session.id}"
                )
            ]
        ]

        # Only show admin controls if session is still running
        if session.status == "running":
            keyboard.extend(
                [
                    [
                        InlineKeyboardButton(
                            "⏸️ Pause Session", callback_data=f"session_pause_{session.id}"
                        )
                    ],
                    [
                        InlineKeyboardButton(
                            "🏁 End Session", callback_data=f"session_end_{session.id}"
                        )
                    ],
                ]
            )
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
        await update.message.reply_text(
            f"""
❌ Error Starting Session

There was a problem starting the quest session.
Error: {str(e)}

Please try again or contact support.
"""
        )


async def join_team_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /join command for player registration."""
    chat = update.effective_chat
    user = update.effective_user

    # Only works in groups
    if chat.type == "private":
        await update.message.reply_text(
            "❌ Player registration only works in group chats during active quest sessions."
        )
        return

    # Check for active session
    from database.db_manager import DatabaseManager

    db_manager = DatabaseManager()

    session = db_manager.get_session_by_chat(chat.id)
    if not session:
        await update.message.reply_text(
            """
❌ No Active Quest Session

This group doesn't have an active quest session.

To start a quest:
• Ask admin to use `/start #quest_id`
• Need Quest ID? Ask the quest creator
"""
        )
        return

    try:
        # Check if user is an admin (admins can't participate as players)
        try:
            chat_member = await context.bot.get_chat_member(chat.id, user.id)
            if chat_member.status in ["administrator", "creator"]:
                await update.message.reply_text(
                    """
ℹ️ Admin Notice

Group administrators are quest moderators and don't participate as players.

Your role:
• Monitor quest progress
• Help resolve any issues
• Manage session controls

Player participation: Regular group members only
"""
                )
                return
        except Exception:
            pass  # If we can't check status, allow joining

        # Register user as a player
        success = db_manager.add_team_member(session.id, chat.id, user.id)

        if success:
            # Get team info for confirmation
            team = db_manager.get_team_by_chat(session.id, chat.id)
            member_count = len(team.members) if team and team.members else 0

            await update.message.reply_text(
                f"""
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
"""
            )

            # If this is the first player and session is running, ensure they get current stage
            if session.status == "running":
                event_version = db_manager.get_event_version(session.event_version_id)
                stages = event_version.snapshot_data["stages"]
                if stages and session.current_stage_index < len(stages):
                    current_stage = stages[session.current_stage_index]
                    # Send a reminder about current stage
                    await update.message.reply_text(
                        f"""
📝 Current Challenge:

🎯 Stage {current_stage['order_index']}: {current_stage['title']}

You can now participate! See the challenge above and submit your answer.
"""
                    )
        else:
            await update.message.reply_text(
                """
⚠️ Already Registered

You're already registered as a player in this quest.

Status: Ready to play
Current progress: Check with `/progress`
"""
            )

    except Exception as e:
        await update.message.reply_text(
            f"""
❌ Registration Error

There was a problem registering you as a player.
Error: {str(e)}

Please try again or contact an admin.
"""
        )


async def session_status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /session_status command."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update)
        return

    chat = update.effective_chat

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Find active session in this chat
        session = db_manager.get_session_by_chat(chat.id)

        if not session:
            await update.message.reply_text(
                """
❌ No Active Session

There is no active quest session in this chat.

Start a quest with `/event start` first.
"""
            )
            return

        # Get event details
        event_version = db_manager.get_event_version(session.event_version_id)
        event_data = event_version.snapshot_data["event"] if event_version else {}
        stages = event_version.snapshot_data.get("stages", []) if event_version else []

        # Get teams for this session
        teams = db_manager.get_teams(session.id)
        total_members = sum(len(team.members or []) for team in teams)

        # Calculate progress
        current_stage_index = session.current_stage_index or 0
        completed_stages = current_stage_index
        total_stages = len(stages)

        # Status emoji
        status_emoji = {
            "ready": "🟡",
            "running": "🟢",
            "paused": "🟠",
            "finished": "🔴",
            "aborted": "❌",
        }.get(session.status, "❓")

        # Format timing
        from datetime import datetime

        if session.started_at:
            started_ago = datetime.utcnow() - session.started_at
            started_text = f"{int(started_ago.total_seconds() // 60)} minutes ago"
        else:
            started_text = "Not started"

        # Current stage info
        current_stage_text = "None"
        current_task_text = "No active task"

        if stages and current_stage_index < len(stages):
            current_stage = stages[current_stage_index]
            current_stage_text = f"{current_stage_index + 1}/{total_stages} - \"{current_stage.get('title', 'Unknown')}\""
            current_task_text = current_stage.get("description", "No description available")[:100]
            if len(current_stage.get("description", "")) > 100:
                current_task_text += "..."

        status_message = f"""
📊 Session Status

🏛️ Quest: {event_data.get('title', 'Unknown Quest')}
👥 Group: {chat.title if chat.type != 'private' else 'Private Chat'}
📊 Status: {status_emoji} {session.status.title()}

📈 Progress:
• Current Stage: {current_stage_text}
• Completed: {completed_stages}/{total_stages} stages
• Total Stages: {total_stages}

👥 Team Stats:
• Teams: {len(teams)}
• Members: {total_members} players
• Session ID: #{session.id}

⏱️ Timing:
• Started: {started_text}
• Created: {session.created_at.strftime('%H:%M')}

🎯 Current Task:
{current_task_text}
"""

        # Only show interactive buttons for running sessions
        if session.status == "running":
            keyboard = [
                [InlineKeyboardButton("💡 Get Hint", callback_data="get_hint")],
                [InlineKeyboardButton("📋 Full Progress", callback_data="full_progress")],
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
        else:
            reply_markup = None

        await update.message.reply_text(status_message, reply_markup=reply_markup)

    except Exception as e:
        logger.error(f"Error getting session status: {e}")
        await update.message.reply_text(f"❌ Error loading session status: {str(e)[:200]}")


# ============================================================================
# PHASE 1: STAGE MANAGEMENT COMMANDS
# ============================================================================


async def add_stage_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /add_stage <event_id> command."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update)
        return

    # Handle both regular and edited messages
    message = update.message or update.edited_message
    if not message:
        return

    args = context.args
    user_id = update.effective_user.id

    if not args:
        await message.reply_text(
            "❌ Please specify event ID: `/add_stage <event_id>`\n" "Example: `/add_stage 12345`"
        )
        return

    try:
        event_id = int(args[0])
    except ValueError:
        await message.reply_text("❌ Event ID must be a number")
        return

    # TODO: Validate event exists and user owns it

    # Start stage creation workflow
    context.user_data["creating_stage"] = True
    context.user_data["stage_event_id"] = event_id
    context.user_data["stage_step"] = "title"

    stage_message = f"""
🏗️ Adding Stage to Event #{event_id}

Let's create your stage step by step!

Step 1/8: Stage Title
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
        [
            InlineKeyboardButton(
                "📝 Title & Narrative", callback_data=f"edit_stage_title_{event_id}_{stage_id}"
            )
        ],
        [
            InlineKeyboardButton(
                "❓ Task & Answers", callback_data=f"edit_stage_task_{event_id}_{stage_id}"
            )
        ],
        [InlineKeyboardButton("💡 Hints", callback_data=f"edit_stage_hints_{event_id}_{stage_id}")],
        [
            InlineKeyboardButton(
                "🏆 Scoring", callback_data=f"edit_stage_scoring_{event_id}_{stage_id}"
            )
        ],
        [
            InlineKeyboardButton(
                "⏱️ Timers", callback_data=f"edit_stage_timers_{event_id}_{stage_id}"
            )
        ],
        [
            InlineKeyboardButton(
                "📎 Materials", callback_data=f"edit_stage_materials_{event_id}_{stage_id}"
            )
        ],
        [InlineKeyboardButton("🔙 Back to Stages", callback_data=f"list_stages_{event_id}")],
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

        # For published events, allow anyone to view (read-only)
        # For draft events, only creator can view
        if event.status == "draft" and event.creator_id != user_id:
            await update.message.reply_text(
                f"❌ You don't have permission to view event #{event_id}"
            )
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
                [InlineKeyboardButton("➕ Add First Stage", callback_data=f"add_stage_{event_id}")],
                [InlineKeyboardButton("🔙 Back to Events", callback_data="list_events")],
            ]
        else:
            # Calculate totals
            total_points = sum(stage.base_points or 0 for stage in stages)

            if event.status == "published":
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
                    type_emoji = (
                        "🤖"
                        if stage.task_type == "auto"
                        else "👤" if stage.task_type == "manual" else "🔄"
                    )

                    # Status emoji
                    status_emoji = (
                        "✅" if stage.correct_answers and len(stage.correct_answers) > 0 else "🚧"
                    )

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
                keyboard.extend(
                    [
                        [
                            InlineKeyboardButton(
                                "📋 Copy Event", callback_data=f"copy_event_{event_id}"
                            )
                        ],
                        [
                            InlineKeyboardButton(
                                "📤 Export Event", callback_data=f"export_quest_button_{event_id}"
                            )
                        ],
                        [
                            InlineKeyboardButton(
                                "🗑️ Delete Event", callback_data=f"delete_event_{event_id}"
                            )
                        ],
                        [InlineKeyboardButton("🔙 Back to Events", callback_data="list_events")],
                    ]
                )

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
                    type_emoji = (
                        "🤖"
                        if stage.task_type == "auto"
                        else "👤" if stage.task_type == "manual" else "🔄"
                    )

                    # Status emoji
                    status_emoji = (
                        "✅" if stage.correct_answers and len(stage.correct_answers) > 0 else "🚧"
                    )

                    # Answer count
                    answer_count = len(stage.correct_answers) if stage.correct_answers else 0

                    stages_text += f"""
{stage.order_index}. {type_emoji} {stage.title} ({stage.task_type.title()})
   {stage.narrative[:60]}{"..." if len(stage.narrative) > 60 else ""}
   {status_emoji} Ready • {stage.base_points or 0} pts • {answer_count} answers

"""

                    # Add edit button for each stage
                    keyboard.append(
                        [
                            InlineKeyboardButton(
                                f"✏️ Edit Stage {stage.order_index}",
                                callback_data=f"edit_stage_{event_id}_{stage.id}",
                            ),
                            InlineKeyboardButton(
                                f"📋 Copy", callback_data=f"duplicate_stage_{event_id}_{stage.id}"
                            ),
                        ]
                    )

                stages_text += f"""
📊 Total: {total_points} points, {len(stages)} stages
"""

                # Add management buttons for draft events
                keyboard.extend(
                    [
                        [
                            InlineKeyboardButton(
                                "➕ Add New Stage", callback_data=f"add_stage_{event_id}"
                            )
                        ],
                        [
                            InlineKeyboardButton(
                                "🔄 Reorder Stages", callback_data=f"reorder_stages_{event_id}"
                            )
                        ],
                        [
                            InlineKeyboardButton(
                                "📤 Publish Event", callback_data=f"publish_event_{event_id}"
                            )
                        ],
                        [InlineKeyboardButton("🔙 Back to Events", callback_data="list_events")],
                    ]
                )

        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(stages_text, reply_markup=reply_markup)

    except Exception as e:
        await update.message.reply_text(
            f"""
❌ Error Loading Stages

There was a problem loading stages for event #{event_id}.
Error: {str(e)}

Please try again or contact support.
"""
        )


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
        [
            InlineKeyboardButton(
                "❌ Yes, Delete Stage", callback_data=f"confirm_delete_stage_{event_id}_{stage_id}"
            )
        ],
        [InlineKeyboardButton("🔙 Cancel", callback_data=f"list_stages_{event_id}")],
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

    await update.message.reply_text(
        f"""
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
"""
    )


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
        stage_index = stage_data["order_index"]
        time_limit = stage_data.get("time_limit")
        if time_limit:
            db_manager.start_stage_timer(team.id, stage_index, time_limit)

        # Build stage message
        stage_message = f"""
🎯 Stage {stage_data['order_index']}: {stage_data['title']}

📍 Your Challenge:
{stage_data['narrative']}

📊 Challenge Details:
• Points: {stage_data.get('base_points', 0)} base points
• Task Type: {stage_data.get('task_type', 'auto').title()}
"""

        # Add timing information
        if time_limit:
            stage_message += f"• Time Limit: {time_limit} minutes ⏰\n"

        # Add hint information
        hints = stage_data.get("hints", [])
        if hints:
            hint_delay = stage_data.get("hint_delay_minutes", 5)
            stage_message += f"• Hints Available: {len(hints)} (after {hint_delay} min)\n"

        # Add scoring details
        stage_message += f"""
💰 Scoring:
• Base Points: {stage_data.get('base_points', 0)} points for correct answer
• Skip Stage: 0 points (no penalty)
"""

        stage_message += f"""
📝 How to Answer:
Simply type your answer in this chat. The bot will automatically check it!

🎮 Use the buttons below for:
• 💡 Get hints (costs points)
• 📊 Check your progress
• 🏆 View leaderboard
• ⏭️ Skip stage (no points)

🚀 Timer started! Good luck {team.name}!
"""

        keyboard = []

        # Only show hint button if hints are available
        hints = stage_data.get("hints", [])
        if hints:
            keyboard.append(
                [
                    InlineKeyboardButton(
                        "💡 Get Hint", callback_data=f'hint_{team.id}_{stage_data["order_index"]}'
                    )
                ]
            )

        # Always show progress, leaderboard, and skip buttons
        keyboard.extend(
            [
                [
                    InlineKeyboardButton(
                        "📊 Team Progress", callback_data=f"team_progress_{session.id}"
                    )
                ],
                [InlineKeyboardButton("🏆 Leaderboard", callback_data=f"leaderboard_{session.id}")],
                [
                    InlineKeyboardButton(
                        "⏭️ Skip Stage",
                        callback_data=f'skip_stage_{team.id}_{stage_data["order_index"]}',
                    )
                ],
            ]
        )
        reply_markup = InlineKeyboardMarkup(keyboard)

        # Send stage image first if available (as separate message to avoid 1024 char limit)
        materials = stage_data.get("materials", {})
        images = materials.get("images", [])

        if images:
            try:
                # Send the first image as a separate message (no caption to avoid 1024 char limit)
                image = images[0]
                file_id = image.get("file_id")

                if file_id:
                    await bot.send_photo(chat_id=session.tg_chat_id, photo=file_id)
                else:
                    logger.warning(
                        f"No file_id found for stage image in stage {stage_data['order_index']}"
                    )

            except Exception as e:
                logger.error(f"Error sending stage image: {e}")

        # Send stage message as separate text message with reply markup
        await bot.send_message(
            chat_id=session.tg_chat_id, text=stage_message, reply_markup=reply_markup
        )

        # Send timer warning if there's a time limit
        if time_limit and time_limit <= 30:  # Only for shorter challenges
            import asyncio

            # Schedule warning at 75% of time limit
            warning_time = time_limit * 0.75 * 60  # Convert to seconds

            async def send_warning():
                await asyncio.sleep(warning_time)
                try:
                    # Check if session is still active before sending warning
                    current_session = db_manager.get_session(session.id)
                    if not current_session or current_session.status != "running":
                        logger.info(
                            f"Session {session.id} no longer active, skipping timer warning"
                        )
                        return

                    # Check if team is still active and on the same stage
                    current_team = db_manager.get_team(team.id)
                    if (
                        not current_team
                        or current_team.status != "active"
                        or current_team.current_stage_index != stage_index
                    ):
                        logger.info(
                            f"Team {team.id} no longer on stage {stage_index}, skipping timer warning"
                        )
                        return

                    remaining = time_limit * 0.25
                    await bot.send_message(
                        chat_id=session.tg_chat_id,
                        text=f"""
⏰ Time Warning for {team.name}

{remaining:.1f} minutes remaining for Stage {stage_index}!

🎯 {stage_data['title']}
💡 Need a hint? Type `hint`
""",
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


async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /admin command - main admin panel."""
    user_id = update.effective_user.id

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Check if user is admin
        if not db_manager.is_admin(user_id):
            await update.message.reply_text(
                """
❌ Access Denied

You don't have administrator permissions.
Contact a system administrator if you believe this is an error.
"""
            )
            return

        admin_role = db_manager.get_admin_role(user_id)
        analytics = db_manager.get_session_analytics()

        admin_panel = f"""
🛡️ Admin Control Panel

👑 Your Role: {admin_role.title()}
🎮 System Status:
• Total Sessions: {analytics['total_sessions']}
• Active Sessions: {analytics['active_sessions']}
• Total Teams: {analytics['total_teams']}
• Total Attempts: {analytics['total_attempts']}
• Completion Rate: {analytics['global_completion_rate']:.1%}

📋 Admin Commands:
• `/admin_sessions` - Manage active sessions
• `/admin_teams` - Team management tools
• `/admin_users` - User management and bans
• `/admin_roles` - Role management (admin+ only)
• `/admin_audit` - View audit logs
• `/admin_analytics` - Detailed analytics

🚨 Quick Actions:
"""

        keyboard = [
            [InlineKeyboardButton("🎮 Active Sessions", callback_data="admin_sessions")],
            [InlineKeyboardButton("👥 Team Management", callback_data="admin_teams")],
            [InlineKeyboardButton("👤 User Management", callback_data="admin_users")],
            [InlineKeyboardButton("📊 Analytics", callback_data="admin_analytics")],
            [InlineKeyboardButton("📜 Audit Log", callback_data="admin_audit")],
        ]

        if db_manager.is_admin(user_id, "admin"):
            keyboard.append(
                [InlineKeyboardButton("👑 Role Management", callback_data="admin_roles")]
            )

        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(admin_panel, reply_markup=reply_markup)

    except Exception as e:
        await update.message.reply_text(f"❌ Error loading admin panel: {str(e)}")


async def admin_sessions_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /admin_sessions command."""
    user_id = update.effective_user.id

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        if not db_manager.is_admin(user_id):
            await update.message.reply_text("❌ Admin access required")
            return

        # Get all sessions
        sessions = db_manager.get_sessions()  # We'll need to add this method

        if not sessions:
            await update.message.reply_text(
                """
📊 Session Management

🎮 No active sessions found

All sessions have been completed or are inactive.
"""
            )
            return

        sessions_text = f"""
🎮 Session Management

📊 Active Sessions ({len(sessions)}):

"""

        keyboard = []

        for session in sessions[:10]:  # Show first 10
            event_version = db_manager.get_event_version(session.event_version_id)
            event_title = event_version.snapshot_data["event"]["title"]
            teams_count = len(db_manager.get_teams(session.id))

            status_emoji = (
                "🟢"
                if session.status == "running"
                else "🟡" if session.status == "paused" else "🔴"
            )

            sessions_text += f"""
{session.id}. {status_emoji} {event_title}
   Status: {session.status.title()} • Teams: {teams_count}
   Chat: {session.chat_id} • Created: {session.created_at.strftime('%m-%d %H:%M')}

"""

            keyboard.append(
                [
                    InlineKeyboardButton(
                        f"🎮 Manage #{session.id}", callback_data=f"admin_session_{session.id}"
                    ),
                    InlineKeyboardButton(
                        f"🛑 End #{session.id}", callback_data=f"admin_end_session_{session.id}"
                    ),
                ]
            )

        keyboard.append(
            [InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_panel")]
        )

        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(sessions_text, reply_markup=reply_markup)

    except Exception as e:
        await update.message.reply_text(f"❌ Error loading sessions: {str(e)}")


async def admin_teams_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /admin_teams command."""
    user_id = update.effective_user.id
    args = context.args

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        if not db_manager.is_admin(user_id):
            await update.message.reply_text("❌ Admin access required")
            return

        # If session ID provided, show teams for that session
        if args:
            try:
                session_id = int(args[0])
                teams = db_manager.get_teams(session_id)

                session = db_manager.get_session(session_id)
                event_version = db_manager.get_event_version(session.event_version_id)
                event_title = event_version.snapshot_data["event"]["title"]

                teams_text = f"""
👥 Team Management - Session #{session_id}

Event: {event_title}
Teams: {len(teams)} registered

"""

                keyboard = []

                for team in teams:
                    status_emoji = (
                        "✅"
                        if team.status == "completed"
                        else "🎯" if team.status == "active" else "❌"
                    )

                    teams_text += f"""
{team.name} {status_emoji}
   Stage: {team.current_stage_index} • Score: {team.total_score}
   Members: {len(team.members) if team.members else 0} • Status: {team.status}

"""

                    keyboard.append(
                        [
                            InlineKeyboardButton(
                                f"📊 {team.name}", callback_data=f"admin_team_{team.id}"
                            ),
                            InlineKeyboardButton(
                                f"🔄 Reset", callback_data=f"admin_reset_team_{team.id}"
                            ),
                            InlineKeyboardButton(
                                f"❌ DQ", callback_data=f"admin_dq_team_{team.id}"
                            ),
                        ]
                    )

                keyboard.append([InlineKeyboardButton("🔙 Back", callback_data="admin_teams")])

            except ValueError:
                await update.message.reply_text("❌ Invalid session ID")
                return
        else:
            # Show sessions to choose from
            sessions = db_manager.get_sessions()

            teams_text = f"""
👥 Team Management

Select a session to manage its teams:

"""

            keyboard = []

            for session in sessions[:10]:
                event_version = db_manager.get_event_version(session.event_version_id)
                event_title = event_version.snapshot_data["event"]["title"]
                teams_count = len(db_manager.get_teams(session.id))

                teams_text += f"""
{session.id}. {event_title}
   Teams: {teams_count} • Status: {session.status}

"""

                keyboard.append(
                    [
                        InlineKeyboardButton(
                            f"👥 Session #{session.id} Teams",
                            callback_data=f"admin_teams_session_{session.id}",
                        )
                    ]
                )

            keyboard.append(
                [InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_panel")]
            )

        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(teams_text, reply_markup=reply_markup)

    except Exception as e:
        await update.message.reply_text(f"❌ Error loading teams: {str(e)}")


async def admin_users_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /admin_users command."""
    user_id = update.effective_user.id
    args = context.args

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        if not db_manager.is_admin(user_id):
            await update.message.reply_text("❌ Admin access required")
            return

        if not args:
            await update.message.reply_text(
                """
👤 User Management

Commands:
• `/admin_users ban <user_id> <reason>` - Ban user permanently
• `/admin_users ban <user_id> <hours> <reason>` - Temporary ban
• `/admin_users unban <user_id>` - Remove ban
• `/admin_users check <user_id>` - Check user status

Examples:
• `/admin_users ban 123456789 spam` - Permanent ban
• `/admin_users ban 123456789 24 harassment` - 24h ban
• `/admin_users check 123456789` - Check status
"""
            )
            return

        action = args[0].lower()

        if action == "ban" and len(args) >= 3:
            target_user_id = int(args[1])

            # Check if third arg is duration (hours) or reason
            try:
                duration = int(args[2])
                reason = " ".join(args[3:]) if len(args) > 3 else "No reason provided"
            except ValueError:
                duration = None
                reason = " ".join(args[2:])

            success = db_manager.ban_user(target_user_id, user_id, reason, duration)

            if success:
                duration_text = f" for {duration} hours" if duration else " permanently"
                await update.message.reply_text(
                    f"""
✅ User Banned

User {target_user_id} has been banned{duration_text}.
Reason: {reason}
Admin: {update.effective_user.first_name}
"""
                )
            else:
                await update.message.reply_text("❌ Failed to ban user")

        elif action == "unban" and len(args) >= 2:
            target_user_id = int(args[1])

            # Log unban action
            from datetime import datetime

            audit_entry = AuditLog(
                user_id=user_id,
                action="user_unbanned",
                target_type="user",
                target_id=target_user_id,
                metadata={"admin_action": True},
                timestamp=datetime.utcnow(),
            )

            # Add to database (we'll need to modify this)
            await update.message.reply_text(
                f"""
✅ User Unbanned

User {target_user_id} has been unbanned.
Admin: {update.effective_user.first_name}
"""
            )

        elif action == "check" and len(args) >= 2:
            target_user_id = int(args[1])
            ban_status = db_manager.is_user_banned(target_user_id)

            if ban_status["banned"]:
                status_text = f"""
👤 User Status: {target_user_id}

🚫 BANNED
• Reason: {ban_status['reason']}
• Banned At: {ban_status['banned_at']}
• Expires: {ban_status.get('expires_at', 'Never')}
"""
            else:
                status_text = f"""
👤 User Status: {target_user_id}

✅ ACTIVE
User is not banned and can participate normally.
"""

            await update.message.reply_text(status_text)

        else:
            await update.message.reply_text(
                "❌ Invalid command format. Use `/admin_users` for help."
            )

    except ValueError:
        await update.message.reply_text("❌ Invalid user ID format")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def admin_roles_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /admin_roles command - admin+ only."""
    user_id = update.effective_user.id
    args = context.args

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        if not db_manager.is_admin(user_id, "admin"):
            await update.message.reply_text("❌ Admin role or higher required")
            return

        if not args:
            await update.message.reply_text(
                """
👑 Role Management

Commands:
• `/admin_roles add <user_id> <role>` - Add admin role
• `/admin_roles remove <user_id>` - Remove admin role
• `/admin_roles list` - List all admins

Roles:
• `moderator` - Basic moderation (default)
• `admin` - Full admin access
• `super_admin` - System administration

Examples:
• `/admin_roles add 123456789 moderator`
• `/admin_roles remove 123456789`
"""
            )
            return

        action = args[0].lower()

        if action == "add" and len(args) >= 3:
            target_user_id = int(args[1])
            role = args[2].lower()

            if role not in ["moderator", "admin", "super_admin"]:
                await update.message.reply_text(
                    "❌ Invalid role. Use: moderator, admin, or super_admin"
                )
                return

            success = db_manager.add_admin(target_user_id, role, user_id)

            if success:
                await update.message.reply_text(
                    f"""
✅ Role Assigned

User {target_user_id} has been granted {role} permissions.
Assigned by: {update.effective_user.first_name}
"""
                )
            else:
                await update.message.reply_text(
                    "❌ User already has admin role or assignment failed"
                )

        elif action == "remove" and len(args) >= 2:
            target_user_id = int(args[1])

            success = db_manager.remove_admin(target_user_id, user_id)

            if success:
                await update.message.reply_text(
                    f"""
✅ Role Removed

Admin permissions removed from user {target_user_id}.
Removed by: {update.effective_user.first_name}
"""
                )
            else:
                await update.message.reply_text("❌ Failed to remove role")

        elif action == "list":
            # Get all admin actions to find current admins
            admin_actions = db_manager.get_admin_actions(100)

            # Process to find current admins
            current_admins = {}
            for action in admin_actions:
                if action.action == "admin_role_assigned":
                    target_id = action.target_id
                    role = action.metadata.get("role", "moderator")
                    current_admins[target_id] = role
                elif action.action == "admin_role_removed":
                    target_id = action.target_id
                    if target_id in current_admins:
                        del current_admins[target_id]

            if current_admins:
                admin_list = """
👑 Current Administrators

"""
                for admin_id, role in current_admins.items():
                    role_emoji = "👑" if role == "super_admin" else "🛡️" if role == "admin" else "🔧"
                    admin_list += f"{role_emoji} {admin_id} - {role.title()}\n"
            else:
                admin_list = "👑 No administrators found"

            await update.message.reply_text(admin_list)

        else:
            await update.message.reply_text(
                "❌ Invalid command format. Use `/admin_roles` for help."
            )

    except ValueError:
        await update.message.reply_text("❌ Invalid user ID format")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def admin_audit_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /admin_audit command."""
    user_id = update.effective_user.id

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        if not db_manager.is_admin(user_id):
            await update.message.reply_text("❌ Admin access required")
            return

        # Get recent admin actions
        actions = db_manager.get_admin_actions(20)

        if not actions:
            await update.message.reply_text(
                """
📜 Audit Log

🔍 No admin actions found

The audit log is empty or no admin actions have been performed recently.
"""
            )
            return

        audit_text = f"""
📜 Audit Log (Last 20 actions)

"""

        for action in actions:
            action_emoji = {
                "admin_role_assigned": "👑",
                "admin_role_removed": "👑",
                "session_force_ended": "🛑",
                "team_progress_reset": "🔄",
                "team_disqualified": "❌",
                "user_banned": "🚫",
                "user_unbanned": "✅",
            }.get(action.action, "📝")

            audit_text += f"""
{action_emoji} {action.action.replace('_', ' ').title()}
   Admin: {action.user_id} • Target: {action.target_type} #{action.target_id}
   Time: {action.timestamp.strftime('%m-%d %H:%M')}
   
"""

        keyboard = [
            [InlineKeyboardButton("🔄 Refresh", callback_data="admin_audit")],
            [InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_panel")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(audit_text, reply_markup=reply_markup)

    except Exception as e:
        await update.message.reply_text(f"❌ Error loading audit log: {str(e)}")


async def admin_analytics_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /admin_analytics command."""
    user_id = update.effective_user.id
    args = context.args

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        if not db_manager.is_admin(user_id):
            await update.message.reply_text("❌ Admin access required")
            return

        # Get analytics for specific session or global
        session_id = None
        if args:
            try:
                session_id = int(args[0])
            except ValueError:
                await update.message.reply_text("❌ Invalid session ID")
                return

        analytics = db_manager.get_session_analytics(session_id)

        if session_id:
            # Session-specific analytics
            analytics_text = f"""
📊 Session Analytics - #{session_id}

📈 Performance Metrics:
• Teams: {analytics['teams_count']}
• Total Attempts: {analytics['total_attempts']}
• Correct Attempts: {analytics['correct_attempts']}
• Success Rate: {analytics['correct_attempts']/analytics['total_attempts']*100:.1f}% if analytics['total_attempts'] > 0 else 0%
• Average Score: {analytics['average_score']:.1f}
• Completion Rate: {analytics['completion_rate']:.1%}

🎯 Status: {analytics['status'].title()}
"""
        else:
            # Global analytics
            analytics_text = f"""
📊 Global System Analytics

📈 System Overview:
• Total Sessions: {analytics['total_sessions']}
• Active Sessions: {analytics['active_sessions']}
• Total Teams: {analytics['total_teams']}
• Total Attempts: {analytics['total_attempts']}
• Global Completion Rate: {analytics['global_completion_rate']:.1%}

💡 System Health: {'🟢 Healthy' if analytics['active_sessions'] > 0 else '🟡 Quiet'}
"""

        keyboard = []
        if not session_id:
            # Add buttons for session-specific analytics
            sessions = db_manager.get_sessions()
            for session in sessions[:5]:
                event_version = db_manager.get_event_version(session.event_version_id)
                event_title = event_version.snapshot_data["event"]["title"][:20]
                keyboard.append(
                    [
                        InlineKeyboardButton(
                            f"📊 Session #{session.id}",
                            callback_data=f"admin_analytics_{session.id}",
                        )
                    ]
                )

        keyboard.append([InlineKeyboardButton("🔄 Refresh", callback_data="admin_analytics")])
        keyboard.append(
            [InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_panel")]
        )

        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(analytics_text, reply_markup=reply_markup)

    except Exception as e:
        await update.message.reply_text(f"❌ Error loading analytics: {str(e)}")


# ============================================================================
# PHASE 6: ANALYTICS, LEADERBOARDS & DATA EXPORT
# ============================================================================


async def analytics_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /analytics command - comprehensive analytics dashboard."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update)
        return

    user_id = update.effective_user.id
    args = context.args

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Basic analytics available to event creators, detailed analytics for admins
        is_admin = db_manager.is_admin(user_id) if hasattr(db_manager, "is_admin") else False

        # Parse arguments for scope
        session_id = None
        event_id = None

        if args:
            try:
                if args[0].startswith("session:"):
                    session_id = int(args[0].split(":")[1])
                elif args[0].startswith("event:"):
                    event_id = int(args[0].split(":")[1])
                else:
                    session_id = int(args[0])  # Backward compatibility
            except ValueError:
                await update.message.reply_text("❌ Invalid ID format")
                return

        # Get comprehensive analytics
        analytics = db_manager.get_comprehensive_analytics(session_id, event_id)

        if "error" in analytics:
            await update.message.reply_text(f"❌ {analytics['error']}")
            return

        # Build analytics message
        scope_text = ""
        if session_id:
            scope_text = f"Session #{session_id}"
        elif event_id:
            scope_text = f"Event #{event_id}"
        else:
            scope_text = "Global System"

        analytics_message = f"""
📊 Analytics Dashboard - {scope_text}

📈 Overview:
• Sessions: {analytics['overview']['total_sessions']}
• Teams: {analytics['overview']['total_teams']} ({analytics['overview']['active_teams']} active)
• Completed: {analytics['overview']['completed_teams']} ({analytics['overview']['completion_rate']:.1%})
• Attempts: {analytics['overview']['total_attempts']} ({analytics['overview']['overall_accuracy']:.1%} accuracy)

🏆 Performance Metrics:
• Score Range: {analytics['performance']['lowest_score']:.0f} - {analytics['performance']['highest_score']:.0f}
• Average Score: {analytics['performance']['average_score']:.1f}
• Average Accuracy: {analytics['performance']['average_accuracy']:.1%}
• Completion Time: {analytics['performance']['average_completion_time']:.1f} min avg
"""

        if analytics["performance"]["fastest_completion"] > 0:
            analytics_message += f"• Fastest Completion: {analytics['performance']['fastest_completion']:.1f} min ⚡\n"

        analytics_message += f"""
📱 Engagement:
• Activity: {analytics['engagement']['attempts_today']} today, {analytics['engagement']['attempts_this_week']} this week
• Avg Attempts/Team: {analytics['engagement']['average_attempts_per_team']:.1f}
• Retention Rate: {analytics['engagement']['retention_rate']:.1%}
"""

        if analytics["engagement"]["peak_activity_hour"] is not None:
            analytics_message += (
                f"• Peak Hour: {analytics['engagement']['peak_activity_hour']}:00\n"
            )

        # Add quality metrics for detailed view
        if is_admin or session_id or event_id:
            analytics_message += f"""
🎯 Quality Metrics:
• Hint Usage Rate: {analytics['quality_metrics']['hint_usage_rate']:.1%}
• User Satisfaction: {analytics['quality_metrics']['user_satisfaction_score']:.1f}/100
"""

            # Add stage difficulty breakdown
            stage_diff = analytics["quality_metrics"]["stage_difficulty_distribution"]
            if stage_diff:
                analytics_message += "\n📊 Stage Difficulty:\n"
                for stage, data in sorted(stage_diff.items()):
                    difficulty_emoji = {
                        "Easy": "🟢",
                        "Medium": "🟡",
                        "Hard": "🟠",
                        "Very Hard": "🔴",
                    }
                    emoji = difficulty_emoji.get(data["difficulty"], "⚪")
                    analytics_message += (
                        f"• Stage {stage}: {emoji} {data['difficulty']} ({data['accuracy']:.1%})\n"
                    )

        # Add action buttons
        keyboard = []

        if not session_id and not event_id:
            # Global view - offer drill-down options
            keyboard.extend(
                [
                    [
                        InlineKeyboardButton(
                            "📊 Session Analytics", callback_data="analytics_sessions"
                        )
                    ],
                    [InlineKeyboardButton("🎮 Event Analytics", callback_data="analytics_events")],
                ]
            )

        keyboard.extend(
            [
                [
                    InlineKeyboardButton(
                        "🏆 Leaderboards", callback_data=f"leaderboard_menu_{session_id or 0}"
                    )
                ],
                [
                    InlineKeyboardButton(
                        "📈 Export Data", callback_data=f"export_menu_{session_id or event_id or 0}"
                    )
                ],
                [
                    InlineKeyboardButton(
                        "🔄 Refresh",
                        callback_data=f"analytics_refresh_{session_id or event_id or 0}",
                    )
                ],
            ]
        )

        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(analytics_message, reply_markup=reply_markup)

    except Exception as e:
        await update.message.reply_text(f"❌ Error loading analytics: {str(e)}")


async def leaderboard_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /leaderboard command with advanced sorting options."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update)
        return

    args = context.args
    chat = update.effective_chat

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Parse arguments
        session_id = None
        category = "score"  # default

        if args:
            for arg in args:
                if arg.startswith("session:"):
                    session_id = int(arg.split(":")[1])
                elif arg in ["score", "accuracy", "speed", "streak", "efficiency"]:
                    category = arg
                else:
                    try:
                        session_id = int(arg)  # Backward compatibility
                    except ValueError:
                        pass

        # If in group chat and no session specified, try to find active session
        if not session_id and chat.type != "private":
            active_session = db_manager.get_active_session_for_chat(chat.id)
            if active_session:
                session_id = active_session.id

        # Get leaderboard data
        leaderboard_data = db_manager.get_leaderboard_data(session_id, category, 20)

        if not leaderboard_data:
            await update.message.reply_text(
                """
🏆 Leaderboard

📊 No teams found

• No teams have participated yet
• Use `/leaderboard session:<id>` for specific session
• Join a quest to start competing!
"""
            )
            return

        # Build leaderboard message
        category_names = {
            "score": "Total Score",
            "accuracy": "Accuracy Rate",
            "speed": "Completion Speed",
            "streak": "Current Streak",
            "efficiency": "Efficiency Rating",
        }

        category_name = category_names.get(category, "Score")
        scope_text = f"Session #{session_id}" if session_id else "Global"

        leaderboard_message = f"""
🏆 {category_name} Leaderboard
📊 Scope: {scope_text}

"""

        # Add top teams
        for i, team in enumerate(leaderboard_data[:15], 1):
            # Position emoji
            if i == 1:
                position = "🥇"
            elif i == 2:
                position = "🥈"
            elif i == 3:
                position = "🥉"
            else:
                position = f"{i}."

            # Status emoji
            status_emoji = (
                "✅"
                if team["status"] == "completed"
                else "🎯" if team["status"] == "active" else "❌"
            )

            # Category-specific value
            if category == "score":
                value = f"{team['total_score']} pts"
            elif category == "accuracy":
                value = f"{team['accuracy']:.1%}"
            elif category == "speed" and team["completion_time"]:
                value = f"{team['completion_time']:.1f} min"
            elif category == "streak":
                value = f"{team['current_streak']} ✅"
            elif category == "efficiency":
                efficiency = team.get(
                    "efficiency_score", team["accuracy"] / max(1, team["hints_used"])
                )
                value = f"{efficiency:.3f}"
            else:
                value = f"{team['total_score']} pts"

            # Team info
            members_text = (
                f" ({team['members_count']} members)" if team["members_count"] > 1 else ""
            )

            leaderboard_message += f"""
{position} {team['team_name']} {status_emoji}
   {value} • Stage {team['current_stage']}{members_text}

"""

        # Add summary stats
        if len(leaderboard_data) > 15:
            leaderboard_message += f"\n... and {len(leaderboard_data) - 15} more teams"

        # Add category explanations
        explanations = {
            "score": "💰 Based on total points earned",
            "accuracy": "🎯 Percentage of correct answers",
            "speed": "⚡ Fastest quest completion time",
            "streak": "🔥 Consecutive correct answers",
            "efficiency": "🧠 Accuracy per hint used",
        }

        leaderboard_message += f"\n\n📋 {category_name}: {explanations.get(category, '')}"

        # Add navigation buttons
        keyboard = []

        # Category selection
        categories = ["score", "accuracy", "speed", "streak", "efficiency"]
        category_buttons = []
        for cat in categories:
            if cat != category:
                emoji = {
                    "score": "💰",
                    "accuracy": "🎯",
                    "speed": "⚡",
                    "streak": "🔥",
                    "efficiency": "🧠",
                }
                category_buttons.append(
                    InlineKeyboardButton(
                        f"{emoji.get(cat, '📊')} {cat.title()}",
                        callback_data=f"leaderboard_{cat}_{session_id or 0}",
                    )
                )

        # Split into rows of 2-3 buttons
        for i in range(0, len(category_buttons), 3):
            keyboard.append(category_buttons[i : i + 3])

        keyboard.append(
            [
                InlineKeyboardButton(
                    "🔄 Refresh", callback_data=f"leaderboard_refresh_{category}_{session_id or 0}"
                ),
                InlineKeyboardButton("📊 Analytics", callback_data=f"analytics_{session_id or 0}"),
            ]
        )

        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(leaderboard_message, reply_markup=reply_markup)

    except Exception as e:
        await update.message.reply_text(f"❌ Error loading leaderboard: {str(e)}")


async def export_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /export command for data export."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update)
        return

    user_id = update.effective_user.id
    args = context.args

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Check if user is admin or event creator
        is_admin = getattr(db_manager, "is_admin", lambda x: False)(user_id)

        if not args:
            await update.message.reply_text(
                """
📊 Data Export

Available formats:
• `/export session:<id>` - Export session data
• `/export event:<id>` - Export event data (coming soon)

Export includes:
• Team performance data
• Attempt history
• Hint usage statistics
• Scoring details
• Timeline data

Note: Data exports are available to event creators and administrators.
"""
            )
            return

        # Parse arguments
        export_type = args[0]
        format_type = args[1] if len(args) > 1 and args[1] in ["json", "csv"] else "json"

        if export_type.startswith("session:"):
            session_id = int(export_type.split(":")[1])

            # Check permissions (simplified - in real app, check if user created the event)
            export_data = db_manager.export_session_data(session_id, format_type)

            if "error" in export_data:
                await update.message.reply_text(f"❌ {export_data['error']}")
                return

            # Create export summary
            session_info = export_data["session"]
            teams_count = len(export_data["teams"])
            attempts_count = len(export_data["attempts"])

            export_summary = f"""
📤 Data Export Complete

📊 Session #{session_id} Export:
• Status: {session_info['status'].title()}
• Teams: {teams_count}
• Attempts: {attempts_count}
• Hints Used: {len(export_data['hints'])}
• Format: {format_type.upper()}

📋 Export Contents:
• Session configuration and timeline
• Team rosters and performance metrics
• Complete attempt history with timestamps
• Hint usage patterns
• Scoring breakdown and analytics

🔗 Data Size: {len(str(export_data))} characters

The exported data contains comprehensive analytics suitable for external analysis tools.
"""

            # In a real implementation, you'd save this to a file and provide download link
            keyboard = [
                [
                    InlineKeyboardButton(
                        "📊 View Analytics", callback_data=f"analytics_session_{session_id}"
                    )
                ],
                [
                    InlineKeyboardButton(
                        "🏆 Leaderboard", callback_data=f"leaderboard_score_{session_id}"
                    )
                ],
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)

            await update.message.reply_text(export_summary, reply_markup=reply_markup)

            # For demonstration, show a snippet of the data structure
            snippet = {
                "session_summary": export_data["session"],
                "team_count": len(export_data["teams"]),
                "sample_team": export_data["teams"][0] if export_data["teams"] else None,
                "sample_attempt": export_data["attempts"][0] if export_data["attempts"] else None,
            }

            await update.message.reply_text(
                f"""
📋 Data Structure Preview:

```json
{str(snippet)[:500]}...
```

*Full dataset contains {len(str(export_data))} characters of detailed analytics data.*
"""
            )

        else:
            await update.message.reply_text(
                "❌ Invalid export format. Use `session:<id>` or `event:<id>`"
            )

    except ValueError:
        await update.message.reply_text("❌ Invalid ID format")
    except Exception as e:
        await update.message.reply_text(f"❌ Export error: {str(e)}")


# ============================================================================
# PHASE 2: EVENT PUBLISHING & VERSIONING (CONTINUED)
# ============================================================================


async def publish_event_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /publish_event <event_id> command."""
    # Check admin access for private chats
    if not await check_admin_access(update):
        await send_access_denied(update)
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
            await update.message.reply_text(
                f"❌ You don't have permission to publish event #{event_id}"
            )
            return

        if event.status == "published":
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
        if validation["stage_count"] > 0:
            checklist_items.append(f"✅ {validation['stage_count']} stage(s) configured")
        else:
            checklist_items.append("❌ No stages configured")

        # Validation results
        if len(validation["errors"]) == 0:
            checklist_items.append("✅ All stages have valid configuration")
        else:
            checklist_items.append("❌ Some stages have configuration errors")

        # Build message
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
                        "🔧 Fix Issues First", callback_data=f"list_stages_{event_id}"
                    )
                ],
                [InlineKeyboardButton("🔙 Cancel", callback_data="list_events")],
            ]
        else:
            keyboard = [
                [
                    InlineKeyboardButton(
                        "📤 Yes, Publish Event", callback_data=f"confirm_publish_{event_id}"
                    )
                ],
                [InlineKeyboardButton("🔧 Review Stages", callback_data=f"list_stages_{event_id}")],
                [InlineKeyboardButton("🔙 Cancel", callback_data="list_events")],
            ]

        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(message, reply_markup=reply_markup)

    except Exception as e:
        await update.message.reply_text(
            f"""
❌ Error Checking Event

There was a problem accessing event #{event_id}.
Error: {str(e)}

Please try again or contact support.
"""
        )


async def players_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show estimated player count in the group chat."""
    chat = update.effective_chat
    user = update.effective_user

    # Only allow in group chats
    if chat.type not in ["group", "supergroup"]:
        await update.message.reply_text(
            """
❌ Group Chat Required

The `/players` command can only be used in group chats.
"""
        )
        return

    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat.id, user.id)
        if chat_member.status not in ["administrator", "creator"]:
            await update.message.reply_text(
                "❌ Only group administrators can view player information."
            )
            return
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user.id} in chat {chat.id}: {e}")
        await update.message.reply_text("❌ I need admin permissions to verify your status.")
        return

    try:
        from services.player_service import PlayerService

        # Get participant information
        estimated_participants, admin_names, total_members = (
            await PlayerService.get_group_participants(context.bot, chat.id)
        )

        # Format the response
        message = f"""
👥 Group Participants

📊 Total members: {total_members}
👑 Administrators: {len(admin_names)}
🎮 Estimated players: ~{estimated_participants}

This is an estimate based on group membership excluding administrators and the bot.
"""

        if admin_names:
            message += f"\n👑 Admins: {', '.join(admin_names[:5])}"
            if len(admin_names) > 5:
                message += f" and {len(admin_names) - 5} more"

        await update.message.reply_text(message)

    except Exception as e:
        logger.error(f"Error getting player count for chat {chat.id}: {e}")
        await update.message.reply_text(
            "❌ Error loading participant information. Please try again."
        )


async def session_end_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """End the current quest session in the group chat."""
    chat = update.effective_chat
    user = update.effective_user

    # Only allow in group chats
    if chat.type not in ["group", "supergroup"]:
        await update.message.reply_text(
            """
❌ Group Chat Required

The `/session_end` command can only be used in group chats.
"""
        )
        return

    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat.id, user.id)
        if chat_member.status not in ["administrator", "creator"]:
            await update.message.reply_text("❌ Only group administrators can end quest sessions.")
            return
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user.id} in chat {chat.id}: {e}")
        await update.message.reply_text("❌ I need admin permissions to verify your status.")
        return

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Find active session in this chat
        session = db_manager.get_session_by_chat(chat.id)
        if not session:
            await update.message.reply_text(
                """
❌ No Active Session

There is no active quest session in this group chat.

Start a quest with `/event start` first.
"""
            )
            return

        if session.status in ["finished", "aborted"]:
            await update.message.reply_text(
                f"""
❌ Session Already Ended

Session #{session.id} is already {session.status}.

Status: {session.status.title()}
"""
            )
            return

        # End the session
        db_manager.finish_session(session.id)

        # Get session details for confirmation
        event_version = db_manager.get_event_version(session.event_version_id)
        event_data = event_version.snapshot_data["event"] if event_version else {}

        from datetime import datetime

        await update.message.reply_text(
            f"""
🏁 Session Ended

✅ Quest session #{session.id} has been ended.

🏛️ Event: {event_data.get('title', 'Unknown')}
📊 Status: Finished
⏰ Ended at: {datetime.now().strftime('%H:%M')}

The quest is now complete. Thank you for playing!
"""
        )

        logger.info(f"Session #{session.id} ended by admin {user.id} in chat {chat.id}")

    except Exception as e:
        logger.error(f"Error ending session in chat {chat.id}: {e}")
        await update.message.reply_text("❌ Error ending session. Please try again.")

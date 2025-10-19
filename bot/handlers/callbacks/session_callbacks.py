"""Session lifecycle callback handlers.

This module handles session creation, management, and control callbacks including
quick start, custom settings, status monitoring, pause/resume, and session ending.
Also handles in-game actions like hints and stage skipping.
"""

import logging
from datetime import datetime

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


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
        [
            InlineKeyboardButton(
                "🏃 Quick Start (Default)", callback_data=f"session_quick_{event_id}"
            )
        ],
        [InlineKeyboardButton("⚙️ Custom Settings", callback_data=f"session_custom_{event_id}")],
        [InlineKeyboardButton("📅 Schedule Later", callback_data=f"session_schedule_{event_id}")],
        [InlineKeyboardButton("🔙 Back to Events", callback_data="list_events")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(session_message, reply_markup=reply_markup)


async def handle_create_session_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle create session button callback."""
    query = update.callback_query

    # Extract event_id from callback data
    event_id = data.split("_")[-1]

    # Redirect to the session creator
    await show_session_creator(query, event_id)


async def handle_session_creation_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle session creation confirmation callback."""
    query = update.callback_query
    user_id = update.effective_user.id

    # Extract event_id from callback data
    event_id = int(data.split("_")[-1])

    try:
        # Create session from event
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Verify event exists and is published
        event = db_manager.get_event(event_id)
        if not event or event.status != "published":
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
            [
                InlineKeyboardButton(
                    "📋 Copy Session Command", callback_data=f"copy_session_cmd_{session.id}"
                )
            ],
            [
                InlineKeyboardButton(
                    "⚙️ Session Settings", callback_data=f"session_settings_{session.id}"
                )
            ],
            [InlineKeyboardButton("📊 My Events", callback_data="list_events")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(success_message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(
            f"""
❌ Session Creation Failed

There was an error creating the session.
Error: {str(e)}

Please try again or contact support.
"""
        )


async def handle_session_quick_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle session quick start callback."""
    query = update.callback_query
    user_id = update.effective_user.id

    # Extract event_id from callback data
    event_id = int(data.split("_")[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Verify event exists and is published
        event = db_manager.get_event(event_id)
        if not event:
            await query.edit_message_text("❌ Event not found.")
            return

        if event.status != "published":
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
            [
                InlineKeyboardButton(
                    "📋 Copy Session Command", callback_data=f"copy_session_cmd_{session.id}"
                )
            ],
            [
                InlineKeyboardButton(
                    "⚙️ Session Settings", callback_data=f"session_settings_{session.id}"
                )
            ],
            [
                InlineKeyboardButton(
                    "📊 Session Status", callback_data=f"session_status_{session.id}"
                )
            ],
            [InlineKeyboardButton("📋 My Events", callback_data="list_events")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(success_message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(
            f"""
❌ Session Creation Failed

There was an error creating the session.
Error: {str(e)}

Please try again or contact support.
"""
        )


async def handle_session_custom_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle session custom settings callback."""
    query = update.callback_query

    # Extract event_id from callback data
    event_id = data.split("_")[-1]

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
        [
            InlineKeyboardButton(
                "🏃 Use Quick Start Instead", callback_data=f"session_quick_{event_id}"
            )
        ],
        [
            InlineKeyboardButton(
                "🔙 Back to Session Options", callback_data=f"create_session_{event_id}"
            )
        ],
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(custom_message, reply_markup=reply_markup)


async def handle_session_schedule_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle session schedule later callback."""
    query = update.callback_query

    # Extract event_id from callback data
    event_id = data.split("_")[-1]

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
        [InlineKeyboardButton("🏃 Create Session Now", callback_data=f"session_quick_{event_id}")],
        [
            InlineKeyboardButton(
                "🔙 Back to Session Options", callback_data=f"create_session_{event_id}"
            )
        ],
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(schedule_message, reply_markup=reply_markup)


async def handle_confirm_start_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle confirmation to start the selected event."""
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    logger.info(f"🎯 Confirm start callback: {data} from user {user_id} in chat {chat_id}")

    # First check if bot is admin in this group (required to check user status)
    try:
        bot_member = await context.bot.get_chat_member(chat_id, context.bot.id)
        logger.info(f"🤖 Bot status in chat {chat_id}: {bot_member.status}")

        if bot_member.status not in ["administrator", "creator"]:
            logger.warning(f"❌ Bot is not admin in chat {chat_id} (status: {bot_member.status})")
            await query.answer(
                "❌ I need to be an admin in this group to start games. Please make me an admin first.",
                show_alert=True,
            )
            return
    except Exception as e:
        logger.error(f"Bot admin check failed in chat {chat_id}: {e}")
        await query.answer(
            "❌ I need admin permissions to start games. Please make me an admin in this group.",
            show_alert=True,
        )
        return

    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        logger.info(f"🔍 User {user_id} status in chat {chat_id}: {chat_member.status}")

        if chat_member.status not in ["administrator", "creator"]:
            logger.warning(f"❌ User {user_id} is not admin (status: {chat_member.status})")
            await query.answer("❌ Only group administrators can start games", show_alert=True)
            return

        logger.info(f"✅ User {user_id} confirmed as admin (status: {chat_member.status})")
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user_id} in chat {chat_id}: {e}")
        await query.answer(
            "❌ I need admin permissions to verify your status. Please make me an admin in this group.",
            show_alert=True,
        )
        return

    # Extract event and version IDs
    try:
        parts = data.split("_")
        event_id = int(parts[2])
        event_version_id = int(parts[3])
        logger.info(f"🎯 Parsed IDs: event_id={event_id}, event_version_id={event_version_id}")
    except (ValueError, IndexError) as e:
        logger.error(f"Error parsing callback data: {data}, error: {e}")
        await query.answer("❌ Invalid event data", show_alert=True)
        return

    try:
        from database.db_manager import DatabaseManager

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
        db_manager.update_session_status(session.id, "voting")

        # Get event details
        event_data = event_version.snapshot_data["event"]
        stages = event_version.snapshot_data["stages"]

        # Get group participants using PlayerService
        try:
            from services.player_service import PlayerService

            estimated_participants, admin_names, total_members = (
                await PlayerService.get_group_participants(context.bot, chat_id)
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
            [
                InlineKeyboardButton(
                    "🎮 I want to play!", callback_data=f"vote_participate_{session.id}"
                )
            ],
            [InlineKeyboardButton("📊 See votes", callback_data=f"show_votes_{session.id}")],
            [InlineKeyboardButton("🚀 Start quest now", callback_data=f"force_start_{session.id}")],
            [InlineKeyboardButton("🛑 Cancel quest", callback_data=f"cancel_quest_{session.id}")],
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

⏰ Voting is open! Admin can start the quest anytime.""",
        )

        # Log the voting session creation
        logger.info(
            f"Started voting for session #{session.id} for event #{event_id} in group {chat_id} by user {user_id}"
        )

    except Exception as e:
        logger.error(f"Error starting voting session: {e}")
        await query.answer(f"❌ Error: {str(e)}", show_alert=True)


async def handle_session_status_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle session status callback."""
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ["administrator", "creator"]:
            await query.answer(
                "❌ Only group administrators can view session status.", show_alert=True
            )
            return
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user_id} in chat {chat_id}: {e}")
        await query.answer("❌ I need admin permissions to verify your status.", show_alert=True)
        return

    # Extract session_id from callback data
    session_id = int(data.split("_")[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        session = db_manager.get_session_by_id(session_id)
        if not session:
            await query.edit_message_text("❌ Session not found")
            return

        # Get session details
        event_version = db_manager.get_event_version(session.event_version_id)
        event_data = event_version.snapshot_data["event"]
        teams = db_manager.get_teams(session.id)

        # Calculate stats
        active_teams = [t for t in teams if t.status == "active"]
        completed_teams = [t for t in teams if t.status == "completed"]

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
            status_emoji = "✅" if team.status == "completed" else "🎯"
            status_message += f"\n{emoji} {team.name} {status_emoji} - {team.total_score} pts"

        if not teams:
            status_message += "\nNo teams have joined yet."

        # Build keyboard based on user permissions
        keyboard = [
            [InlineKeyboardButton("🔄 Refresh", callback_data=f"session_status_{session_id}")],
            [
                InlineKeyboardButton(
                    "🏆 Leaderboard", callback_data=f"leaderboard_score_{session_id}"
                ),
                InlineKeyboardButton(
                    "📊 Team Progress", callback_data=f"team_progress_{session_id}"
                ),
            ],
        ]

        # Add admin-only buttons for session creator or super admin
        user_id = update.effective_user.id
        session_creator_id = session.settings.get("creator_id") if session.settings else None
        # Check if user is super admin (Heorhi) or session creator
        heorhi_user_id = 1956170809
        is_admin = user_id == heorhi_user_id or user_id == session_creator_id

        # Only show admin controls if session is still running
        if is_admin and session.status == "running":
            keyboard.extend(
                [
                    [
                        InlineKeyboardButton(
                            "⏸️ Pause Session", callback_data=f"session_pause_{session_id}"
                        )
                    ],
                    [
                        InlineKeyboardButton(
                            "🏁 End Session", callback_data=f"session_end_{session_id}"
                        )
                    ],
                ]
            )
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(status_message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error loading session status: {str(e)}")


async def handle_session_pause_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle session pause callback."""
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ["administrator", "creator"]:
            await query.answer("❌ Only group administrators can pause sessions.", show_alert=True)
            return
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user_id} in chat {chat_id}: {e}")
        await query.answer("❌ I need admin permissions to verify your status.", show_alert=True)
        return

    # Extract session_id from callback data
    session_id = int(data.split("_")[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        success = db_manager.pause_session(session_id)

        if success:
            await query.edit_message_text(
                f"""
⏸️ Session Paused

Session #{session_id} has been paused successfully.

• Teams can no longer submit answers
• Progress is saved
• You can resume anytime

Resume with: `/session_start session:{session_id}`
"""
            )
        else:
            await query.edit_message_text("❌ Could not pause session")

    except Exception as e:
        await query.edit_message_text(f"❌ Error pausing session: {str(e)}")


async def handle_session_end_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle session end callback."""
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ["administrator", "creator"]:
            await query.answer("❌ Only group administrators can manage sessions.", show_alert=True)
            return
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user_id} in chat {chat_id}: {e}")
        await query.answer("❌ I need admin permissions to verify your status.", show_alert=True)
        return

    # Extract session_id from callback data
    session_id = int(data.split("_")[-1])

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
        [InlineKeyboardButton("🏁 Yes, End Session", callback_data=f"confirm_end_{session_id}")],
        [InlineKeyboardButton("🔙 Cancel", callback_data=f"session_status_{session_id}")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(confirm_message, reply_markup=reply_markup)


async def handle_confirm_end_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle confirm end session callback."""
    query = update.callback_query
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    # Check if user is admin in this group
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ["administrator", "creator"]:
            await query.answer("❌ Only group administrators can manage sessions.", show_alert=True)
            return
    except Exception as e:
        logger.error(f"Admin permission check failed for user {user_id} in chat {chat_id}: {e}")
        await query.answer("❌ I need admin permissions to verify your status.", show_alert=True)
        return

    # Extract session_id from callback data
    session_id = int(data.split("_")[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Get session details
        session = db_manager.get_session_by_id(session_id)
        if not session:
            await query.answer("❌ Session not found.", show_alert=True)
            return

        if session.status in ["finished", "aborted"]:
            await query.answer("❌ Session is already ended.", show_alert=True)
            return

        # End the session
        success = db_manager.finish_session(session_id)

        if success:
            # Get event details for confirmation
            event_version = db_manager.get_event_version(session.event_version_id)
            event_data = event_version.snapshot_data["event"] if event_version else {}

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


async def handle_skip_stage_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle skip stage callback queries."""
    query = update.callback_query
    await query.answer()

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Extract team_id and stage_index from callback data: skip_stage_<team_id>_<stage_index>
        parts = data.split("_")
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
            await query.message.reply_text(
                f"❌ This stage is no longer active (current: {current_stage_order_index}, requested: {stage_index})"
            )
            return

        # Get event version and stages
        event_version = db_manager.get_event_version(session.event_version_id)
        stages = event_version.snapshot_data["stages"]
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
            0,  # 0 points for skipped stage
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
            await query.message.reply_text(
                f"""
🎉 Quest Complete!

Congratulations {team.name}! You've completed all stages.

📊 Final Score: {team.total_score} points
🏆 Check the leaderboard to see your final ranking!
"""
            )

            # Mark team as completed
            from database.models import Team

            with db_manager.get_session() as db_session:
                team_obj = db_session.query(Team).filter(Team.id == team.id).first()
                if team_obj:
                    team_obj.status = "completed"
                    db_session.commit()

            # Check if all teams completed
            all_teams = db_manager.get_teams(session.id)
            all_completed = all(t.status == "completed" for t in all_teams)

            if all_completed:
                db_manager.update_session_status(session.id, "completed")

    except Exception as e:
        logger.error(f"Error in skip stage callback: {e}")
        await query.message.reply_text(f"❌ Error skipping stage: {str(e)}")


async def handle_hint_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle hint button callback queries."""
    query = update.callback_query
    await query.answer()

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Extract team_id and stage_index from callback data: hint_<team_id>_<stage_index>
        parts = data.split("_")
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
            await query.message.reply_text(
                f"❌ This stage is no longer active (current: {current_stage_order_index}, requested: {stage_index})"
            )
            return

        # Get event version and current stage
        event_version = db_manager.get_event_version(session.event_version_id)
        stages = event_version.snapshot_data["stages"]
        # Convert order_index (1-based) to array index (0-based)
        stage_array_index = stage_index - 1
        current_stage = stages[stage_array_index] if 0 <= stage_array_index < len(stages) else None

        if not current_stage:
            await query.message.reply_text("❌ Stage not found")
            return

        # Get stage hints
        stage_hints = current_stage.get("hints", [])
        if not stage_hints:
            await query.message.reply_text(
                f"""
💡 No Hints Available

{team.name}, there are no hints configured for this stage.

🎯 Current Challenge: {current_stage['title']}
💪 Keep trying! You can solve this without hints.
"""
            )
            return

        # Check hint delay (first hint is always available)
        hint_delay = current_stage.get("hint_delay_minutes", 5)
        timer_status = db_manager.get_stage_timer_status(team.id, stage_index)
        hints_used = db_manager.get_hints_used(team.id, stage_index)

        # First hint is always available, subsequent hints require delay
        if hints_used > 0 and timer_status.get("active"):
            elapsed = timer_status.get("elapsed_minutes", 0)
            if elapsed < hint_delay:
                remaining = hint_delay - elapsed
                await query.message.reply_text(
                    f"""
💡 Next Hint Not Yet Available

{team.name}, additional hints will be available after {hint_delay} minutes.

⏰ Time Elapsed: {elapsed:.1f} minutes
⏰ Next Hint Available: {hint_delay} minutes
💡 Hints Used: {hints_used}/{len(stage_hints)}

🎯 Keep working on the challenge! Next hint coming soon.
"""
                )
                return

        # Check if all hints have been used
        if hints_used >= len(stage_hints):
            await query.message.reply_text(
                f"""
💡 All Hints Used

{team.name}, you've used all {len(stage_hints)} available hints for this stage.

🎯 Current Challenge: {current_stage['title']}
💪 Keep trying! The answer is within reach.
"""
            )
            return

        # Provide next hint
        hint_text = stage_hints[hints_used]
        base_points = current_stage.get("base_points", 0)
        hint_penalty = int(base_points * 0.1)  # 10% penalty per hint

        # Record hint usage
        hint_result = db_manager.use_hint(team.id, stage_index, hints_used)

        if hint_result["success"]:
            # Get the updated count from database after recording the hint
            total_hints_used = db_manager.get_hints_used(team.id, stage_index)

            await query.message.reply_text(
                f"""
💡 Hint #{total_hints_used} for {team.name}

🔍 Stage {stage_index}: {current_stage['title']}

💭 Hint: {hint_text}

📊 Hint Impact:
• Cost: -{hint_penalty} points when you answer correctly
• Hints Used: {total_hints_used}/{len(stage_hints)}
• Remaining: {len(stage_hints) - total_hints_used} hints

💪 You're getting closer! Use this clue wisely.
"""
            )
        else:
            await query.message.reply_text(
                f"""
💡 Hint Error

{team.name}, there was a problem providing the hint. Please try again.
"""
            )

    except Exception as e:
        logger.error(f"Error in hint callback: {e}")
        await query.message.reply_text(f"❌ Error getting hint: {str(e)}")


# Export all functions
__all__ = [
    "show_session_creator",
    "handle_create_session_callback",
    "handle_session_creation_callback",
    "handle_session_quick_callback",
    "handle_session_custom_callback",
    "handle_session_schedule_callback",
    "handle_confirm_start_callback",
    "handle_session_status_callback",
    "handle_session_pause_callback",
    "handle_session_end_callback",
    "handle_confirm_end_callback",
    "handle_skip_stage_callback",
    "handle_hint_callback",
]

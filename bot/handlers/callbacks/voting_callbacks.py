"""Voting callback handlers for quest participation.

This module handles voting-related callbacks for group quest sessions,
including participation votes, vote display, force start, and quest cancellation.
"""

import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def handle_vote_participate_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle participation vote."""
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    # Extract session ID
    session_id = int(data.split("_")[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Check if session exists and is in voting status
        session = db_manager.get_session_by_id(session_id)
        if not session or session.status != "voting":
            await query.answer("❌ Voting is no longer active", show_alert=True)
            return

        # Check if user is admin (admins can't vote)
        try:
            chat_member = await context.bot.get_chat_member(chat_id, user_id)
            if chat_member.status in ["administrator", "creator"]:
                await query.answer(
                    "ℹ️ Admins moderate quests and don't participate as players", show_alert=True
                )
                return
        except Exception:
            pass  # If we can't check status, allow voting

        # Add vote
        db_manager.add_vote(session_id, user_id, "participate", "button")

        # Get vote stats
        stats = db_manager.get_vote_stats(session_id)

        # Get event details to update the voting message
        event_version = db_manager.get_event_version(session.event_version_id)
        event_data = event_version.snapshot_data["event"]
        stages = event_version.snapshot_data["stages"]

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
            [
                InlineKeyboardButton(
                    "🎮 I want to play!", callback_data=f"vote_participate_{session_id}"
                )
            ],
            [InlineKeyboardButton("📊 See votes", callback_data=f"show_votes_{session_id}")],
            [InlineKeyboardButton("🚀 Start quest now", callback_data=f"force_start_{session_id}")],
            [InlineKeyboardButton("🛑 Cancel quest", callback_data=f"cancel_quest_{session_id}")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        # Update the voting message
        await query.edit_message_text(message, reply_markup=reply_markup)

        await query.answer("✅ Your vote to participate has been recorded!", show_alert=False)

        logger.info(f"User {user_id} voted to participate in session {session_id}")

    except Exception as e:
        logger.error(f"Error handling participate vote: {e}")
        await query.answer("❌ Error recording vote", show_alert=True)


async def handle_vote_skip_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle skip vote."""
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id

    # Extract session ID
    session_id = int(data.split("_")[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Check if session exists and is in voting status
        session = db_manager.get_session_by_id(session_id)
        if not session or session.status != "voting":
            await query.answer("❌ Voting is no longer active", show_alert=True)
            return

        # Add vote
        db_manager.add_vote(session_id, user_id, "skip", "button")

        # Get vote stats
        stats = db_manager.get_vote_stats(session_id)

        await query.answer(
            f"✅ Your vote to skip has been recorded! ({stats['skip']} skip votes)",
            show_alert=False,
        )

        logger.info(f"User {user_id} voted to skip session {session_id}")

    except Exception as e:
        logger.error(f"Error handling skip vote: {e}")
        await query.answer("❌ Error recording vote", show_alert=True)


async def handle_show_votes_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Show current voting statistics."""
    query = update.callback_query
    await query.answer()

    chat_id = update.effective_chat.id

    # Extract session ID
    session_id = int(data.split("_")[-1])

    try:
        from database.db_manager import DatabaseManager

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
        event_data = event_version.snapshot_data["event"]

        # Format participant names (get first names from Telegram if possible)
        participant_names = []
        for vote in participate_votes:
            try:
                chat_member = await context.bot.get_chat_member(chat_id, vote.user_id)
                name = chat_member.user.first_name
                if len(name) > 15:
                    name = name[:12] + "..."
                participant_names.append(name)
            except Exception:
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
            [
                InlineKeyboardButton(
                    "🎮 I want to play!", callback_data=f"vote_participate_{session_id}"
                )
            ],
            [InlineKeyboardButton("🔄 Refresh", callback_data=f"show_votes_{session_id}")],
            [InlineKeyboardButton("🚀 Start quest now", callback_data=f"force_start_{session_id}")],
            [InlineKeyboardButton("🛑 Cancel quest", callback_data=f"cancel_quest_{session_id}")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(message, reply_markup=reply_markup)

    except Exception as e:
        logger.error(f"Error showing votes: {e}")
        await query.answer("❌ Error loading vote data", show_alert=True)


async def handle_force_start_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle admin force start of quest."""
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    # Extract session ID
    session_id = int(data.split("_")[-1])

    try:
        # Check if user is admin
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ["administrator", "creator"]:
            await query.answer("❌ Only admins can force start the quest", show_alert=True)
            return
    except Exception:
        await query.answer("❌ Admin permission check failed", show_alert=True)
        return

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Check if session exists and is in voting status
        session = db_manager.get_session_by_id(session_id)
        if not session or session.status != "voting":
            await query.answer("❌ Session is not in voting mode", show_alert=True)
            return

        # Get participants (only those who voted to participate)
        participate_votes = db_manager.get_participate_votes(session_id)
        participant_count = len(participate_votes)

        if participant_count == 0:
            # Allow starting with 0 participants but warn admin
            await query.answer(
                "⚠️ Starting quest with 0 participants (empty session)", show_alert=True
            )

        # Create a single team with all participants
        team = db_manager.create_team(session_id, chat_id, "Quest Team")

        # Add all participants to the team
        for vote in participate_votes:
            db_manager.join_team(team.id, vote.user_id)

        # Start the session
        db_manager.update_session_status(session_id, "running")

        # Get event details
        event_version = db_manager.get_event_version(session.event_version_id)
        event_data = event_version.snapshot_data["event"]
        stages = event_version.snapshot_data["stages"]

        # Update message
        message = f"""🎉 Quest Started!

🏛️ {event_data['title']} v{event_version.version}
📊 Session #{session_id}
🎯 {len(stages)} challenges
👥 {participant_count} players ready

🚀 Quest is running!"""

        keyboard = [
            [
                InlineKeyboardButton(
                    "📊 Session Status", callback_data=f"session_status_{session_id}"
                )
            ]
        ]

        # Only show admin controls if session is still running
        if session.status == "running":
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

        await query.edit_message_text(message, reply_markup=reply_markup)

        # Send first stage to the team
        if stages:
            from handlers.command_handlers import send_stage_to_team

            await send_stage_to_team(context.bot, session, team, stages[0])

        logger.info(
            f"Admin {user_id} force started session #{session_id} with {participant_count} participants"
        )

    except Exception as e:
        logger.error(f"Error force starting session: {e}")
        await query.answer(f"❌ Error: {str(e)}", show_alert=True)


async def handle_cancel_quest_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle admin quest cancellation."""
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    # Extract session ID
    session_id = int(data.split("_")[-1])

    try:
        # Check if user is admin
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        if chat_member.status not in ["administrator", "creator"]:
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
        db_manager.update_session_status(session_id, "aborted")

        # Update message
        message = """🛑 Quest Cancelled

The quest voting has been cancelled by an admin.
Session #{session_id} has been aborted.

You can start a new quest anytime with /event start"""

        await query.edit_message_text(message)

        logger.info(f"Admin {user_id} cancelled quest session #{session_id}")

    except Exception as e:
        logger.error(f"Error cancelling quest: {e}")
        await query.answer(f"❌ Error: {str(e)}", show_alert=True)


# Export all functions
__all__ = [
    "handle_vote_participate_callback",
    "handle_vote_skip_callback",
    "handle_show_votes_callback",
    "handle_force_start_callback",
    "handle_cancel_quest_callback",
]

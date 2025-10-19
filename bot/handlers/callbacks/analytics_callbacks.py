"""Analytics and leaderboard callback handlers.

This module handles analytics dashboards, leaderboards, and team progress tracking,
including various ranking categories and real-time statistics.
"""

import logging
from datetime import datetime

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def handle_analytics_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle analytics-related callback queries."""
    query = update.callback_query

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Parse callback data
        parts = data.split("_")
        action = parts[1] if len(parts) > 1 else "main"

        if action == "refresh":
            # Refresh analytics for specific scope
            scope_id = int(parts[2]) if len(parts) > 2 and parts[2] != "0" else None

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

🔄 Updated: {datetime.now().strftime('%H:%M:%S')}
"""

            # Add action buttons
            keyboard = [
                [
                    InlineKeyboardButton(
                        "🏆 Leaderboards", callback_data=f"leaderboard_menu_{scope_id or 0}"
                    )
                ],
                [
                    InlineKeyboardButton(
                        "📈 Export Data", callback_data=f"export_menu_{scope_id or 0}"
                    )
                ],
                [
                    InlineKeyboardButton(
                        "🔄 Refresh", callback_data=f"analytics_refresh_{scope_id or 0}"
                    )
                ],
            ]

            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(analytics_message, reply_markup=reply_markup)

        elif action == "sessions":
            # Show session selection for analytics
            sessions = db_manager.get_sessions(10)

            if not sessions:
                await query.edit_message_text("📊 No sessions found")
                return

            session_message = "📊 Select Session for Analytics:\n\n"
            keyboard = []

            for session in sessions:
                session_message += f"• Session #{session.id} - {session.status.title()}\n"
                keyboard.append(
                    [
                        InlineKeyboardButton(
                            f"📊 Session #{session.id} ({session.status})",
                            callback_data=f"analytics_refresh_{session.id}",
                        )
                    ]
                )

            keyboard.append(
                [InlineKeyboardButton("🔙 Back to Global", callback_data="analytics_refresh_0")]
            )

            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(session_message, reply_markup=reply_markup)

        else:
            await query.edit_message_text("❌ Unknown analytics action")

    except Exception as e:
        logger.error(f"Error in analytics callback: {e}")
        await query.edit_message_text("❌ Error loading analytics")


async def handle_leaderboard_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle leaderboard-related callback queries."""
    query = update.callback_query

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Parse callback data: leaderboard_<category>_<session_id> or leaderboard_<session_id>
        parts = data.split("_")
        try:
            if len(parts) == 2:
                # Simple format: leaderboard_<session_id>
                category = "score"
                session_id = int(parts[1]) if parts[1] != "0" else None
            else:
                # Full format: leaderboard_<category>_<session_id>
                category = parts[1] if len(parts) > 1 else "score"
                session_id = int(parts[2]) if len(parts) > 2 and parts[2] != "0" else None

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
        if category == "menu":
            # Show leaderboard category menu
            keyboard = [
                [
                    InlineKeyboardButton(
                        "💰 Score", callback_data=f"leaderboard_score_{session_id or 0}"
                    ),
                    InlineKeyboardButton(
                        "🎯 Accuracy", callback_data=f"leaderboard_accuracy_{session_id or 0}"
                    ),
                ],
                [
                    InlineKeyboardButton(
                        "⚡ Speed", callback_data=f"leaderboard_speed_{session_id or 0}"
                    ),
                    InlineKeyboardButton(
                        "🔥 Streak", callback_data=f"leaderboard_streak_{session_id or 0}"
                    ),
                ],
                [
                    InlineKeyboardButton(
                        "🧠 Efficiency", callback_data=f"leaderboard_efficiency_{session_id or 0}"
                    )
                ],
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

        elif category == "refresh":
            # Refresh current leaderboard
            category = parts[2] if len(parts) > 2 else "score"
            session_id = int(parts[3]) if len(parts) > 3 and parts[3] != "0" else None

        # Get leaderboard data
        leaderboard_data = db_manager.get_leaderboard_data(session_id, category, 10)

        if not leaderboard_data:
            if query.message.photo:
                await query.message.reply_text("🏆 No teams found for leaderboard")
            else:
                await query.edit_message_text("🏆 No teams found for leaderboard")
            return

        # Build simple leaderboard message with timestamp to ensure it's always different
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
            [InlineKeyboardButton("🔄 Refresh", callback_data=f"leaderboard_{session_id or 0}")]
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


async def handle_analytics_general_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle general analytics button."""
    query = update.callback_query
    await query.answer()

    # Redirect to analytics command
    from handlers.command_handlers import analytics_command

    await analytics_command(update, context)


async def handle_leaderboard_menu_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle leaderboard menu button."""
    query = update.callback_query
    await query.answer()

    # Redirect to leaderboard command
    from handlers.command_handlers import leaderboard_command

    await leaderboard_command(update, context)


async def handle_team_progress_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle team progress callback queries."""
    query = update.callback_query
    await query.answer()

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Extract session_id from callback data: team_progress_<session_id>
        try:
            session_id = int(data.split("_")[-1])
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
        stages = event_version.snapshot_data["stages"]
        total_stages = len(stages)

        # Build progress message with timestamp to ensure it's always different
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
            if team.status == "completed":
                status_emoji = "🏆"
                progress_text = f"COMPLETED ({total_stages}/{total_stages})"
            elif team.status == "active":
                status_emoji = "🎯"
                progress_text = f"Stage {team.current_stage_index}/{total_stages}"
            else:
                status_emoji = "⏸️"
                progress_text = f"PAUSED ({team.current_stage_index}/{total_stages})"

            # Get timer info if available
            timer_status = db_manager.get_stage_timer_status(team.id, team.current_stage_index)
            timer_text = ""
            if timer_status.get("active") and timer_status.get("remaining_minutes", 0) > 0:
                remaining = timer_status["remaining_minutes"]
                timer_text = f" • ⏰ {remaining:.1f}min left"

            progress_message += f"""
{i}. {status_emoji} {team.name}
   📊 {progress_text} • {team.total_score} pts{timer_text}
"""

        # Add navigation buttons
        keyboard = [
            [InlineKeyboardButton("🔄 Refresh", callback_data=f"team_progress_{session_id}")],
            [
                InlineKeyboardButton(
                    "🏆 Leaderboard", callback_data=f"leaderboard_score_{session_id}"
                ),
                InlineKeyboardButton(
                    "📊 Session Status", callback_data=f"session_status_{session_id}"
                ),
            ],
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


# Export all functions
__all__ = [
    "handle_analytics_callback",
    "handle_leaderboard_callback",
    "handle_analytics_general_callback",
    "handle_leaderboard_menu_callback",
    "handle_team_progress_callback",
]

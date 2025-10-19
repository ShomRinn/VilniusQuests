"""
Player service for estimating group participants
"""

import logging
from typing import List, Tuple

from telegram import Bot

logger = logging.getLogger(__name__)


class PlayerService:
    """Service for managing player participation in group chats."""

    @staticmethod
    async def get_group_participants(bot: Bot, chat_id: int) -> Tuple[int, List[str], int]:
        """
        Get estimated participant count and admin names for a group chat.

        Returns:
            Tuple of (estimated_participants, admin_names, total_members)
        """
        try:
            # Get administrators
            administrators = await bot.get_chat_administrators(chat_id)
            admin_count = len([admin for admin in administrators if admin.user.id != bot.id])

            # Get admin names for display
            admin_names = []
            for admin in administrators:
                if admin.user.id != bot.id:
                    name = admin.user.first_name
                    if admin.user.last_name:
                        name += f" {admin.user.last_name}"
                    admin_names.append(name)

            # Get total member count
            chat_info = await bot.get_chat(chat_id)
            total_members = chat_info.member_count if hasattr(chat_info, "member_count") else None

            # Estimate participants (total - admins - bot)
            if total_members and admin_count > 0:
                estimated_participants = max(0, total_members - admin_count - 1)  # -1 for bot
            elif total_members:
                estimated_participants = max(0, total_members - 1)  # -1 for bot
            else:
                estimated_participants = 0

            logger.info(
                f"Group {chat_id}: {total_members} total, {admin_count} admins, ~{estimated_participants} participants"
            )

            return estimated_participants, admin_names, total_members or 0

        except Exception as e:
            logger.error(f"Error getting group participants for chat {chat_id}: {e}")
            return 0, [], 0

    @staticmethod
    def format_participants_display(
        estimated_participants: int, admin_names: List[str], total_members: int
    ) -> str:
        """
        Format participant information for display.

        Returns:
            Formatted string with participant information
        """
        if estimated_participants > 0:
            participants_text = (
                f"\n👥 Participants: ~{estimated_participants} group members (excluding admins)\n"
            )
            if admin_names:
                participants_text += f"   Admins: {', '.join(admin_names[:3])}"
                if len(admin_names) > 3:
                    participants_text += f" and {len(admin_names) - 3} more"
                participants_text += "\n"
        elif total_members > 0:
            participants_text = (
                f"\n👥 Participants: ~{total_members} group members (excluding admins)\n"
            )
        else:
            participants_text = "\n👥 Participants: Group members (excluding admins)\n"

        return participants_text

"""Callback handlers package for VilniusQuests bot.

This package contains all Telegram bot callback query handlers organized by functionality.
The main dispatcher routes callback queries to appropriate handler functions.
"""

import logging

from telegram import Update
from telegram.ext import ContextTypes

# Import all handlers from submodules
from .analytics_callbacks import (
    handle_analytics_callback,
    handle_analytics_general_callback,
    handle_leaderboard_callback,
    handle_leaderboard_menu_callback,
    handle_team_progress_callback,
)
from .event_callbacks import (
    handle_confirm_delete_callback,
    handle_confirm_event_create_callback,
    handle_copy_event_callback,
    handle_create_event_callback,
    handle_delete_event_callback,
    handle_edit_event_draft_callback,
    handle_edit_event_info_callback,
    handle_event_action_callback,
    handle_event_stages_callback,
    handle_events_page_callback,
    handle_list_events_callback,
    handle_mode_selection_callback,
    handle_publish_confirmation_callback,
    handle_publish_event_callback,
    handle_select_event_callback,
)
from .import_export_callbacks import (
    handle_cancel_import_callback,
    handle_confirm_import_callback,
    handle_export_callback,
    handle_export_quest_button_callback,
    handle_export_quest_menu_callback,
    handle_import_quest_start_callback,
    handle_view_import_details_callback,
)
from .navigation_callbacks import (
    handle_back_to_start_callback,
    handle_help_callback,
    handle_report_bug_callback,
)
from .session_callbacks import (
    handle_confirm_end_callback,
    handle_confirm_start_callback,
    handle_create_session_callback,
    handle_hint_callback,
    handle_session_creation_callback,
    handle_session_custom_callback,
    handle_session_end_callback,
    handle_session_pause_callback,
    handle_session_quick_callback,
    handle_session_schedule_callback,
    handle_session_status_callback,
    handle_skip_stage_callback,
)
from .stage_callbacks import *
from .voting_callbacks import (
    handle_cancel_quest_callback,
    handle_force_start_callback,
    handle_show_votes_callback,
    handle_vote_participate_callback,
    handle_vote_skip_callback,
)

logger = logging.getLogger(__name__)


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle callback queries from inline keyboards."""
    query = update.callback_query
    await query.answer()

    data = query.data
    logger.info(f"🔘 Button callback received: '{data}' from user {update.effective_user.id}")

    # Debug logging for group chat callbacks
    if update.effective_chat.type in ["group", "supergroup"]:
        logger.info(f"🔘 Group chat callback: {data} in chat {update.effective_chat.id}")

    if data == "create_event":
        await handle_create_event_callback(update, context)
    elif data == "list_events":
        await handle_list_events_callback(update, context)
    elif data == "help":
        await handle_help_callback(update, context)
    elif data == "report_bug":
        await handle_report_bug_callback(update, context)
    elif data.startswith("event_"):
        await handle_event_action_callback(update, context, data)
    elif data.startswith("confirm_publish_"):
        await handle_publish_confirmation_callback(update, context, data)
    elif data.startswith("add_stage_"):
        await handle_add_stage_callback(update, context, data)
    elif data.startswith("publish_event_"):
        await handle_publish_event_callback(update, context, data)
    elif data.startswith("create_session_"):
        await handle_create_session_callback(update, context, data)
    elif data.startswith("confirm_session_"):
        await handle_session_creation_callback(update, context, data)
    elif data.startswith("session_status_"):
        await handle_session_status_callback(update, context, data)
    elif data.startswith("session_pause_"):
        await handle_session_pause_callback(update, context, data)
    elif data.startswith("session_end_"):
        await handle_session_end_callback(update, context, data)
    elif data.startswith("confirm_end_"):
        await handle_confirm_end_callback(update, context, data)
    elif data.startswith("analytics_"):
        await handle_analytics_callback(update, context, data)
    elif data.startswith("leaderboard_"):
        await handle_leaderboard_callback(update, context, data)
    elif data.startswith("team_progress_"):
        await handle_team_progress_callback(update, context, data)
    elif data.startswith("skip_stage_"):
        await handle_skip_stage_callback(update, context, data)
    elif data.startswith("hint_"):
        await handle_hint_callback(update, context, data)
    elif data == "export_quest_menu":
        await handle_export_quest_menu_callback(update, context)
    elif data.startswith("export_quest_button_"):
        await handle_export_quest_button_callback(update, context, data)
    elif data.startswith("export_"):
        await handle_export_callback(update, context, data)
    elif data.startswith("delete_event_"):
        await handle_delete_event_callback(update, context, data)
    elif data.startswith("confirm_delete_"):
        await handle_confirm_delete_callback(update, context, data)
    elif data.startswith("event_edit_info_"):
        await handle_edit_event_info_callback(update, context, data)
    elif data.startswith("event_stages_"):
        await handle_event_stages_callback(update, context, data)
    elif data.startswith("reorder_stages_"):
        await handle_reorder_stages_callback(update, context, data)
    elif data.startswith("edit_stages_"):
        await handle_edit_stages_callback(update, context, data)
    elif data.startswith("edit_stage_"):
        # Handle specific stage editing actions
        if "edit_stage_title_" in data:
            await handle_edit_stage_title_callback(update, context, data)
        elif "edit_stage_task_" in data:
            await handle_edit_stage_task_callback(update, context, data)
        elif "edit_stage_scoring_" in data:
            await handle_edit_stage_scoring_callback(update, context, data)
        elif "edit_stage_hints_" in data:
            await handle_edit_stage_hints_callback(update, context, data)
        elif "edit_stage_timers_" in data:
            await handle_edit_stage_timers_callback(update, context, data)
        elif "edit_stage_materials_" in data:
            await handle_edit_stage_materials_callback(update, context, data)
        else:
            await handle_edit_single_stage_callback(update, context, data)
    elif data.startswith("edit_step_"):
        # Handle individual step editing
        if "edit_step_title_" in data:
            await handle_edit_step_title_callback(update, context, data)
        elif "edit_step_narrative_" in data:
            await handle_edit_step_narrative_callback(update, context, data)
        elif "edit_step_task_type_" in data:
            await handle_edit_step_task_type_callback(update, context, data)
        elif "edit_step_answers_" in data:
            await handle_edit_step_answers_callback(update, context, data)
        elif "edit_step_points_" in data:
            await handle_edit_step_points_callback(update, context, data)
        elif "edit_step_hints_" in data:
            await handle_edit_step_hints_callback(update, context, data)
        elif "edit_step_timer_" in data:
            await handle_edit_step_timer_callback(update, context, data)
        elif "edit_step_image_" in data:
            await handle_edit_step_image_callback(update, context, data)
    elif data.startswith("move_stage_up_"):
        await handle_move_stage_up_callback(update, context, data)
    elif data.startswith("move_stage_down_"):
        await handle_move_stage_down_callback(update, context, data)
    elif data.startswith("events_page_"):
        await handle_events_page_callback(update, context, data)
    elif data.startswith("select_event_"):
        await handle_select_event_callback(update, context, data)
    elif data.startswith("confirm_start_"):
        await handle_confirm_start_callback(update, context, data)
    elif data.startswith("vote_participate_"):
        await handle_vote_participate_callback(update, context, data)
    elif data.startswith("vote_skip_"):
        await handle_vote_skip_callback(update, context, data)
    elif data.startswith("show_votes_"):
        await handle_show_votes_callback(update, context, data)
    elif data.startswith("force_start_"):
        await handle_force_start_callback(update, context, data)
    elif data.startswith("cancel_quest_"):
        await handle_cancel_quest_callback(update, context, data)
    elif data.startswith("copy_event_"):
        await handle_copy_event_callback(update, context, data)
    elif data.startswith("delete_event_"):
        await handle_delete_event_callback(update, context, data)
    elif data.startswith("list_stages_"):
        await handle_list_stages_callback(update, context, data)
    elif data.startswith("session_quick_"):
        await handle_session_quick_callback(update, context, data)
    elif data.startswith("session_custom_"):
        await handle_session_custom_callback(update, context, data)
    elif data.startswith("session_schedule_"):
        await handle_session_schedule_callback(update, context, data)
    elif data in ["separator", "stage_info", "disabled"]:
        # Ignore informational button clicks
        await query.answer()
    elif data == "confirm_event_create":
        await handle_confirm_event_create_callback(update, context)
    elif data == "edit_event_draft":
        await handle_edit_event_draft_callback(update, context)
    elif data.startswith("confirm_stage_create_"):
        await handle_confirm_stage_create_callback(update, context, data)
    elif data.startswith("cancel_stage_create_"):
        await handle_cancel_stage_create_callback(update, context, data)
    elif data.startswith("edit_stage_draft_"):
        await handle_edit_stage_draft_callback(update, context, data)
    elif data.startswith("mode_"):
        await handle_mode_selection_callback(update, context, data)
    elif data.startswith("delete_stage_"):
        await handle_delete_stage_callback(update, context, data)
    elif data.startswith("confirm_delete_stage_"):
        await handle_confirm_delete_stage_callback(update, context, data)
    elif data.startswith("view_stage_images_"):
        await handle_view_stage_images_callback(update, context, data)
    elif data.startswith("remove_stage_images_"):
        await handle_remove_stage_images_callback(update, context, data)
    elif data.startswith("upload_stage_image_"):
        await handle_upload_stage_image_callback(update, context, data)
    elif data.startswith("confirm_remove_images_"):
        await handle_confirm_remove_images_callback(update, context, data)
    elif data.startswith("set_task_type_"):
        await handle_set_task_type_callback(update, context, data)
    elif data.startswith("set_points_"):
        await handle_set_points_callback(update, context, data)
    elif data.startswith("set_timer_"):
        await handle_set_timer_callback(update, context, data)
    elif data.startswith("clear_hints_"):
        await handle_clear_hints_callback(update, context, data)
    elif data == "cancel_import":
        await handle_cancel_import_callback(update, context)
    elif data == "confirm_import_new":
        await handle_confirm_import_callback(update, context, data)
    elif data == "view_import_details":
        await handle_view_import_details_callback(update, context)
    elif data == "analytics_general":
        await handle_analytics_general_callback(update, context)
    elif data.startswith("leaderboard_menu_"):
        await handle_leaderboard_menu_callback(update, context, data)
    elif data == "back_to_start":
        await handle_back_to_start_callback(update, context)
    elif data == "import_quest_start":
        await handle_import_quest_start_callback(update, context)
    elif data == "export_quest_menu":
        await handle_export_quest_menu_callback(update, context)
    elif data.startswith("export_quest_button_"):
        await handle_export_quest_button_callback(update, context, data)
    else:
        await query.edit_message_text("❌ Unknown action. Please try again.")


__all__ = [
    "button_callback",
    # Analytics
    "handle_analytics_callback",
    "handle_analytics_general_callback",
    "handle_leaderboard_callback",
    "handle_leaderboard_menu_callback",
    "handle_team_progress_callback",
    # Events
    "handle_confirm_event_create_callback",
    "handle_copy_event_callback",
    "handle_create_event_callback",
    "handle_delete_event_callback",
    "handle_edit_event_draft_callback",
    "handle_edit_event_info_callback",
    "handle_event_action_callback",
    "handle_events_page_callback",
    "handle_list_events_callback",
    "handle_mode_selection_callback",
    "handle_publish_confirmation_callback",
    "handle_publish_event_callback",
    "handle_select_event_callback",
    # Import/Export
    "handle_cancel_import_callback",
    "handle_confirm_import_callback",
    "handle_export_callback",
    "handle_export_quest_button_callback",
    "handle_export_quest_menu_callback",
    "handle_import_quest_start_callback",
    "handle_view_import_details_callback",
    # Navigation
    "handle_back_to_start_callback",
    "handle_help_callback",
    "handle_report_bug_callback",
    # Sessions
    "handle_confirm_end_callback",
    "handle_confirm_start_callback",
    "handle_create_session_callback",
    "handle_hint_callback",
    "handle_session_creation_callback",
    "handle_session_custom_callback",
    "handle_session_end_callback",
    "handle_session_pause_callback",
    "handle_session_quick_callback",
    "handle_session_schedule_callback",
    "handle_session_status_callback",
    "handle_skip_stage_callback",
    # Stages
    "handle_add_stage_callback",
    "handle_confirm_delete_stage_callback",
    "handle_delete_stage_callback",
    "handle_edit_answers_callback",
    "handle_edit_base_points_callback",
    "handle_edit_hints_callback",
    "handle_edit_location_callback",
    "handle_edit_single_stage_callback",
    "handle_edit_stage_callback",
    "handle_edit_task_type_callback",
    "handle_edit_time_limit_callback",
    "handle_edit_title_callback",
    "handle_manage_stage_images_callback",
    "handle_move_stage_down_callback",
    "handle_move_stage_up_callback",
    "handle_reorder_stages_callback",
    "handle_remove_stage_image_callback",
    "handle_save_stage_callback",
    "handle_set_answers_callback",
    "handle_set_base_points_callback",
    "handle_set_hints_callback",
    "handle_set_location_callback",
    "handle_set_narrative_callback",
    "handle_set_question_callback",
    "handle_set_task_type_callback",
    "handle_set_time_limit_callback",
    "handle_set_title_callback",
    "handle_skip_answers_callback",
    "handle_skip_hints_callback",
    "handle_skip_time_limit_callback",
    "handle_view_stage_callback",
    "handle_view_stage_image_callback",
    # Voting
    "handle_cancel_quest_callback",
    "handle_force_start_callback",
    "handle_show_votes_callback",
    "handle_vote_participate_callback",
    "handle_vote_skip_callback",
]

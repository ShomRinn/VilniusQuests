"""Stage management callback handlers.

This module handles all stage-related callbacks including stage creation, editing,
deletion, reordering, and field-specific updates for the quest builder.
This is the largest callback module with comprehensive stage management features.
"""

import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def handle_add_stage_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle add stage button callback."""
    query = update.callback_query

    # Extract event_id from callback data
    event_id = int(data.split("_")[-1])

    # Start stage creation workflow
    context.user_data["creating_stage"] = True
    context.user_data["stage_event_id"] = event_id
    context.user_data["stage_step"] = "title"

    message = f"""
🏗️ Adding Stage to Event #{event_id}

Let's create your stage step by step!

Step 1/8: Stage Title
Enter a short, descriptive title for this stage:
(e.g., "Find the Cathedral", "Uzupis Mystery")
"""

    await query.edit_message_text(message)


async def handle_list_stages_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle list stages callback - show read-only stage list."""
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

        list_message = f"""
📋 Stage List - Event #{event_id}

Event: "{event.title}"
Status: {event.status.title()}
Total Stages: {len(stages)}

"""

        if stages:
            for i, stage in enumerate(stages, 1):
                list_message += f"""
{i}. {stage.title}
   📖 {stage.narrative[:60] + '...' if stage.narrative and len(stage.narrative) > 60 else stage.narrative or 'No description'}
   🎯 {stage.base_points or 0} points • Type: {stage.task_type or 'text'}
   ✅ {len(stage.correct_answers) if stage.correct_answers else 0} answers
"""
        else:
            list_message += "No stages configured yet.\n"

        keyboard = [
            [InlineKeyboardButton("🔙 Back to Event", callback_data=f"event_edit_{event_id}")],
            [InlineKeyboardButton("📋 My Events", callback_data="list_events")],
        ]

        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(list_message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stages: {str(e)}")


async def handle_reorder_stages_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle reorder stages callback."""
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

        if len(stages) < 2:
            await query.edit_message_text(
                f"""
🔄 Stage Reordering

❌ Cannot reorder stages

You need at least 2 stages to reorder them. This event currently has {len(stages)} stage(s).

Add more stages first:
• Use `/add_stage {event_id}` to add stages
• Come back here when you have multiple stages

💡 Tip: Plan your quest flow before adding stages for better organization.
"""
            )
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
                stage_buttons.append(
                    InlineKeyboardButton("⬆️", callback_data=f"move_stage_up_{event_id}_{stage.id}")
                )
            else:
                stage_buttons.append(InlineKeyboardButton("─", callback_data="disabled"))

            # Stage info button
            stage_buttons.append(
                InlineKeyboardButton(
                    f"{i + 1}. {stage.title[:15]}{'...' if len(stage.title) > 15 else ''}",
                    callback_data="stage_info",
                )
            )

            # Down button (disabled for last stage)
            if i < len(stages) - 1:
                stage_buttons.append(
                    InlineKeyboardButton(
                        "⬇️", callback_data=f"move_stage_down_{event_id}_{stage.id}"
                    )
                )
            else:
                stage_buttons.append(InlineKeyboardButton("─", callback_data="disabled"))

            keyboard.append(stage_buttons)

        # Add separator and navigation buttons
        keyboard.append([InlineKeyboardButton("─" * 25, callback_data="separator")])
        keyboard.extend(
            [
                [
                    InlineKeyboardButton(
                        "✅ Done Reordering", callback_data=f"event_stages_{event_id}"
                    )
                ],
                [InlineKeyboardButton("➕ Add New Stage", callback_data=f"add_stage_{event_id}")],
                [InlineKeyboardButton("🔙 Back to Event", callback_data=f"event_edit_{event_id}")],
            ]
        )

        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(reorder_message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stages: {str(e)}")


async def handle_edit_stages_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle edit stages list callback."""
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

        edit_message = f"""
📝 Edit Stages - Event #{event_id}

Event: "{event.title}"
Total Stages: {len(stages)}

Choose which stage to edit:
"""

        keyboard = []

        if stages:
            for i, stage in enumerate(stages, 1):
                keyboard.append(
                    [
                        InlineKeyboardButton(
                            f"✏️ Edit Stage {i}: {stage.title[:25]}{'...' if len(stage.title) > 25 else ''}",
                            callback_data=f"edit_stage_{event_id}_{stage.id}",
                        )
                    ]
                )
        else:
            edit_message += "\nNo stages to edit yet."

        # Add navigation buttons
        keyboard.extend(
            [
                [InlineKeyboardButton("➕ Add New Stage", callback_data=f"add_stage_{event_id}")],
                [
                    InlineKeyboardButton(
                        "🔙 Back to Stages", callback_data=f"event_stages_{event_id}"
                    )
                ],
            ]
        )

        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(edit_message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stages: {str(e)}")


async def handle_edit_single_stage_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing a single stage callback."""
    query = update.callback_query

    # Extract event_id and stage_id from callback data
    parts = data.split("_")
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
        images = materials.get("images", [])
        hints = stage.hints or []

        # Show detailed current values for each step
        location_preview = (
            stage.narrative[:80] + "..."
            if stage.narrative and len(stage.narrative) > 80
            else stage.narrative or "Not set"
        )
        answers_preview = (
            ", ".join(stage.correct_answers[:3]) if stage.correct_answers else "Not set"
        )
        if stage.correct_answers and len(stage.correct_answers) > 3:
            answers_preview += f" (+{len(stage.correct_answers) - 3} more)"
        hints_preview = (
            ", ".join([hint[:20] + "..." if len(hint) > 20 else hint for hint in hints[:2]])
            if hints
            else "Not set"
        )
        if hints and len(hints) > 2:
            hints_preview += f" (+{len(hints) - 2} more)"

        edit_message = f"""
✏️ Edit Stage #{stage_id}

Event: "{event.title if event else 'Unknown'}"
Stage: "{stage.title}"

📋 Current Configuration - Click to Edit:

1. 📝 Title: {stage.title}

2. 📍 Location, Description & Question:
{location_preview}

3. 🎮 Task Type: {stage.task_type or 'Not set'}

4. ✅ Correct Answers ({len(stage.correct_answers) if stage.correct_answers else 0}):
{answers_preview}

5. 🏆 Points: {stage.base_points or 0}

6. 💡 Hints ({len(hints)}):
{hints_preview}

7. ⏱️ Timer: {stage.time_limit or 'No limit'} {'minutes' if stage.time_limit else ''}

8. 📸 Images: {len(images)} attached

Choose which step to edit:
"""

        keyboard = [
            [
                InlineKeyboardButton(
                    "1️⃣ Title", callback_data=f"edit_step_title_{event_id}_{stage_id}"
                ),
                InlineKeyboardButton(
                    "2️⃣ Location & Question",
                    callback_data=f"edit_step_narrative_{event_id}_{stage_id}",
                ),
            ],
            [
                InlineKeyboardButton(
                    "3️⃣ Task Type", callback_data=f"edit_step_task_type_{event_id}_{stage_id}"
                ),
                InlineKeyboardButton(
                    "4️⃣ Answers", callback_data=f"edit_step_answers_{event_id}_{stage_id}"
                ),
            ],
            [
                InlineKeyboardButton(
                    "5️⃣ Points", callback_data=f"edit_step_points_{event_id}_{stage_id}"
                ),
                InlineKeyboardButton(
                    "6️⃣ Hints", callback_data=f"edit_step_hints_{event_id}_{stage_id}"
                ),
            ],
            [
                InlineKeyboardButton(
                    "7️⃣ Timer", callback_data=f"edit_step_timer_{event_id}_{stage_id}"
                ),
                InlineKeyboardButton(
                    "8️⃣ Image", callback_data=f"edit_step_image_{event_id}_{stage_id}"
                ),
            ],
            [
                InlineKeyboardButton(
                    "🗑️ Delete Stage", callback_data=f"delete_stage_{event_id}_{stage_id}"
                )
            ],
            [InlineKeyboardButton("🔙 Back to Stages", callback_data=f"event_stages_{event_id}")],
        ]

        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(edit_message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error loading stage: {str(e)}")


async def handle_move_stage_up_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle moving a stage up in order."""
    query = update.callback_query

    # Extract event_id and stage_id from callback data
    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Move the stage up
        success = db_manager.move_stage_up(stage_id)

        if success:
            # Refresh the reorder view
            await handle_reorder_stages_callback(update, context, f"reorder_stages_{event_id}")
        else:
            await query.answer("❌ Cannot move stage up further", show_alert=True)

    except Exception as e:
        await query.answer(f"❌ Error: {str(e)}", show_alert=True)


async def handle_move_stage_down_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle moving a stage down in order."""
    query = update.callback_query

    # Extract event_id and stage_id from callback data
    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Move the stage down
        success = db_manager.move_stage_down(stage_id)

        if success:
            # Refresh the reorder view
            await handle_reorder_stages_callback(update, context, f"reorder_stages_{event_id}")
        else:
            await query.answer("❌ Cannot move stage down further", show_alert=True)

    except Exception as e:
        await query.answer(f"❌ Error: {str(e)}", show_alert=True)


async def handle_delete_stage_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle stage deletion confirmation request."""
    query = update.callback_query

    # Extract event_id and stage_id from callback data
    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        stage = db_manager.get_stage(stage_id)
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return

        confirm_message = f"""
🗑️ Delete Stage?

Stage: "{stage.title}"
Points: {stage.base_points or 0}

⚠️ This action cannot be undone!

Are you sure you want to delete this stage?
"""

        keyboard = [
            [
                InlineKeyboardButton(
                    "🗑️ Yes, Delete Stage",
                    callback_data=f"confirm_delete_stage_{event_id}_{stage_id}",
                )
            ],
            [InlineKeyboardButton("🔙 Cancel", callback_data=f"edit_stage_{event_id}_{stage_id}")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(confirm_message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


async def handle_confirm_delete_stage_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle confirmed stage deletion."""
    query = update.callback_query

    # Extract event_id and stage_id from callback data
    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        stage = db_manager.get_stage(stage_id)
        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return

        # Delete the stage
        success = db_manager.delete_stage(stage_id)

        if success:
            success_message = f"""
✅ Stage Deleted Successfully

Stage: "{stage.title}" has been permanently deleted.

🗑️ Removed from Event #{event_id}
"""

            keyboard = [
                [InlineKeyboardButton("🏗️ Manage Stages", callback_data=f"event_stages_{event_id}")],
                [InlineKeyboardButton("➕ Add New Stage", callback_data=f"add_stage_{event_id}")],
                [InlineKeyboardButton("🔙 Back to Event", callback_data=f"event_edit_{event_id}")],
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)

            await query.edit_message_text(success_message, reply_markup=reply_markup)
        else:
            await query.edit_message_text("❌ Failed to delete stage. Please try again.")

    except Exception as e:
        await query.edit_message_text(f"❌ Error deleting stage: {str(e)}")


async def handle_confirm_stage_create_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle stage creation confirmation."""
    query = update.callback_query
    await query.answer()

    try:
        from handlers.message_handlers import create_stage_from_data

        await create_stage_from_data(update, context)
    except Exception as e:
        await query.edit_message_text(f"❌ Error creating stage: {str(e)}")


async def handle_cancel_stage_create_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle stage creation cancellation."""
    query = update.callback_query
    await query.answer()

    # Extract event_id from callback data
    event_id = data.split("_")[-1]

    # Clear user state
    context.user_data.clear()

    message = """
❌ Stage Creation Cancelled

The stage creation process has been cancelled.
All entered data has been cleared.

What would you like to do next?
"""

    keyboard = [
        [InlineKeyboardButton("➕ Add Another Stage", callback_data=f"add_stage_{event_id}")],
        [InlineKeyboardButton("🏗️ View Stages", callback_data=f"event_stages_{event_id}")],
        [InlineKeyboardButton("📋 Back to Events", callback_data="list_events")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(message, reply_markup=reply_markup)


async def handle_edit_stage_draft_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing stage draft details."""
    query = update.callback_query
    await query.answer()

    event_id = data.split("_")[-1]

    message = """
✏️ Edit Stage Details

Sorry, editing workflow is not yet implemented.
For now, please:

1. Click "Cancel" to abort this stage
2. Use the "Add Another Stage" button to create a new stage

This feature will be added in a future update.
"""

    keyboard = [
        [InlineKeyboardButton("❌ Cancel Stage", callback_data=f"cancel_stage_create_{event_id}")],
        [InlineKeyboardButton("➕ Add New Stage", callback_data=f"add_stage_{event_id}")],
        [InlineKeyboardButton("📋 Back to Events", callback_data="list_events")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(message, reply_markup=reply_markup)


# Step-by-step editing callbacks (8 functions for the creation wizard)


async def handle_edit_step_title_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing stage title step."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    context.user_data["editing_stage_field"] = "title"
    context.user_data["editing_stage_id"] = stage_id
    context.user_data["editing_event_id"] = event_id

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()
        stage = db_manager.get_stage(stage_id)

        message = f"""
📝 Edit Stage Title

Current Title: "{stage.title if stage else 'Unknown'}"

Please enter the new title for this stage:
(e.g., "Find the Cathedral", "Uzupis Mystery")
"""

        await query.edit_message_text(message)

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


async def handle_edit_step_narrative_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing stage narrative (location & question) step."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    context.user_data["editing_stage_field"] = "narrative"
    context.user_data["editing_stage_id"] = stage_id
    context.user_data["editing_event_id"] = event_id

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()
        stage = db_manager.get_stage(stage_id)

        message = f"""
📍 Edit Location, Description & Question

Current Narrative:
{stage.narrative if stage and stage.narrative else 'Not set'}

Please enter the full stage narrative including:
1. Location description
2. What players need to do
3. The question they need to answer

Example: "Go to Cathedral Square. Find the tall white bell tower with the golden cross on top. What year is written on the commemorative plaque?"
"""

        await query.edit_message_text(message)

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


async def handle_edit_step_task_type_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing task type step."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()
        stage = db_manager.get_stage(stage_id)

        message = f"""
🎮 Edit Task Type

Current Type: {stage.task_type if stage else 'text'}

Choose the answer type for this stage:
"""

        keyboard = [
            [
                InlineKeyboardButton("📝 Text", callback_data=f"set_task_type_{stage_id}_text"),
                InlineKeyboardButton("🔢 Number", callback_data=f"set_task_type_{stage_id}_number"),
            ],
            [
                InlineKeyboardButton(
                    "📍 Location", callback_data=f"set_task_type_{stage_id}_location"
                ),
                InlineKeyboardButton("📸 Photo", callback_data=f"set_task_type_{stage_id}_photo"),
            ],
            [InlineKeyboardButton("🔙 Cancel", callback_data=f"edit_stage_{event_id}_{stage_id}")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


async def handle_edit_step_answers_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing correct answers step."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    context.user_data["editing_stage_field"] = "answers"
    context.user_data["editing_stage_id"] = stage_id
    context.user_data["editing_event_id"] = event_id

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()
        stage = db_manager.get_stage(stage_id)

        current_answers = (
            ", ".join(stage.correct_answers) if stage and stage.correct_answers else "None"
        )

        message = f"""
✅ Edit Correct Answers

Current Answers: {current_answers}

Please enter the correct answers, separated by commas.

Example: "1386, 1387, Cathedral, Katedra"

This allows multiple variations of the correct answer.
"""

        await query.edit_message_text(message)

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


async def handle_edit_step_points_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing points step."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()
        stage = db_manager.get_stage(stage_id)

        message = f"""
🏆 Edit Points

Current Points: {stage.base_points if stage else 0}

Choose points for this stage:
"""

        keyboard = [
            [
                InlineKeyboardButton("50 pts", callback_data=f"set_points_{stage_id}_50"),
                InlineKeyboardButton("100 pts", callback_data=f"set_points_{stage_id}_100"),
            ],
            [
                InlineKeyboardButton("150 pts", callback_data=f"set_points_{stage_id}_150"),
                InlineKeyboardButton("200 pts", callback_data=f"set_points_{stage_id}_200"),
            ],
            [InlineKeyboardButton("🔙 Cancel", callback_data=f"edit_stage_{event_id}_{stage_id}")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


async def handle_edit_step_hints_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing hints step."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    context.user_data["editing_stage_field"] = "hints"
    context.user_data["editing_stage_id"] = stage_id
    context.user_data["editing_event_id"] = event_id

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()
        stage = db_manager.get_stage(stage_id)

        hints = stage.hints if stage and stage.hints else []
        hints_text = (
            "\n".join([f"{i + 1}. {hint}" for i, hint in enumerate(hints)]) if hints else "None"
        )

        message = f"""
💡 Edit Hints

Current Hints:
{hints_text}

Please enter the hints, one per line.

Example:
Look for the tallest structure
It has a golden cross on top
Check near the main entrance
"""

        await query.edit_message_text(message)

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


async def handle_edit_step_timer_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing timer step."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()
        stage = db_manager.get_stage(stage_id)

        message = f"""
⏱️ Edit Timer

Current Timer: {stage.time_limit if stage and stage.time_limit else 'No limit'} {'minutes' if stage and stage.time_limit else ''}

Choose time limit for this stage:
"""

        keyboard = [
            [
                InlineKeyboardButton("10 min", callback_data=f"set_timer_{stage_id}_10"),
                InlineKeyboardButton("20 min", callback_data=f"set_timer_{stage_id}_20"),
            ],
            [
                InlineKeyboardButton("30 min", callback_data=f"set_timer_{stage_id}_30"),
                InlineKeyboardButton("60 min", callback_data=f"set_timer_{stage_id}_60"),
            ],
            [
                InlineKeyboardButton("No limit", callback_data=f"set_timer_{stage_id}_0"),
            ],
            [InlineKeyboardButton("🔙 Cancel", callback_data=f"edit_stage_{event_id}_{stage_id}")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


async def handle_edit_step_image_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing image step."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()
        stage = db_manager.get_stage(stage_id)

        materials = stage.materials or {} if stage else {}
        images = materials.get("images", [])

        message = f"""
📸 Edit Stage Image

Current Images: {len(images)} attached

What would you like to do?
"""

        keyboard = [
            [
                InlineKeyboardButton(
                    "👁️ View Images", callback_data=f"view_stage_images_{event_id}_{stage_id}"
                ),
            ],
            [
                InlineKeyboardButton(
                    "📤 Upload Image", callback_data=f"upload_stage_image_{event_id}_{stage_id}"
                ),
            ],
        ]

        if images:
            keyboard.append(
                [
                    InlineKeyboardButton(
                        "🗑️ Remove Images",
                        callback_data=f"remove_stage_images_{event_id}_{stage_id}",
                    ),
                ]
            )

        keyboard.append(
            [InlineKeyboardButton("🔙 Cancel", callback_data=f"edit_stage_{event_id}_{stage_id}")]
        )

        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


# Direct field setters (4 functions)


async def handle_set_task_type_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle setting task type."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    stage_id = int(parts[-2])
    task_type = parts[-1]

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Update task type
        stage = db_manager.get_stage(stage_id)
        if stage:
            db_manager.update_stage_field(stage_id, "task_type", task_type)

            # Get event_id for navigation
            from database.models import Stage

            with db_manager.get_session() as db_session:
                stage_obj = db_session.query(Stage).filter(Stage.id == stage_id).first()
                event_id = stage_obj.event_id if stage_obj else None

            await query.edit_message_text(
                f"✅ Task type updated to: {task_type}",
                reply_markup=InlineKeyboardMarkup(
                    [
                        [
                            InlineKeyboardButton(
                                "🔙 Back to Stage",
                                callback_data=f"edit_stage_{event_id}_{stage_id}",
                            )
                        ]
                    ]
                ),
            )
        else:
            await query.edit_message_text("❌ Stage not found")

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


async def handle_set_points_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle setting points."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    stage_id = int(parts[-2])
    points = int(parts[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Update points
        stage = db_manager.get_stage(stage_id)
        if stage:
            db_manager.update_stage_field(stage_id, "base_points", points)

            # Get event_id for navigation
            from database.models import Stage

            with db_manager.get_session() as db_session:
                stage_obj = db_session.query(Stage).filter(Stage.id == stage_id).first()
                event_id = stage_obj.event_id if stage_obj else None

            await query.edit_message_text(
                f"✅ Points updated to: {points}",
                reply_markup=InlineKeyboardMarkup(
                    [
                        [
                            InlineKeyboardButton(
                                "🔙 Back to Stage",
                                callback_data=f"edit_stage_{event_id}_{stage_id}",
                            )
                        ]
                    ]
                ),
            )
        else:
            await query.edit_message_text("❌ Stage not found")

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


async def handle_set_timer_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle setting timer."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    stage_id = int(parts[-2])
    timer = int(parts[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Update timer (0 means no limit)
        stage = db_manager.get_stage(stage_id)
        if stage:
            db_manager.update_stage_field(stage_id, "time_limit", timer if timer > 0 else None)

            # Get event_id for navigation
            from database.models import Stage

            with db_manager.get_session() as db_session:
                stage_obj = db_session.query(Stage).filter(Stage.id == stage_id).first()
                event_id = stage_obj.event_id if stage_obj else None

            timer_text = f"{timer} minutes" if timer > 0 else "No limit"
            await query.edit_message_text(
                f"✅ Timer updated to: {timer_text}",
                reply_markup=InlineKeyboardMarkup(
                    [
                        [
                            InlineKeyboardButton(
                                "🔙 Back to Stage",
                                callback_data=f"edit_stage_{event_id}_{stage_id}",
                            )
                        ]
                    ]
                ),
            )
        else:
            await query.edit_message_text("❌ Stage not found")

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


async def handle_clear_hints_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle clearing hints."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Clear hints
        stage = db_manager.get_stage(stage_id)
        if stage:
            db_manager.update_stage_field(stage_id, "hints", [])

            await query.edit_message_text(
                "✅ Hints cleared",
                reply_markup=InlineKeyboardMarkup(
                    [
                        [
                            InlineKeyboardButton(
                                "🔙 Back to Stage",
                                callback_data=f"edit_stage_{event_id}_{stage_id}",
                            )
                        ]
                    ]
                ),
            )
        else:
            await query.edit_message_text("❌ Stage not found")

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


# Image management callbacks (4 functions)


async def handle_view_stage_images_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle viewing stage images."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()
        stage = db_manager.get_stage(stage_id)

        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return

        materials = stage.materials or {}
        images = materials.get("images", [])

        if not images:
            await query.edit_message_text(
                "📸 No images attached to this stage yet.",
                reply_markup=InlineKeyboardMarkup(
                    [
                        [
                            InlineKeyboardButton(
                                "📤 Upload Image",
                                callback_data=f"upload_stage_image_{event_id}_{stage_id}",
                            )
                        ],
                        [
                            InlineKeyboardButton(
                                "🔙 Back", callback_data=f"edit_stage_{event_id}_{stage_id}"
                            )
                        ],
                    ]
                ),
            )
            return

        # Send images to user
        for i, image_data in enumerate(images, 1):
            file_id = image_data.get("file_id")
            if file_id:
                caption = f"Image {i}/{len(images)} for stage: {stage.title}"
                await context.bot.send_photo(
                    chat_id=query.message.chat_id, photo=file_id, caption=caption
                )

        await query.edit_message_text(
            f"✅ Sent {len(images)} image(s)",
            reply_markup=InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton(
                            "🔙 Back to Stage", callback_data=f"edit_stage_{event_id}_{stage_id}"
                        )
                    ]
                ]
            ),
        )

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


async def handle_remove_stage_images_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle removing stage images confirmation."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()
        stage = db_manager.get_stage(stage_id)

        if not stage:
            await query.edit_message_text("❌ Stage not found")
            return

        materials = stage.materials or {}
        images = materials.get("images", [])

        message = f"""
🗑️ Remove Stage Images?

This stage has {len(images)} image(s) attached.

⚠️ This action cannot be undone!

Are you sure you want to remove all images?
"""

        keyboard = [
            [
                InlineKeyboardButton(
                    "🗑️ Yes, Remove All",
                    callback_data=f"confirm_remove_images_{event_id}_{stage_id}",
                )
            ],
            [InlineKeyboardButton("🔙 Cancel", callback_data=f"edit_stage_{event_id}_{stage_id}")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(message, reply_markup=reply_markup)

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


async def handle_confirm_remove_images_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle confirmed image removal."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    try:
        from database.db_manager import DatabaseManager

        db_manager = DatabaseManager()

        # Remove images
        stage = db_manager.get_stage(stage_id)
        if stage:
            materials = stage.materials or {}
            materials["images"] = []
            db_manager.update_stage_field(stage_id, "materials", materials)

            await query.edit_message_text(
                "✅ All images removed",
                reply_markup=InlineKeyboardMarkup(
                    [
                        [
                            InlineKeyboardButton(
                                "🔙 Back to Stage",
                                callback_data=f"edit_stage_{event_id}_{stage_id}",
                            )
                        ]
                    ]
                ),
            )
        else:
            await query.edit_message_text("❌ Stage not found")

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")


async def handle_upload_stage_image_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle uploading stage image."""
    query = update.callback_query
    await query.answer()

    parts = data.split("_")
    event_id = int(parts[-2])
    stage_id = int(parts[-1])

    # Set user state for image upload
    context.user_data["uploading_stage_image"] = True
    context.user_data["upload_stage_id"] = stage_id
    context.user_data["upload_event_id"] = event_id

    message = """
📤 Upload Stage Image

Please send the image file now.

Supported formats:
• JPG, PNG
• Max size: 20MB

The image will be shown to players when they reach this stage.

Send the image or type /cancel to abort.
"""

    await query.edit_message_text(message)


# Category editing callbacks (6 functions)


async def handle_edit_stage_title_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing stage title and description."""
    query = update.callback_query
    await query.answer()

    # This is the category view, redirect to step editing
    await handle_edit_step_title_callback(update, context, data)


async def handle_edit_stage_task_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing stage task."""
    query = update.callback_query
    await query.answer()

    # Redirect to task type editing
    await handle_edit_step_task_type_callback(update, context, data)


async def handle_edit_stage_scoring_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing stage scoring."""
    query = update.callback_query
    await query.answer()

    # Redirect to points editing
    await handle_edit_step_points_callback(update, context, data)


async def handle_edit_stage_hints_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing stage hints."""
    query = update.callback_query
    await query.answer()

    # Redirect to hints editing
    await handle_edit_step_hints_callback(update, context, data)


async def handle_edit_stage_timers_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing stage timers."""
    query = update.callback_query
    await query.answer()

    # Redirect to timer editing
    await handle_edit_step_timer_callback(update, context, data)


async def handle_edit_stage_materials_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, data: str
) -> None:
    """Handle editing stage materials (images)."""
    query = update.callback_query
    await query.answer()

    # Redirect to image editing
    await handle_edit_step_image_callback(update, context, data)


# Export all functions
__all__ = [
    "handle_add_stage_callback",
    "handle_list_stages_callback",
    "handle_reorder_stages_callback",
    "handle_edit_stages_callback",
    "handle_edit_single_stage_callback",
    "handle_move_stage_up_callback",
    "handle_move_stage_down_callback",
    "handle_delete_stage_callback",
    "handle_confirm_delete_stage_callback",
    "handle_confirm_stage_create_callback",
    "handle_cancel_stage_create_callback",
    "handle_edit_stage_draft_callback",
    "handle_edit_step_title_callback",
    "handle_edit_step_narrative_callback",
    "handle_edit_step_task_type_callback",
    "handle_edit_step_answers_callback",
    "handle_edit_step_points_callback",
    "handle_edit_step_hints_callback",
    "handle_edit_step_timer_callback",
    "handle_edit_step_image_callback",
    "handle_set_task_type_callback",
    "handle_set_points_callback",
    "handle_set_timer_callback",
    "handle_clear_hints_callback",
    "handle_view_stage_images_callback",
    "handle_remove_stage_images_callback",
    "handle_confirm_remove_images_callback",
    "handle_upload_stage_image_callback",
    "handle_edit_stage_title_callback",
    "handle_edit_stage_task_callback",
    "handle_edit_stage_scoring_callback",
    "handle_edit_stage_hints_callback",
    "handle_edit_stage_timers_callback",
    "handle_edit_stage_materials_callback",
]

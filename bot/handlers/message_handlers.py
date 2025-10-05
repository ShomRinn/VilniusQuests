"""
Message handlers for text input processing
"""

import logging
import os
import json
from datetime import datetime
from pathlib import Path
from telegram import Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)

async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle text messages based on user state."""
    user_data = context.user_data
    text = update.message.text.strip()
    
    # Debug logging
    logger.info(f"📝 Text message received: '{text}' from user {update.effective_user.id} in {update.effective_chat.type}")
    logger.info(f"🔍 User data: creating_event={user_data.get('creating_event')}, creating_stage={user_data.get('creating_stage')}, stage_step={user_data.get('stage_step')}")
    
    # Check if user is reporting a bug (works in both private and group chats)
    if user_data.get('reporting_bug'):
        await handle_bug_report_step(update, context, text)
        return
    
    # Only handle admin workflows in private chats
    if update.effective_chat.type == 'private':
        # Check if user is creating an event
        if user_data.get('creating_event'):
            await handle_event_creation_step(update, context, text)
            return
        
        # Check if user is creating a stage
        if user_data.get('creating_stage'):
            await handle_stage_creation_step(update, context, text)
            return
        
        # Check if user is editing an event
        if user_data.get('editing_event'):
            await handle_event_editing_step(update, context, text)
            return
        
        # Check if user is editing a stage field
        if user_data.get('editing_field'):
            await handle_field_editing_step(update, context, text)
            return
        
        # Check if user is importing a quest
        if user_data.get('importing_quest'):
            await handle_import_text_step(update, context, text)
            return
    
    # Check if this is a quest answer in a group
    if update.effective_chat.type != 'private':
        # First check if this is a voting message
        await handle_voting_text(update, context, text)
        # Then check for quest answers
        await handle_quest_answer(update, context, text)
        return
    
    # Default response for unhandled messages
    await update.message.reply_text(
        "💭 I didn't understand that. Use /help to see available commands or /start to begin!"
    )

async def handle_event_creation_step(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    """Handle steps in event creation workflow."""
    user_data = context.user_data
    step = user_data.get('event_step')
    
    if step == 'title':
        # Store title and move to description
        user_data['event_title'] = text
        user_data['event_step'] = 'description'
        
        await update.message.reply_text(f"""
✅ Title saved: {text}

Step 2/4: Event Description
Write a brief description of your quest (what players will experience):
""")
    
    elif step == 'description':
        # Store description and move to mode selection
        user_data['event_description'] = text
        user_data['event_step'] = 'mode'
        
        message = f"""
✅ Description saved: {text}

Step 3/4: Quest Mode
Choose how answers will be validated:

Auto - Automatic text/number checking
Manual - Admin approves each answer  
Mixed - Some auto, some manual stages
"""
        
        # Create mode selection buttons
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        keyboard = [
            [InlineKeyboardButton("🤖 Auto Mode", callback_data='mode_auto')],
            [InlineKeyboardButton("👤 Manual Mode", callback_data='mode_manual')],
            [InlineKeyboardButton("🔄 Mixed Mode", callback_data='mode_mixed')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(message, reply_markup=reply_markup)
    
    elif step == 'mode':
        # Validate mode and move to final step
        mode = text.lower()
        if mode not in ['auto', 'manual', 'mixed']:
            await update.message.reply_text(
                "❌ Please reply with: auto, manual, or mixed"
            )
            return
        
        user_data['event_mode'] = mode
        user_data['event_step'] = 'confirm'
        
        # Show summary and confirm
        title = user_data['event_title']
        description = user_data['event_description']
        
        summary = f"""
📋 Step 4/4: Confirm Event Creation

Title: {title}
Description: {description}  
Mode: {mode.title()}

✅ Create this event?
"""
        
        # Create confirmation buttons
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        keyboard = [
            [InlineKeyboardButton("✅ Yes, Create Event", callback_data='confirm_event_create')],
            [InlineKeyboardButton("❌ Cancel", callback_data='cancel_event_create')],
            [InlineKeyboardButton("✏️ Edit Details", callback_data='edit_event_draft')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(summary, reply_markup=reply_markup)
    
    elif step == 'confirm':
        if text.lower() in ['yes', 'y', 'create', 'confirm']:
            # Create the event
            await create_event_from_data(update, context)
        elif text.lower() in ['no', 'n', 'cancel', 'abort']:
            # Cancel creation
            user_data.clear()
            await update.message.reply_text("❌ Event creation cancelled.")
        else:
            await update.message.reply_text(
                "Please reply 'yes' to create the event or 'cancel' to abort."
            )

async def create_event_from_data(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Create event from collected user data."""
    user_data = context.user_data
    
    # Get database manager from bot instance
    from telegram_bot import VilniusQuestsBot
    
    try:
        # Create event in database
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        event = db_manager.create_event(
            title=user_data['event_title'],
            description=user_data['event_description'],
            creator_id=update.effective_user.id,
            mode=user_data['event_mode']
        )
        
        success_message = f"""
🎉 Event Created Successfully!

📋 Event Details:
• ID: #{event.id}
• Title: {event.title}
• Mode: {event.mode.title()}
• Status: Draft

🏗️ Next Steps:
1. Add stages with `/add_stage {event.id}`
2. Configure tasks and challenges
3. Publish when ready with `/publish_event {event.id}`
4. Create sessions to start playing!
"""
        
        # Create interactive buttons
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        keyboard = [
            [InlineKeyboardButton("➕ Add First Stage", callback_data=f'add_stage_{event.id}')],
            [InlineKeyboardButton("📋 View All Events", callback_data='list_events')],
            [InlineKeyboardButton("🏗️ Manage Stages", callback_data=f'event_stages_{event.id}')],
            [InlineKeyboardButton("📤 Publish Event", callback_data=f'publish_event_{event.id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Clear user state
        user_data.clear()
        
        # Handle both message and callback query contexts
        if update.callback_query:
            await update.callback_query.edit_message_text(success_message, reply_markup=reply_markup)
        else:
            await update.message.reply_text(success_message, reply_markup=reply_markup)
        
    except Exception as e:
        error_message = f"""
❌ Error Creating Event

There was a problem saving your event to the database.
Error: {str(e)}

Please try again or contact support.
"""
        # Clear user state on error too
        user_data.clear()
        
        # Handle both message and callback query contexts
        if update.callback_query:
            await update.callback_query.edit_message_text(error_message)
        else:
            await update.message.reply_text(error_message)

async def handle_stage_creation_step(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    """Handle steps in stage creation workflow."""
    user_data = context.user_data
    step = user_data.get('stage_step')
    event_id = user_data.get('stage_event_id')
    
    if step == 'title':
        # Store title and move to narrative
        user_data['stage_title'] = text
        user_data['stage_step'] = 'narrative'
        
        await update.message.reply_text(f"""
✅ Title saved: {text}

Step 2/9: Location & Description
Enter the location and what players should do:
(e.g., "Go to Cathedral Square. Find the monument with three crosses.")
""")
    
    elif step == 'narrative':
        # Store narrative and move to question
        user_data['stage_narrative'] = text
        user_data['stage_step'] = 'question'
        
        await update.message.reply_text(f"""
✅ Location saved: {text[:100]}{"..." if len(text) > 100 else ""}

Step 3/9: Question
What question should players answer at this location?
(e.g., "What year was this monument erected?", "How many windows are on the front facade?")
""")
    
    elif step == 'question':
        # Store question and move to task type
        user_data['stage_question'] = text
        user_data['stage_step'] = 'task_type'
        
        message = f"""
✅ Question saved: {text[:100]}{"..." if len(text) > 100 else ""}

Step 4/9: Task Type
How should answers be validated?

auto - Automatic text checking
manual - Admin reviews each answer
mixed - Some auto validation + admin review

Reply with: auto, manual, or mixed
"""
        
        await update.message.reply_text(message)
    
    elif step == 'task_type':
        # Validate task type and move to answers
        task_type = text.lower()
        if task_type not in ['auto', 'manual', 'mixed']:
            await update.message.reply_text(
                "❌ Please reply with: auto, manual, or mixed"
            )
            return
        
        user_data['stage_task_type'] = task_type
        user_data['stage_step'] = 'answers'
        
        await update.message.reply_text(f"""
✅ Task type saved: {task_type.title()}

Step 5/9: Correct Answers
Enter the correct answers (one per line):
(e.g., for "What year was Uzupis Republic declared?")
1997
nineteen ninety seven
1997 year

💡 Tips:
• Each line is one valid answer
• Case doesn't matter for auto validation
• Use synonyms for better player experience
""")
    
    elif step == 'answers':
        # Store answers and move to scoring
        answers = [line.strip() for line in text.split('\n') if line.strip()]
        user_data['stage_answers'] = answers
        user_data['stage_step'] = 'scoring'
        
        await update.message.reply_text(f"""
✅ Answers saved: {len(answers)} accepted answers

Step 6/9: Scoring
Enter base points for completing this stage:
(e.g., 50, 100, 75)

💡 Standard values:
• Easy stages: 25-50 points
• Medium stages: 50-100 points  
• Hard stages: 100-200 points
""")
    
    elif step == 'scoring':
        # Validate scoring and move to confirmation
        try:
            points = int(text.strip())
            if points < 0 or points > 1000:
                await update.message.reply_text(
                    "❌ Points must be between 0 and 1000"
                )
                return
        except ValueError:
            await update.message.reply_text(
                "❌ Please enter a valid number for points"
            )
            return
        
        user_data['stage_points'] = points
        user_data['stage_step'] = 'hints'
        
        await update.message.reply_text(f"""
✅ Points saved: {points}

Step 7/9: Hints (Optional)
Provide hints to help players if they get stuck.

💡 Hint Format:
Enter hints separated by semicolons (;) or type "skip" to continue:
• Example: "Look for statues;Count the windows;Check the inscription"
• Hints are revealed progressively
• Each hint costs points

Options:
• Enter hints: "Hint 1;Hint 2;Hint 3"
• Type "skip" to continue without hints
""")
    
    elif step == 'hints':
        # Handle hints step
        if text.lower() in ['skip', 'none', 'no']:
            # Skip hints and move to timers
            user_data['stage_step'] = 'timers'
            await update.message.reply_text(f"""
✅ Hints skipped

Step 8/9: Timers (Optional)
Set time limits for this stage.

⏱️ Timer Options:
Enter time limit in minutes or type "skip" to continue:
• Example: "30" for 30 minutes
• Type "skip" for no time limit
• Time limits add pressure and urgency

Recommended:
• Easy stages: 20-30 minutes
• Medium stages: 15-25 minutes
• Hard stages: 10-20 minutes
""")
        else:
            # Parse hints
            hints = [hint.strip() for hint in text.split(';') if hint.strip()]
            if not hints:
                await update.message.reply_text("❌ Please enter at least one hint or type 'skip'")
                return
            
            user_data['stage_hints'] = hints
            user_data['stage_step'] = 'timers'
            
            await update.message.reply_text(f"""
✅ Hints saved: {len(hints)} hints configured

Step 8/9: Timers (Optional)
Set time limits for this stage.

⏱️ Timer Options:
Enter time limit in minutes or type "skip" to continue:
• Example: "30" for 30 minutes
• Type "skip" for no time limit
• Time limits add pressure and urgency

Recommended:
• Easy stages: 20-30 minutes
• Medium stages: 15-25 minutes
• Hard stages: 10-20 minutes
""")
    
    elif step == 'timers':
        # Handle timers step
        if text.lower() in ['skip', 'none', 'no']:
            # Skip timers and move to image
            user_data['stage_step'] = 'image'
            await update.message.reply_text(f"""
✅ Timers skipped

Step 9/9: Stage Image (Optional)
You can attach an image to help players with this stage.

📸 Image Options:
• Send a photo to attach it to this stage
• Type "skip" to continue without an image
• Type "cancel" to abort stage creation

💡 Tips:
• Images will be shown when teams reach this stage
• Maximum file size: 20MB
• Supported formats: JPG, PNG, GIF, WebP
• Add a caption to your photo for additional context
""")
        else:
            # Validate timer
            try:
                time_limit = int(text.strip())
                if time_limit < 1 or time_limit > 360:  # 1 minute to 6 hours
                    await update.message.reply_text(
                        "❌ Time limit must be between 1 and 360 minutes"
                    )
                    return
            except ValueError:
                await update.message.reply_text(
                    "❌ Please enter a valid number of minutes or type 'skip'"
                )
                return
            
            user_data['stage_time_limit'] = time_limit
            user_data['stage_step'] = 'image'
            
            await update.message.reply_text(f"""
✅ Timer saved: {time_limit} minutes

Step 9/9: Stage Image (Optional)
You can attach an image to help players with this stage.

📸 Image Options:
• Send a photo to attach it to this stage
• Type "skip" to continue without an image
• Type "cancel" to abort stage creation

💡 Tips:
• Images will be shown when teams reach this stage
• Maximum file size: 20MB
• Supported formats: JPG, PNG, GIF, WebP
• Add a caption to your photo for additional context
""")
    
    elif step == 'image':
        # Handle text responses for image step
        if text.lower() in ['skip', 'none', 'no']:
            # Skip image and move to confirmation
            user_data['stage_step'] = 'confirm'
            await show_stage_creation_summary(update, context)
        elif text.lower() in ['cancel', 'abort']:
            # Cancel creation
            user_data.clear()
            await update.message.reply_text("❌ Stage creation cancelled.")
        else:
            await update.message.reply_text(
                "📸 Please send a photo, type 'skip' to continue without image, or 'cancel' to abort."
            )
    
    elif step == 'confirm':
        if text.lower() in ['yes', 'y', 'create', 'confirm']:
            # Create the stage
            await create_stage_from_data(update, context)
        elif text.lower() in ['no', 'n', 'cancel', 'abort']:
            # Cancel creation
            user_data.clear()
            await update.message.reply_text("❌ Stage creation cancelled.")
        else:
            await update.message.reply_text(
                "Please reply 'yes' to create the stage or 'cancel' to abort."
            )

async def show_stage_creation_summary(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show stage creation summary for confirmation."""
    user_data = context.user_data
    event_id = user_data.get('stage_event_id')
    
    title = user_data['stage_title']
    narrative = user_data['stage_narrative']
    task_type = user_data['stage_task_type']
    answers = user_data['stage_answers']
    points = user_data['stage_points']
    has_image = 'stage_image' in user_data
    has_hints = 'stage_hints' in user_data
    has_timer = 'stage_time_limit' in user_data
    
    summary = f"""
📋 Confirm Stage Creation

🏗️ Stage Summary:
• Event: #{event_id}
• Title: {title}
• Type: {task_type.title()}
• Points: {points}
• Answers: {len(answers)} configured
• Hints: {len(user_data['stage_hints']) if has_hints else 0} configured
• Timer: {user_data['stage_time_limit'] if has_timer else 'No limit'} {'minutes' if has_timer else ''}
• Image: {'✅ Attached' if has_image else '❌ None'}

📝 Narrative Preview:
{narrative[:200]}{"..." if len(narrative) > 200 else ""}

✅ Create this stage?
"""
    
    # Create confirmation buttons
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    keyboard = [
        [InlineKeyboardButton("✅ Yes, Create Stage", callback_data=f'confirm_stage_create_{event_id}')],
        [InlineKeyboardButton("❌ Cancel", callback_data=f'cancel_stage_create_{event_id}')],
        [InlineKeyboardButton("✏️ Edit Details", callback_data=f'edit_stage_draft_{event_id}')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(summary, reply_markup=reply_markup)

async def create_stage_from_data(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Create stage from collected user data."""
    user_data = context.user_data
    
    try:
        # Create stage in database
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        event_id = user_data['stage_event_id']
        
        # Get current stage count for order_index
        stages = db_manager.get_stages(event_id)
        order_index = len(stages) + 1
        
        stage = db_manager.add_stage(
            event_id=event_id,
            title=user_data['stage_title'],
            narrative=user_data['stage_narrative'],
            order_index=order_index
        )
        
        # Update stage with additional data
        stage = db_manager.update_stage_details(
            stage_id=stage.id,
            task_type=user_data['stage_task_type'],
            correct_answers=user_data['stage_answers'],
            base_points=user_data['stage_points'],
            hints=user_data.get('stage_hints'),
            time_limit=user_data.get('stage_time_limit')
        )
        
        # Store stage info before potential session issues
        stage_id = stage.id
        stage_title = stage.title
        
        # Add image if provided
        if 'stage_image' in user_data:
            image_data = user_data['stage_image']
            materials = {
                "images": [image_data]
            }
            db_manager.update_stage_materials(stage_id, materials)
        
        has_image = 'stage_image' in user_data
        has_hints = 'stage_hints' in user_data
        has_timer = 'stage_time_limit' in user_data
        
        success_message = f"""
🎉 Stage Created Successfully!

🏗️ Stage Details:
• ID: #{stage_id}
• Event: #{event_id}
• Title: {stage_title}
• Order: #{order_index}
• Type: {user_data['stage_task_type'].title()}
• Points: {user_data['stage_points']}
• Answers: {len(user_data['stage_answers'])} configured
• Hints: {len(user_data['stage_hints']) if has_hints else 0} configured
• Timer: {user_data['stage_time_limit'] if has_timer else 'No limit'} {'minutes' if has_timer else ''}
• Image: {'✅ Attached' if has_image else '❌ None'}
"""
        
        # Create interactive buttons
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        keyboard = [
            [InlineKeyboardButton("➕ Add Another Stage", callback_data=f'add_stage_{event_id}')],
            [InlineKeyboardButton("🏗️ View All Stages", callback_data=f'event_stages_{event_id}')],
            [InlineKeyboardButton("✏️ Edit This Stage", callback_data=f'edit_stage_{event_id}_{stage_id}')],
            [InlineKeyboardButton("📤 Publish Event", callback_data=f'publish_event_{event_id}')],
            [InlineKeyboardButton("📋 Back to Events", callback_data='list_events')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Clear user state
        user_data.clear()
        
        await update.message.reply_text(success_message, reply_markup=reply_markup)
        
    except Exception as e:
        await update.message.reply_text(f"""
❌ Error Creating Stage

There was a problem saving your stage to the database.
Error: {str(e)}

Please try again or contact support.
""")
        # Clear user state on error too
        user_data.clear(        )

async def handle_field_editing_step(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    """Handle text input for field editing."""
    user_data = context.user_data
    field = user_data.get('editing_field')
    stage_id = user_data.get('editing_stage_id')
    event_id = user_data.get('editing_event_id')
    
    if text.lower() in ['cancel', 'abort']:
        # Cancel editing
        user_data.pop('editing_field', None)
        user_data.pop('editing_stage_id', None)
        user_data.pop('editing_event_id', None)
        
        await update.message.reply_text("❌ Edit cancelled.")
        return
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        if field == 'title':
            # Update title
            stage = db_manager.get_stage(stage_id)
            if stage:
                # Update title directly in the stage object
                from database.models import Stage
                with db_manager.get_session() as session:
                    stage_obj = session.query(Stage).filter(Stage.id == stage_id).first()
                    stage_obj.title = text
                    session.commit()
                
                await update.message.reply_text(f"""
✅ Title Updated Successfully

New Title: {text}

The stage title has been updated.
""")
        
        elif field == 'narrative':
            # Update narrative/description
            from database.models import Stage
            with db_manager.get_session() as session:
                stage_obj = session.query(Stage).filter(Stage.id == stage_id).first()
                stage_obj.narrative = text
                session.commit()
            
            await update.message.reply_text(f"""
✅ Location & Description Updated

New Description: {text[:100]}{"..." if len(text) > 100 else ""}

The stage location and description have been updated.
""")
        
        elif field == 'question':
            # For questions, we'll store them in a special way or combine with narrative
            # For now, let's just update the narrative to include the question
            current_stage = db_manager.get_stage(stage_id)
            new_narrative = f"{current_stage.narrative}\n\nQuestion: {text}" if current_stage.narrative else f"Question: {text}"
            
            from database.models import Stage
            with db_manager.get_session() as session:
                stage_obj = session.query(Stage).filter(Stage.id == stage_id).first()
                stage_obj.narrative = new_narrative
                session.commit()
            
            await update.message.reply_text(f"""
✅ Question Updated

New Question: {text}

The question has been added to the stage description.
""")
        
        elif field == 'answers':
            # Update answers
            answers = [line.strip() for line in text.split('\n') if line.strip()]
            db_manager.update_stage_details(stage_id, correct_answers=answers)
            
            await update.message.reply_text(f"""
✅ Answers Updated

New Answers: {len(answers)} configured
{chr(10).join([f"• {answer}" for answer in answers[:5]])}
{"..." if len(answers) > 5 else ""}

The correct answers have been updated.
""")
        
        elif field == 'points':
            # Update points
            try:
                points = int(text)
                if points < 0 or points > 1000:
                    await update.message.reply_text("❌ Points must be between 0 and 1000")
                    return
                
                db_manager.update_stage_details(stage_id, base_points=points)
                
                await update.message.reply_text(f"""
✅ Points Updated

New Points: {points}

The base points for this stage have been updated.
""")
            except ValueError:
                await update.message.reply_text("❌ Please enter a valid number for points")
                return
        
        elif field == 'hints':
            # Update hints
            hints = [hint.strip() for hint in text.split(';') if hint.strip()]
            db_manager.update_stage_details(stage_id, hints=hints)
            
            await update.message.reply_text(f"""
✅ Hints Updated

New Hints: {len(hints)} configured
{chr(10).join([f"{i+1}. {hint}" for i, hint in enumerate(hints)])}

The hints have been updated.
""")
        
        # Clear editing state
        user_data.pop('editing_field', None)
        user_data.pop('editing_stage_id', None)
        user_data.pop('editing_event_id', None)
        
        # Show navigation buttons
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        keyboard = [
            [InlineKeyboardButton("✏️ Back to Stage Editor", callback_data=f'edit_stage_{event_id}_{stage_id}')],
            [InlineKeyboardButton("🔙 Back to Stages", callback_data=f'event_stages_{event_id}')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text("What would you like to do next?", reply_markup=reply_markup)
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error updating {field}: {str(e)}")

async def handle_quest_answer(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    """Handle quest answers in group chats."""
    chat = update.effective_chat
    user = update.effective_user
    
    if chat.type == 'private':
        return  # Only handle group messages
    
    # Only process messages that are replies to stage messages
    if not update.message.reply_to_message:
        return  # Not a reply, ignore
    
    # Check if the replied message is from the bot
    if update.message.reply_to_message.from_user.id != context.bot.id:
        return  # Not replying to bot message
    
    # Check if the replied message contains stage content (has an image or contains stage keywords)
    replied_msg = update.message.reply_to_message
    if not (replied_msg.photo or 
            replied_msg.caption and any(keyword in replied_msg.caption.lower() 
                                      for keyword in ['stage', 'challenge', 'question', '🎯', '📍']) or
            replied_msg.text and any(keyword in replied_msg.text.lower() 
                                   for keyword in ['stage', 'challenge', 'question', '🎯', '📍'])):
        return  # Not a stage message
    
    # Check if user is banned
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        ban_status = db_manager.is_user_banned(user.id)
        if ban_status['banned']:
            await update.message.reply_text(f"""
🚫 Access Denied

{user.first_name}, you are currently banned from participating.

Reason: {ban_status['reason']}
Contact: System administrators for appeals
""")
            return
    except Exception:
        pass  # Continue if ban check fails
    
    # Check for team join command
    if text.lower().startswith('join team '):
        await handle_team_join(update, context, text)
        return
    
    # Check for special commands
    if text.lower() in ['hint', 'progress', 'leaderboard', 'status']:
        await handle_player_command(update, context, text.lower())
        return
    
    try:
        # Check if this chat has an active session
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        session = db_manager.get_session_by_chat(chat.id)
        if not session:
            return  # No active session in this chat
        
        # Get the group team (all members participate)
        team = db_manager.get_team_by_chat(session.id, chat.id)
        if not team:
            await update.message.reply_text(f"""
❌ No Active Quest

{user.first_name}, there's no active quest in this group.

To start a quest:
• Ask admin to use `/start #quest_id`
""")
            return
        
        # Check if user is an admin (admins don't participate)
        try:
            chat_member = await context.bot.get_chat_member(chat.id, user.id)
            if chat_member.status in ['administrator', 'creator']:
                await update.message.reply_text(f"""
ℹ️ Admin Notice

{user.first_name}, you're a group administrator and don't participate in quests.

Your role:
• Monitor quest progress
• Help resolve any issues
• Manage session controls

Players: Regular group members only
""")
                return
        except Exception:
            pass  # Continue if status check fails
        
        # Auto-register user if not already registered
        if not team.members or user.id not in team.members:
            db_manager.add_team_member(session.id, chat.id, user.id)
            await update.message.reply_text(f"""
🎯 Welcome to the quest, {user.first_name}!

You're now participating in this group quest.
Answer challenges directly in this chat!
""")
        
        # Get current stage for the session
        event_version = db_manager.get_event_version(session.event_version_id)
        stages = event_version.snapshot_data['stages']
        
        if team.current_stage_index >= len(stages):
            await update.message.reply_text(f"""
🎉 Quest Complete!

Congratulations! This quest has been completed.
Check `/leaderboard` to see final results!
""")
            return
        
        # Get current stage (0-indexed) - use team's current stage index
        current_stage = stages[team.current_stage_index]
        
        # Validate answer
        correct_answers = current_stage.get('correct_answers', [])
        is_correct = any(
            text.lower().strip() == answer.lower().strip() 
            for answer in correct_answers
        )
        
        # Get timer status for advanced scoring
        timer_status = db_manager.get_stage_timer_status(team.id, team.current_stage_index)
        
        # Check if time limit expired
        if timer_status.get('expired', False):
            await update.message.reply_text(f"""
⏰ Time's Up!

{team.name}, time has expired for this stage.

💡 Stage: {current_stage['title']}
⏱️ Time Limit: {timer_status.get('time_limit_minutes', 0)} minutes

Moving to next stage...
""")
            
            # Auto-advance to next stage
            db_manager.advance_team_stage(team.id)
            
            # Send next stage if available
            team = db_manager.get_team(team.id)
            event_version = db_manager.get_event_version(session.event_version_id)
            stages = event_version.snapshot_data['stages']
            
            if team.current_stage_index <= len(stages):
                next_stage = stages[team.current_stage_index - 1]
                from handlers.command_handlers import send_stage_to_team
                await send_stage_to_team(context.bot, session, team, next_stage)
            
            return
        
        # Simple scoring - just base points
        base_points = current_stage.get('base_points', 0)
        points_awarded = 0
        scoring_details = {'final_score': 0, 'speed_bonus': 0, 'streak_bonus': 0, 'hint_penalty': 0}
        
        if is_correct:
            points_awarded = base_points
            scoring_details = {'final_score': base_points, 'speed_bonus': 0, 'streak_bonus': 0, 'hint_penalty': 0}
        
        # Record attempt
        attempt = db_manager.record_team_attempt(
            team.id, 
            team.current_stage_index, 
            text, 
            is_correct, 
            points_awarded
        )
        
        if is_correct:
            # Advance team to next stage
            db_manager.advance_team_stage(team.id)
            
            # Refresh team data
            team = db_manager.get_team(team.id)
            
            # Check if all teams in session have completed the quest
            if team.current_stage_index >= len(stages):
                # This team completed - check if session should be marked as completed
                all_teams = db_manager.get_teams(session.id)
                all_completed = all(t.status == 'completed' for t in all_teams)
                
                if all_completed:
                    # Mark session as completed
                    db_manager.update_session_status(session.id, 'completed')
            
            if team.current_stage_index >= len(stages):
                # Team completed the quest - get final performance stats
                performance_stats = db_manager.get_team_performance_stats(team.id)
                
                await update.message.reply_text(f"""
🎉 {team.name} - QUEST COMPLETED!

🏆 Fantastic work {user.first_name}!
Your team has successfully completed all {len(stages)} stages!

📊 Final Performance:
• Total Score: {team.total_score} points
• Accuracy: {performance_stats.get('accuracy_rate', 0):.1%}
• Best Time: {performance_stats.get('best_time', 0):.1f} min
• Hints Used: {performance_stats.get('total_hints_used', 0)}
• Final Streak: {performance_stats.get('current_streak', 0)} ✅

🎖️ Achievements:
• Quest Completed ✅

🥇 Check the leaderboard to see your final ranking!
""")
            else:
                next_stage = stages[team.current_stage_index - 1]
                
                # Simple scoring message
                scoring_message = f"""
✅ Correct Answer!

{team.name}, you've solved Stage {team.current_stage_index + 1}: {current_stage['title']}

📊 Points earned: {points_awarded} points
🏆 Total Score: {team.total_score} points

Stage Progress: {team.current_stage_index + 1}/{len(stages)} completed

🚀 Next Challenge Coming Up...
"""
                
                await update.message.reply_text(scoring_message)
                
                # Send next stage
                from handlers.command_handlers import send_stage_to_team
                await send_stage_to_team(context.bot, session, team, next_stage)
        else:
            await update.message.reply_text(f"""
❌ Not quite right, {user.first_name}...

{team.name}, that's not the answer we're looking for.

💡 Stage: {current_stage['title']}
🎯 Try again! You have unlimited attempts.

Need help? Click the hint button or type `hint`.
""")
    
    except Exception as e:
        logger.error(f"Error handling quest answer: {e}")
        await update.message.reply_text("""
❌ Error Processing Answer

There was a problem checking your answer. Please try again.
""")

# ============================================================================
# PHASE 3: TEAM MANAGEMENT HELPERS
# ============================================================================

async def handle_player_command(update: Update, context: ContextTypes.DEFAULT_TYPE, command: str) -> None:
    """Handle player commands like hint, progress, leaderboard."""
    await update.message.reply_text(f"""
🔧 Command: {command}

This feature is being redesigned for individual players.
Coming soon in the updated system!

Available now:
• `/join` - Register as player
• Answer challenges directly in chat
""")

async def handle_team_join(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    """Handle team join requests."""
    chat = update.effective_chat
    user = update.effective_user
    
    # Extract team name from "join team TeamName"
    parts = text.split(' ', 2)
    if len(parts) < 3:
        await update.message.reply_text("""
❌ Invalid Format

Use: `join team [TeamName]`
Example: `join team Explorers`
""")
        return
    
    team_name = parts[2].strip()
    if not team_name:
        await update.message.reply_text("❌ Team name cannot be empty")
        return
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Check if there's an active session
        session = db_manager.get_active_session_for_chat(chat.id)
        if not session:
            await update.message.reply_text("""
❌ No Active Session

There's no quest session running in this chat.
An admin needs to start one with `/session_start event:<id>`.
""")
            return
        
        # Check if user is already in a team
        existing_team = db_manager.get_user_team(session.id, user.id)
        if existing_team:
            await update.message.reply_text(f"""
❌ Already in Team

{user.first_name}, you're already a member of {existing_team.name}.
You can only be in one team per session.
""")
            return
        
        # Try to find existing team
        teams = db_manager.get_teams(session.id)
        target_team = None
        
        for team in teams:
            if team.name.lower() == team_name.lower():
                target_team = team
                break
        
        if target_team:
            # Join existing team
            success = db_manager.join_team(target_team.id, user.id)
            if success:
                await update.message.reply_text(f"""
✅ Joined Team "{target_team.name}"

Welcome {user.first_name}! You're now part of {target_team.name}.

📊 Team Status:
• Current Stage: {target_team.current_stage_index}
• Score: {target_team.total_score} points
• Members: {len(target_team.members) if target_team.members else 1} players

🎮 Ready to continue the quest!
""")
            else:
                await update.message.reply_text("❌ Could not join team. Please try again.")
        else:
            # Create new team
            try:
                new_team = db_manager.create_team(session.id, chat.id, team_name)
                
                # Add creator to team members
                db_manager.join_team(new_team.id, user.id)
                
                await update.message.reply_text(f"""
🎉 Team "{team_name}" Created!

Congratulations {user.first_name}! You've created and joined {team_name}.

📊 Team Details:
• Captain: {user.first_name}
• Status: Ready to start
• Stage: Waiting for first challenge

👥 Other players can join with:
`join team {team_name}`

🚀 Your adventure begins now!
""")
                
                # Send first stage to the new team
                event_version = db_manager.get_event_version(session.event_version_id)
                stages = event_version.snapshot_data['stages']
                
                if stages:
                    from handlers.command_handlers import send_stage_to_team
                    await send_stage_to_team(context.bot, session, new_team, stages[0])
                
            except ValueError as e:
                await update.message.reply_text(f"❌ {str(e)}")
    
    except Exception as e:
        logger.error(f"Error handling team join: {e}")
        await update.message.reply_text("❌ Error joining team. Please try again.")

async def handle_team_command(update: Update, context: ContextTypes.DEFAULT_TYPE, command: str) -> None:
    """Handle team-specific commands like hint, progress, leaderboard."""
    chat = update.effective_chat
    user = update.effective_user
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        session = db_manager.get_active_session_for_chat(chat.id)
        if not session:
            return
        
        team = db_manager.get_user_team(session.id, user.id)
        if not team:
            await update.message.reply_text(f"""
❌ Join a Team First

{user.first_name}, you need to join a team to use this command.
Type: `join team [TeamName]`
""")
            return
        
        if command == 'hint':
            await handle_hint_request(update, context, session, team)
        elif command == 'progress':
            await handle_progress_request(update, context, session, team)
        elif command == 'leaderboard':
            await handle_leaderboard_request(update, context, session)
            
    except Exception as e:
        logger.error(f"Error handling team command: {e}")

async def handle_hint_request(update: Update, context: ContextTypes.DEFAULT_TYPE, session, team) -> None:
    """Handle hint requests from teams."""
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Get current stage and timer status
        event_version = db_manager.get_event_version(session.event_version_id)
        stages = event_version.snapshot_data['stages']
        current_stage = stages[team.current_stage_index - 1]
        
        timer_status = db_manager.get_stage_timer_status(team.id, team.current_stage_index)
        hints_used = timer_status.get('hints_used', 0)
        
        # Check if hints are available
        stage_hints = current_stage.get('hints', [])
        if not stage_hints:
            await update.message.reply_text(f"""
💡 No Hints Available

{team.name}, this stage doesn't have any hints configured.

💪 You've got this! Try analyzing the narrative and location details more carefully.
""")
            return
        
        # Check hint schedule/delay
        elapsed_minutes = timer_status.get('elapsed_minutes', 0)
        hint_delay = current_stage.get('hint_delay_minutes', 5)  # Default 5 min delay
        
        if elapsed_minutes < hint_delay:
            remaining_time = hint_delay - elapsed_minutes
            await update.message.reply_text(f"""
💡 Hint Not Ready Yet

{team.name}, hints will be available in {remaining_time:.1f} minutes.

⏰ Strategy: Use this time to think through the challenge. Early hints aren't always needed!

Current Status:
• Stage: {current_stage['title']}
• Time Elapsed: {elapsed_minutes:.1f} minutes
• Hint Available: {hint_delay} minutes
""")
            return
        
        # Check if all hints have been used
        if hints_used >= len(stage_hints):
            await update.message.reply_text(f"""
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
        hint_result = db_manager.use_hint(team.id, team.current_stage_index, hints_used)
        
        if hint_result['success']:
            total_hints_used = hint_result['hints_used']
            
            await update.message.reply_text(f"""
💡 Hint #{total_hints_used} for {team.name}

🔍 Stage {team.current_stage_index}: {current_stage['title']}

💭 Hint: {hint_text}

📊 Hint Impact:
• Cost: -{hint_penalty} points when you answer correctly
• Hints Used: {total_hints_used}/{len(stage_hints)}
• Remaining: {len(stage_hints) - total_hints_used} hints

💪 You're getting closer! Use this clue wisely.
""")
        else:
            await update.message.reply_text(f"""
💡 Hint Error

{team.name}, there was a problem providing the hint. Please try again.
""")
            
    except Exception as e:
        logger.error(f"Error handling hint request: {e}")
        await update.message.reply_text(f"""
💡 Hint for {team.name}

🔍 Stage {team.current_stage_index} Hint:
Look carefully at the details mentioned in the narrative. The answer is usually something visible or clearly marked at the location.

💰 Basic hint (Advanced hint system temporarily unavailable)
""")

async def handle_progress_request(update: Update, context: ContextTypes.DEFAULT_TYPE, session, team) -> None:
    """Handle progress requests from teams."""
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        event_version = db_manager.get_event_version(session.event_version_id)
        total_stages = len(event_version.snapshot_data['stages'])
        
        # Get performance statistics
        performance_stats = db_manager.get_team_performance_stats(team.id)
        
        # Get current stage timer if active
        timer_status = db_manager.get_stage_timer_status(team.id, team.current_stage_index)
        
        progress_message = f"""
📊 {team.name} Progress Report

🎯 Current Status:
• Stage: {team.current_stage_index}/{total_stages}
• Score: {team.total_score} points
• Status: {team.status.title()}
"""

        # Add timer info if active
        if timer_status.get('active'):
            elapsed = timer_status.get('elapsed_minutes', 0)
            progress_message += f"• Current Stage Time: {elapsed:.1f} minutes\n"
            
            if timer_status.get('time_limit_minutes'):
                remaining = timer_status.get('remaining_minutes', 0)
                progress_message += f"• Time Remaining: {remaining:.1f} minutes ⏰\n"

        progress_message += f"""
📈 Performance Metrics:
• Accuracy: {performance_stats.get('accuracy_rate', 0):.1%}
• Current Streak: {performance_stats.get('current_streak', 0)} ✅
• Total Attempts: {performance_stats.get('total_attempts', 0)}
• Hints Used: {performance_stats.get('total_hints_used', 0)} 💡
"""

        if performance_stats.get('average_time_per_stage', 0) > 0:
            progress_message += f"• Avg Time/Stage: {performance_stats['average_time_per_stage']:.1f} min\n"
        if performance_stats.get('best_time', 0) > 0:
            progress_message += f"• Best Stage Time: {performance_stats['best_time']:.1f} min ⚡\n"

        progress_message += f"""
👥 Team Info:
• Members: {len(team.members) if team.members else 1} players
• Remaining Stages: {total_stages - team.current_stage_index + 1}

🎖️ Performance Rating:
"""

        # Calculate performance rating
        accuracy = performance_stats.get('accuracy_rate', 0)
        streak = performance_stats.get('current_streak', 0)
        hints_ratio = performance_stats.get('total_hints_used', 0) / max(performance_stats.get('correct_attempts', 1), 1)

        if accuracy >= 0.9 and streak >= 3:
            rating = "🔥 Legendary - Unstoppable!"
        elif accuracy >= 0.8 and streak >= 2:
            rating = "🌟 Excellent - Great performance!"
        elif accuracy >= 0.7:
            rating = "👍 Good - Solid progress!"
        elif accuracy >= 0.5:
            rating = "📈 Improving - Building momentum!"
        else:
            rating = "🎯 Learning - Every attempt counts!"

        progress_message += f"• {rating}\n"

        # Add motivational message based on status
        if team.current_stage_index == total_stages:
            progress_message += "\n🏁 Final stage! You're almost there!"
        elif team.current_stage_index > total_stages * 0.75:
            progress_message += "\n🎯 Final stretch! Keep up the momentum!"
        elif streak >= 3:
            progress_message += "\n🔥 On fire! Amazing streak!"
        else:
            progress_message += "\n💪 Keep going! You've got this!"

        await update.message.reply_text(progress_message)
        
    except Exception as e:
        logger.error(f"Error showing progress: {e}")
        # Fallback to basic progress
        await update.message.reply_text(f"""
📊 {team.name} Progress Report

🎯 Current Status:
• Stage: {team.current_stage_index}/{total_stages}
• Score: {team.total_score} points
• Status: {team.status.title()}

👥 Team Members: {len(team.members) if team.members else 1} players
""")

async def handle_leaderboard_request(update: Update, context: ContextTypes.DEFAULT_TYPE, session) -> None:
    """Handle leaderboard requests."""
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        teams = db_manager.get_teams(session.id)
        
        # Sort teams by score (descending)
        teams.sort(key=lambda t: t.total_score, reverse=True)
        
        leaderboard_text = f"""
🏆 Session Leaderboard

"""
        
        for i, team in enumerate(teams[:10], 1):  # Top 10 teams
            emoji = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            status_emoji = "✅" if team.status == 'completed' else "🎯"
            
            leaderboard_text += f"""
{emoji} {team.name} {status_emoji}
   Score: {team.total_score} pts • Stage: {team.current_stage_index}

"""
        
        if not teams:
            leaderboard_text += "No teams have joined yet!"
        
        await update.message.reply_text(leaderboard_text)
        
    except Exception as e:
        logger.error(f"Error showing leaderboard: {e}")

async def handle_event_editing_step(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    """Handle steps in event editing workflow."""
    user_data = context.user_data
    step = user_data.get('edit_step')
    event_id = user_data.get('edit_event_id')
    
    if not event_id:
        # Clear editing state if event_id is missing
        user_data.pop('editing_event', None)
        await update.message.reply_text("❌ Event editing session expired. Please try again.")
        return
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        if step == 'title':
            # Handle title update
            if text.lower() == 'skip':
                # Skip title update, move to description
                user_data['edit_step'] = 'description'
                
                event = db_manager.get_event(event_id)
                await update.message.reply_text(f"""
📝 Title unchanged

Current Description: "{event.description}"

Step 2/2: New Description
Please enter the new description for your event:
(Send 'skip' to keep current description)
""")
                return
            
            # Store new title and move to description
            user_data['new_title'] = text
            user_data['edit_step'] = 'description'
            
            event = db_manager.get_event(event_id)
            await update.message.reply_text(f"""
✅ New title saved: {text}

Current Description: "{event.description}"

Step 2/2: New Description
Please enter the new description for your event:
(Send 'skip' to keep current description)
""")
            
        elif step == 'description':
            # Handle description update and complete editing
            new_title = user_data.get('new_title')
            new_description = text if text.lower() != 'skip' else None
            
            # Update the event
            success = db_manager.update_event(
                event_id, 
                title=new_title, 
                description=new_description
            )
            
            if success:
                # Get updated event
                event = db_manager.get_event(event_id)
                
                success_message = f"""
✅ Event Updated Successfully!

📝 Event #{event_id}: {event.title}

📋 Updated Details:
• Title: {event.title}
• Description: {event.description}
• Last Modified: {event.updated_at.strftime('%Y-%m-%d %H:%M')}

✨ Changes applied successfully!
"""
                
                # Clear editing state
                user_data.pop('editing_event', None)
                user_data.pop('edit_event_id', None)
                user_data.pop('edit_step', None)
                user_data.pop('new_title', None)
                
                await update.message.reply_text(success_message)
                
                # Offer next actions
                from telegram import InlineKeyboardButton, InlineKeyboardMarkup
                keyboard = [
                    [InlineKeyboardButton("✏️ Edit More", callback_data=f'event_edit_{event_id}')],
                    [InlineKeyboardButton("🏗️ Manage Stages", callback_data=f'event_stages_{event_id}')],
                    [InlineKeyboardButton("📋 My Events", callback_data='list_events')]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await update.message.reply_text("What would you like to do next?", reply_markup=reply_markup)
                
            else:
                await update.message.reply_text("""
❌ Failed to update event

The event might be published (published events cannot be edited) or there was a database error.

Please try again or contact support.
""")
                
                # Clear editing state
                user_data.pop('editing_event', None)
                user_data.pop('edit_event_id', None)
                user_data.pop('edit_step', None)
                user_data.pop('new_title', None)
        
        else:
            # Unknown step, clear state
            user_data.pop('editing_event', None)
            await update.message.reply_text("❌ Unknown editing step. Please try again.")
            
    except Exception as e:
        logger.error(f"Error in event editing: {e}")
        await update.message.reply_text(f"❌ Error updating event: {str(e)}")
        
        # Clear editing state on error
        user_data.pop('editing_event', None)
        user_data.pop('edit_event_id', None)
        user_data.pop('edit_step', None)
        user_data.pop('new_title', None)

async def handle_photo_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle photo messages for stage image attachment."""
    user_data = context.user_data
    
    # Debug logging
    logger.info(f"📸 Photo message received from user {update.effective_user.id} in {update.effective_chat.type}")
    logger.info(f"🔍 User data: creating_stage={user_data.get('creating_stage')}, stage_step={user_data.get('stage_step')}")
    
    # Check if user is creating a stage and in the image step
    if user_data.get('creating_stage') and user_data.get('stage_step') == 'image':
        await handle_stage_image_upload(update, context)
        return
    
    # Check if user is editing a stage and expecting an image
    if user_data.get('editing_stage_image'):
        await handle_stage_image_edit(update, context)
        return
    
    # Default response for unhandled photos
    await update.message.reply_text(
        "📸 I received your photo, but I'm not sure what to do with it.\n"
        "💡 Photos can be attached during stage creation or editing."
    )

async def handle_stage_image_upload(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle image upload during stage creation."""
    user_data = context.user_data
    
    try:
        # Check admin access
        from handlers.command_handlers import check_admin_access
        if not await check_admin_access(update):
            await update.message.reply_text("❌ Only admins can upload stage images.")
            return
        
        photo = update.message.photo[-1]  # Get highest resolution
        
        # Validate file size (20MB Telegram limit)
        if photo.file_size and photo.file_size > 20 * 1024 * 1024:
            await update.message.reply_text(
                "❌ Image too large!\n\n"
                "Maximum file size is 20MB.\n"
                "Please compress your image and try again."
            )
            return
        
        # Get file from Telegram
        file = await context.bot.get_file(photo.file_id)
        
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        stage_id = user_data.get('stage_event_id', 'temp')
        original_extension = file.file_path.split('.')[-1] if file.file_path else 'jpg'
        filename = f"stage_{stage_id}_{timestamp}.{original_extension}"
        
        # Create full path
        upload_dir = Path("uploads/stage_images")
        upload_dir.mkdir(parents=True, exist_ok=True)
        file_path = upload_dir / filename
        
        # Download file
        await file.download_to_drive(file_path)
        
        # Store image data
        image_data = {
            "file_id": photo.file_id,
            "file_path": str(file_path),
            "file_size": photo.file_size,
            "uploaded_at": datetime.now().isoformat()
        }
        
        # Add caption if provided
        if update.message.caption:
            image_data["caption"] = update.message.caption
        
        user_data['stage_image'] = image_data
        
        # Move to confirmation step
        user_data['stage_step'] = 'confirm'
        
        confirmation_message = f"""
✅ Image uploaded successfully!

📸 Image Details:
• File size: {photo.file_size / 1024:.1f} KB
• Resolution: {photo.width}x{photo.height}
• Stored as: {filename}
"""
        
        if update.message.caption:
            confirmation_message += f"• Caption: {update.message.caption}\n"
        
        confirmation_message += f"""

📋 Stage Summary:
• Title: {user_data.get('stage_title', 'N/A')}
• Location: {user_data.get('stage_narrative', 'N/A')[:50]}{'...' if len(user_data.get('stage_narrative', '')) > 50 else ''}
• Question: {user_data.get('stage_question', 'N/A')[:50]}{'...' if len(user_data.get('stage_question', '')) > 50 else ''}
• Type: {user_data.get('stage_task_type', 'N/A').title()}
• Points: {user_data.get('stage_points', 'N/A')}
• Answers: {len(user_data.get('stage_answers', []))} configured
• Image: ✅ Attached

🎯 Ready to create this stage?

Reply with "yes" to create the stage, or "cancel" to start over.
"""
        
        await update.message.reply_text(confirmation_message)
        
    except Exception as e:
        logger.error(f"Error uploading stage image: {e}")
        await update.message.reply_text(
            f"❌ Error uploading image: {str(e)}\n\n"
            "Please try again or type 'skip' to continue without an image."
        )

async def handle_stage_image_edit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle image replacement during stage editing."""
    user_data = context.user_data
    
    try:
        # Check admin access
        from handlers.command_handlers import check_admin_access
        if not await check_admin_access(update):
            await update.message.reply_text("❌ Only admins can edit stage images.")
            return
        
        photo = update.message.photo[-1]  # Get highest resolution
        
        # Validate file size
        if photo.file_size and photo.file_size > 20 * 1024 * 1024:
            await update.message.reply_text(
                "❌ Image too large!\n\n"
                "Maximum file size is 20MB.\n"
                "Please compress your image and try again."
            )
            return
        
        # Get file from Telegram
        file = await context.bot.get_file(photo.file_id)
        
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        stage_id = user_data.get('edit_stage_id', 'edit')
        original_extension = file.file_path.split('.')[-1] if file.file_path else 'jpg'
        filename = f"stage_{stage_id}_{timestamp}.{original_extension}"
        
        # Create full path
        upload_dir = Path("uploads/stage_images")
        upload_dir.mkdir(parents=True, exist_ok=True)
        file_path = upload_dir / filename
        
        # Download file
        await file.download_to_drive(file_path)
        
        # Delete old image if exists
        old_image_path = user_data.get('old_image_path')
        if old_image_path and Path(old_image_path).exists():
            try:
                Path(old_image_path).unlink()
                logger.info(f"Deleted old image: {old_image_path}")
            except Exception as e:
                logger.warning(f"Could not delete old image {old_image_path}: {e}")
        
        # Update stage with new image
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        image_data = {
            "images": [{
                "file_id": photo.file_id,
                "file_path": str(file_path),
                "file_size": photo.file_size,
                "uploaded_at": datetime.now().isoformat()
            }]
        }
        
        if update.message.caption:
            image_data["images"][0]["caption"] = update.message.caption
        
        # Update stage in database
        db_manager.update_stage_materials(stage_id, image_data)
        
        # Clear editing state
        user_data.pop('editing_stage_image', None)
        user_data.pop('edit_stage_id', None)
        user_data.pop('old_image_path', None)
        
        await update.message.reply_text(f"""
✅ Stage image updated successfully!

📸 New Image Details:
• File size: {photo.file_size / 1024:.1f} KB
• Resolution: {photo.width}x{photo.height}
• Stage: #{stage_id}

The new image will be shown to teams when they reach this stage.
""")
        
    except Exception as e:
        logger.error(f"Error updating stage image: {e}")
        await update.message.reply_text(
            f"❌ Error updating image: {str(e)}\n\n"
            "Please try again."
        )

# ============================================================================
# IMPORT/EXPORT MESSAGE HANDLERS
# ============================================================================

async def handle_import_text_step(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    """Handle text input during import process."""
    user_data = context.user_data
    
    if text.lower() in ['cancel', 'abort', '/cancel']:
        # Cancel import
        user_data.pop('importing_quest', None)
        user_data.pop('import_data', None)
        
        await update.message.reply_text("❌ Quest import cancelled.")
        return

async def handle_document_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle document uploads for quest import."""
    user_data = context.user_data
    
    # Check if user is in import mode
    if not user_data.get('importing_quest'):
        await update.message.reply_text("""
📎 Document Received

I received your document, but I'm not in import mode.

To import a quest:
1. Use `/import_quest` to start import process
2. Send your JSON file when prompted

Note: Only JSON files exported from VilniusQuests bot are supported.
""")
        return
    
    document = update.message.document
    
    # Validate file type
    if not document.file_name.lower().endswith('.json'):
        await update.message.reply_text("""
❌ Invalid File Type

Only JSON files are supported for quest import.

Expected:
• File extension: `.json`
• Exported from VilniusQuests bot

Please send a valid JSON file or use /cancel to abort.
""")
        return
    
    # Check file size (20MB limit)
    max_size = 20 * 1024 * 1024  # 20MB
    if document.file_size > max_size:
        await update.message.reply_text(f"""
❌ File Too Large

Your file is {document.file_size / (1024*1024):.1f}MB, but the maximum allowed size is 20MB.

Please compress your quest or contact support for large imports.
""")
        return
    
    try:
        await update.message.reply_text(f"""
📥 Processing Import File

File: {document.file_name}
Size: {document.file_size / 1024:.1f} KB

Downloading and validating...
""")
        
        # Download the file
        file = await context.bot.get_file(document.file_id)
        
        # Create temporary directory
        import os
        import json
        import tempfile
        
        temp_dir = "temp/imports"
        os.makedirs(temp_dir, exist_ok=True)
        
        # Generate unique filename
        import uuid
        temp_filename = f"import_{uuid.uuid4().hex[:8]}_{document.file_name}"
        temp_path = os.path.join(temp_dir, temp_filename)
        
        # Download file
        await file.download_to_drive(temp_path)
        
        # Parse JSON
        with open(temp_path, 'r', encoding='utf-8') as f:
            import_data = json.load(f)
        
        # Validate the data
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        try:
            db_manager._validate_import_data(import_data)
        except ValueError as ve:
            await update.message.reply_text(f"""
❌ Invalid Quest File

The JSON file is not valid for import:
Error: {str(ve)}

Please ensure:
• File was exported from VilniusQuests bot
• File is not corrupted or modified
• All required fields are present

Use /cancel to abort or send a valid file.
""")
            # Clean up
            try:
                os.remove(temp_path)
            except:
                pass
            return
        
        # Store import data for preview
        user_data['import_data'] = import_data
        user_data['import_file_path'] = temp_path
        
        # Show import preview
        await show_import_preview(update, context, import_data)
        
    except json.JSONDecodeError as e:
        await update.message.reply_text(f"""
❌ Invalid JSON File

The file contains invalid JSON data:
Error: {str(e)}

Please ensure:
• File is a valid JSON document
• File was exported from VilniusQuests bot
• File is not corrupted

Use /cancel to abort or send a valid file.
""")
        
        # Clean up
        try:
            if 'temp_path' in locals():
                os.remove(temp_path)
        except:
            pass
            
    except Exception as e:
        await update.message.reply_text(f"""
❌ Import Error

There was an error processing your file:
Error: {str(e)}

Please try again or contact support.
""")
        
        # Clean up
        try:
            if 'temp_path' in locals():
                os.remove(temp_path)
        except:
            pass

async def show_import_preview(update: Update, context: ContextTypes.DEFAULT_TYPE, import_data: dict) -> None:
    """Show import preview and confirmation options."""
    metadata = import_data["metadata"]
    event_data = import_data["event"]
    stages_data = import_data["stages"]
    
    # Calculate total points
    total_points = sum(stage.get("base_points", 0) for stage in stages_data)
    
    # Format export date
    exported_at = metadata.get("exported_at", "Unknown")
    try:
        from datetime import datetime
        export_date = datetime.fromisoformat(exported_at.replace('Z', '+00:00'))
        formatted_date = export_date.strftime("%Y-%m-%d %H:%M:%S")
    except:
        formatted_date = exported_at
    
    preview_message = f"""
📋 Quest Import Preview

📖 Quest Details:
• Title: {event_data["title"]}
• Description: {event_data["description"][:100]}{"..." if len(event_data["description"]) > 100 else ""}
• Mode: {event_data["mode"].title()}
• Stages: {len(stages_data)} configured
• Total Points: {total_points}

📦 Export Info:
• Exported: {formatted_date}
• Version: {metadata.get("export_version", "Unknown")}
• Original ID: #{metadata.get("original_event_id", "Unknown")}

🎯 Stage Summary:
{chr(10).join([f"  {i+1}. {stage['title']} ({stage.get('base_points', 0)} pts)" for i, stage in enumerate(stages_data[:5])])}
{"  ..." if len(stages_data) > 5 else ""}

⚠️ Import Options:
"""
    
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    keyboard = [
        [InlineKeyboardButton("✅ Import as New Quest", callback_data='confirm_import_new')],
        [InlineKeyboardButton("📋 View Full Details", callback_data='view_import_details')],
        [InlineKeyboardButton("❌ Cancel Import", callback_data='cancel_import')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(preview_message, reply_markup=reply_markup)

# ============================================================================
# VOTING MESSAGE HANDLERS
# ============================================================================

async def handle_voting_text(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    """Handle text-based voting messages."""
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    # Check for voting keywords
    text_lower = text.lower().strip()
    voting_keywords = {
        'participate': ['i want to play', 'want to play', 'count me in', 'i\'m in', 'im in', 'participate', 'join', 'play'],
        'skip': ['skip', 'skip this quest', 'not interested', 'pass', 'i don\'t want to play', 'dont want to play']
    }
    
    vote_type = None
    for vtype, keywords in voting_keywords.items():
        if any(keyword in text_lower for keyword in keywords):
            vote_type = vtype
            break
    
    if not vote_type:
        return  # Not a voting message
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Check if there's an active voting session
        session = db_manager.get_session_by_chat(chat_id)
        if not session or session.status != 'voting':
            return  # No active voting
        
        # Check if user is admin (admins can't vote)
        try:
            chat_member = await context.bot.get_chat_member(chat_id, user_id)
            if chat_member.status in ['administrator', 'creator']:
                return  # Admins don't participate
        except Exception:
            pass
        
        # Add vote
        db_manager.add_vote(session.id, user_id, vote_type, 'text')
        
        # Get vote stats
        stats = db_manager.get_vote_stats(session.id)
        
        # Reply with confirmation
        if vote_type == 'participate':
            await update.message.reply_text(
                f"✅ Your vote to participate has been recorded! ({stats['participate']} total players ready)"
            )
        else:
            await update.message.reply_text(
                f"✅ Your vote to skip has been recorded! ({stats['skip']} skipping)"
            )
        
        logger.info(f"User {user_id} voted '{vote_type}' via text in session {session.id}")
        
    except Exception as e:
        logger.error(f"Error handling text voting: {e}")

async def handle_sticker_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle sticker messages for voting."""
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    # Only process stickers in group chats
    if update.effective_chat.type == 'private':
        return
    
    sticker = update.message.sticker
    if not sticker:
        return
    
    # Map common sticker emojis to vote types
    sticker_emoji = sticker.emoji
    vote_mapping = {
        '👍': 'participate',
        '✅': 'participate', 
        '🎮': 'participate',
        '🙋': 'participate',
        '🎯': 'participate',
        '👎': 'skip',
        '❌': 'skip',
        '🚫': 'skip',
        '🙅': 'skip'
    }
    
    vote_type = vote_mapping.get(sticker_emoji)
    if not vote_type:
        return  # Not a voting sticker
    
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # Check if there's an active voting session
        session = db_manager.get_session_by_chat(chat_id)
        if not session or session.status != 'voting':
            return  # No active voting
        
        # Check if user is admin (admins can't vote)
        try:
            chat_member = await context.bot.get_chat_member(chat_id, user_id)
            if chat_member.status in ['administrator', 'creator']:
                return  # Admins don't participate
        except Exception:
            pass
        
        # Add vote
        db_manager.add_vote(session.id, user_id, vote_type, 'sticker')
        
        # Get vote stats
        stats = db_manager.get_vote_stats(session.id)
        
        # React to the sticker with a confirmation emoji
        try:
            if vote_type == 'participate':
                await update.message.react('✅')
            else:
                await update.message.react('❌')
        except Exception:
            # Fallback: send text reply if reaction fails
            if vote_type == 'participate':
                await update.message.reply_text(f"✅ Vote recorded! ({stats['participate']} ready)")
            else:
                await update.message.reply_text(f"❌ Vote recorded! ({stats['skip']} skipping)")
        
        logger.info(f"User {user_id} voted '{vote_type}' via {sticker_emoji} sticker in session {session.id}")
        
    except Exception as e:
        logger.error(f"Error handling sticker voting: {e}")

# ============================================================================
# BUG REPORT HANDLERS
# ============================================================================

async def handle_bug_report_step(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    """Handle bug report description input."""
    user_data = context.user_data
    user = update.effective_user
    chat = update.effective_chat
    
    # Check for cancellation
    if text.lower() in ['/cancel', 'cancel', 'abort']:
        user_data.pop('reporting_bug', None)
        user_data.pop('bug_report_chat_type', None)
        await update.message.reply_text("❌ Bug report cancelled.")
        return
    
    try:
        # Collect bug report information
        report_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        chat_type = user_data.get('bug_report_chat_type', chat.type)
        
        # Build bug report message
        bug_report = f"""
🐛 NEW BUG REPORT
━━━━━━━━━━━━━━━━━━━━━━━
📅 Time: {report_time}
👤 User: {user.first_name} {user.last_name or ''} (@{user.username or 'no_username'})
🆔 User ID: {user.id}
💬 Chat Type: {chat_type}
🔢 Chat ID: {chat.id}

📝 Description:
{text}

━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        # Collect recent logs
        log_content = await collect_recent_logs()
        
        # Save bug report to file
        bug_report_dir = Path("logs/bug_reports")
        bug_report_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp_filename = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = bug_report_dir / f"bug_report_{user.id}_{timestamp_filename}.txt"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(bug_report)
            f.write("\n\n" + "="*50 + "\n")
            f.write("RECENT LOGS (Last 100 lines):\n")
            f.write("="*50 + "\n\n")
            f.write(log_content)
        
        # Clear bug report state
        user_data.pop('reporting_bug', None)
        user_data.pop('bug_report_chat_type', None)
        
        # Send confirmation
        await update.message.reply_text(f"""
✅ Bug Report Submitted!

Thank you for reporting this issue!

📋 Report Details:
• Report ID: {timestamp_filename}
• Logs collected: Last 100 lines
• Saved to: logs/bug_reports/

Your report will be reviewed by the development team. We appreciate your help in making VilniusQuests better!

Need more help? Use /help to see available commands.
""")
        
        logger.info(f"Bug report saved: {report_file}")
        
    except Exception as e:
        logger.error(f"Error processing bug report: {e}")
        await update.message.reply_text(f"""
❌ Error saving bug report: {str(e)}

Please try again or contact support directly.
""")
        # Clear state even on error
        user_data.pop('reporting_bug', None)
        user_data.pop('bug_report_chat_type', None)

async def collect_recent_logs(lines: int = 100) -> str:
    """Collect recent log entries."""
    try:
        # Try to read from logs/app.log
        log_file = Path("logs/app.log")
        
        if not log_file.exists():
            return "No log file found."
        
        # Read last N lines
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            all_lines = f.readlines()
            recent_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
            return ''.join(recent_lines)
    
    except Exception as e:
        logger.error(f"Error reading logs: {e}")
        return f"Error collecting logs: {str(e)}"

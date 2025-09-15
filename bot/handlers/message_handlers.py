"""
Message handlers for text input processing
"""

import logging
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
    
    # Check if this is a quest answer in a group
    if update.effective_chat.type != 'private':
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
✅ **Title saved:** {text}

**Step 2/4: Event Description**
Write a brief description of your quest (what players will experience):
""")
    
    elif step == 'description':
        # Store description and move to mode selection
        user_data['event_description'] = text
        user_data['event_step'] = 'mode'
        
        message = f"""
✅ **Description saved:** {text}

**Step 3/4: Quest Mode**
Choose how answers will be validated:

**Auto** - Automatic text/number checking
**Manual** - Admin approves each answer  
**Mixed** - Some auto, some manual stages

Reply with: auto, manual, or mixed
"""
        
        await update.message.reply_text(message)
    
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
📋 **Step 4/4: Confirm Event Creation**

**Title:** {title}
**Description:** {description}  
**Mode:** {mode.title()}

**✅ Create this event?**
Reply 'yes' to create or 'cancel' to abort.
"""
        
        await update.message.reply_text(summary)
    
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
🎉 **Event Created Successfully!**

**📋 Event Details:**
• **ID:** #{event.id}
• **Title:** {event.title}
• **Mode:** {event.mode.title()}
• **Status:** Draft

**🏗️ Next Steps:**
1. Add stages with `/add_stage {event.id}`
2. Configure tasks and challenges
3. Publish when ready with `/publish_event {event.id}`
4. Create sessions to start playing!

**Quick Actions:**
• Use `/list_events` to see all your events
• Use `/add_stage {event.id}` to add your first stage
"""
        
        # Clear user state
        user_data.clear()
        
        await update.message.reply_text(success_message)
        
    except Exception as e:
        await update.message.reply_text(f"""
❌ **Error Creating Event**

There was a problem saving your event to the database.
**Error:** {str(e)}

Please try again or contact support.
""")
        # Clear user state on error too
        user_data.clear()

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
✅ **Title saved:** {text}

**Step 2/6: Location & Description**
Enter the location and what players should do:
(e.g., "Go to Cathedral Square. Find the monument with three crosses.")
""")
    
    elif step == 'narrative':
        # Store narrative and move to question
        user_data['stage_narrative'] = text
        user_data['stage_step'] = 'question'
        
        await update.message.reply_text(f"""
✅ **Location saved:** {text[:100]}{"..." if len(text) > 100 else ""}

**Step 3/6: Question**
What question should players answer at this location?
(e.g., "What year was this monument erected?", "How many windows are on the front facade?")
""")
    
    elif step == 'question':
        # Store question and move to task type
        user_data['stage_question'] = text
        user_data['stage_step'] = 'task_type'
        
        message = f"""
✅ **Question saved:** {text[:100]}{"..." if len(text) > 100 else ""}

**Step 4/6: Task Type**
How should answers be validated?

**auto** - Automatic text checking
**manual** - Admin reviews each answer
**mixed** - Some auto validation + admin review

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
✅ **Task type saved:** {task_type.title()}

**Step 5/6: Correct Answers**
Enter the correct answers (one per line):
(e.g., for "What year was Uzupis Republic declared?")
1997
nineteen ninety seven
1997 year

**💡 Tips:**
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
✅ **Answers saved:** {len(answers)} accepted answers

**Step 6/6: Scoring**
Enter base points for completing this stage:
(e.g., 50, 100, 75)

**💡 Standard values:**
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
        user_data['stage_step'] = 'confirm'
        
        # Show summary
        title = user_data['stage_title']
        narrative = user_data['stage_narrative']
        task_type = user_data['stage_task_type']
        answers = user_data['stage_answers']
        
        summary = f"""
📋 **Step 6/6: Confirm Stage Creation**

**🏗️ Stage Summary:**
• **Event:** #{event_id}
• **Title:** {title}
• **Type:** {task_type.title()}
• **Points:** {points}
• **Answers:** {len(answers)} configured

**📝 Narrative Preview:**
{narrative[:200]}{"..." if len(narrative) > 200 else ""}

**✅ Create this stage?**
Reply 'yes' to create or 'cancel' to abort.
"""
        
        await update.message.reply_text(summary)
    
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
            base_points=user_data['stage_points']
        )
        
        success_message = f"""
🎉 **Stage Created Successfully!**

**🏗️ Stage Details:**
• **ID:** #{stage.id}
• **Event:** #{event_id}
• **Title:** {stage.title}
• **Order:** #{order_index}
• **Type:** {user_data['stage_task_type'].title()}
• **Points:** {user_data['stage_points']}
• **Answers:** {len(user_data['stage_answers'])} configured

**🚀 Next Steps:**
1. Add more stages with `/add_stage {event_id}`
2. View all stages with `/list_stages {event_id}`
3. Edit this stage with `/edit_stage {event_id} {stage.id}`
4. Publish event when ready with `/publish_event {event_id}`

**Quick Actions:**
• Use `/list_stages {event_id}` to see your progress
• Use `/add_stage {event_id}` to add another stage
"""
        
        # Clear user state
        user_data.clear()
        
        await update.message.reply_text(success_message)
        
    except Exception as e:
        await update.message.reply_text(f"""
❌ **Error Creating Stage**

There was a problem saving your stage to the database.
**Error:** {str(e)}

Please try again or contact support.
""")
        # Clear user state on error too
        user_data.clear()

async def handle_quest_answer(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    """Handle quest answers in group chats."""
    chat = update.effective_chat
    user = update.effective_user
    
    if chat.type == 'private':
        return  # Only handle group messages
    
    # Check if user is banned
    try:
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        ban_status = db_manager.is_user_banned(user.id)
        if ban_status['banned']:
            await update.message.reply_text(f"""
🚫 **Access Denied**

{user.first_name}, you are currently banned from participating.

**Reason:** {ban_status['reason']}
**Contact:** System administrators for appeals
""")
            return
    except Exception:
        pass  # Continue if ban check fails
    
    # Check for team join command
    if text.lower().startswith('join team '):
        await handle_team_join(update, context, text)
        return
    
    # Check for special commands
    if text.lower() in ['hint', 'progress', 'leaderboard']:
        await handle_team_command(update, context, text.lower())
        return
    
    try:
        # Check if this chat has an active session
        from database.db_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        session = db_manager.get_active_session_for_chat(chat.id)
        if not session:
            return  # No active session in this chat
        
        # Check if user is in a team
        team = db_manager.get_user_team(session.id, user.id)
        if not team:
            await update.message.reply_text(f"""
❌ **Join a Team First**

{user.first_name}, you need to join a team to participate!

**How to join:**
• Type: `join team [TeamName]`
• Example: `join team Explorers`

If the team doesn't exist, you'll create it automatically.
""")
            return
        
        # Get current stage for this team
        event_version = db_manager.get_event_version(session.event_version_id)
        stages = event_version.snapshot_data['stages']
        
        if team.current_stage_index > len(stages):
            await update.message.reply_text(f"""
🎉 **{team.name} - Quest Complete!**

Congratulations! Your team has finished all stages.
**Final Score:** {team.total_score} points

Wait for other teams to finish, then check the final leaderboard!
""")
            return
        
        # Get current stage (stages are 1-indexed)
        current_stage = stages[team.current_stage_index - 1]
        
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
⏰ **Time's Up!**

{team.name}, time has expired for this stage.

**💡 Stage:** {current_stage['title']}
**⏱️ Time Limit:** {timer_status.get('time_limit_minutes', 0)} minutes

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
        
        # Calculate advanced scoring
        base_points = current_stage.get('base_points', 0)
        points_awarded = 0
        scoring_details = {}
        
        if is_correct:
            from datetime import datetime
            attempt_time = datetime.utcnow()
            stage_start_time = None
            hint_count = 0
            
            if timer_status.get('active'):
                stage_start_time = timer_status.get('start_time')
                hint_count = timer_status.get('hints_used', 0)
            
            scoring_details = db_manager.calculate_stage_score(
                team.id,
                team.current_stage_index,
                base_points,
                stage_start_time,
                attempt_time,
                hint_count
            )
            
            points_awarded = scoring_details['final_score']
        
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
            
            if team.current_stage_index > len(stages):
                # Team completed the quest - get final performance stats
                performance_stats = db_manager.get_team_performance_stats(team.id)
                
                await update.message.reply_text(f"""
🎉 **{team.name} - QUEST COMPLETED!**

🏆 **Fantastic work {user.first_name}!**
Your team has successfully completed all {len(stages)} stages!

**📊 Final Performance:**
• **Total Score:** {team.total_score} points
• **Accuracy:** {performance_stats.get('accuracy_rate', 0):.1%}
• **Best Time:** {performance_stats.get('best_time', 0):.1f} min
• **Hints Used:** {performance_stats.get('total_hints_used', 0)}
• **Final Streak:** {performance_stats.get('current_streak', 0)} ✅

**🎖️ Achievements:**
• Quest Completed ✅
• Total Attempts: {performance_stats.get('total_attempts', 0)}

🥇 Check the leaderboard to see your final ranking!
""")
            else:
                next_stage = stages[team.current_stage_index - 1]
                
                # Build detailed scoring message
                scoring_message = f"""
✅ **Correct Answer! +{points_awarded} points**

🎯 **Great job {user.first_name}!** {team.name} is advancing!
"""
                
                # Add scoring breakdown if available
                if scoring_details:
                    scoring_message += f"""
**💰 Scoring Breakdown:**
• Base Points: +{scoring_details.get('base_points', 0)}
"""
                    if scoring_details.get('time_bonus', 0) > 0:
                        scoring_message += f"• Speed Bonus: +{scoring_details['time_bonus']} ⚡\n"
                    if scoring_details.get('streak_bonus', 0) > 0:
                        scoring_message += f"• Streak Bonus: +{scoring_details['streak_bonus']} 🔥\n"
                    if scoring_details.get('hint_penalty', 0) > 0:
                        scoring_message += f"• Hint Penalty: -{scoring_details['hint_penalty']} 💡\n"
                
                # Add current status
                if timer_status.get('active'):
                    elapsed = timer_status.get('elapsed_minutes', 0)
                    scoring_message += f"• Time Taken: {elapsed:.1f} minutes\n"
                
                scoring_message += f"""
**📈 Team Status:**
• Current Score: {team.total_score} points
• Stage Progress: {team.current_stage_index - 1}/{len(stages)} completed
• Performance: {'🔥 On Fire!' if scoring_details.get('streak_bonus', 0) > 0 else '🎯 Steady Progress'}

**🚀 Next Challenge Coming Up...**
"""
                
                await update.message.reply_text(scoring_message)
                
                # Send next stage
                from handlers.command_handlers import send_stage_to_team
                await send_stage_to_team(context.bot, session, team, next_stage)
        else:
            await update.message.reply_text(f"""
❌ **Not quite right, {user.first_name}...**

{team.name}, that's not the answer we're looking for.

**💡 Stage:** {current_stage['title']}
**🎯 Try again!** You have unlimited attempts.

Need help? Click the hint button or type `hint`.
""")
    
    except Exception as e:
        logger.error(f"Error handling quest answer: {e}")
        await update.message.reply_text("""
❌ **Error Processing Answer**

There was a problem checking your answer. Please try again.
""")

# ============================================================================
# PHASE 3: TEAM MANAGEMENT HELPERS
# ============================================================================

async def handle_team_join(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    """Handle team join requests."""
    chat = update.effective_chat
    user = update.effective_user
    
    # Extract team name from "join team TeamName"
    parts = text.split(' ', 2)
    if len(parts) < 3:
        await update.message.reply_text("""
❌ **Invalid Format**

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
❌ **No Active Session**

There's no quest session running in this chat.
An admin needs to start one with `/session_start event:<id>`.
""")
            return
        
        # Check if user is already in a team
        existing_team = db_manager.get_user_team(session.id, user.id)
        if existing_team:
            await update.message.reply_text(f"""
❌ **Already in Team**

{user.first_name}, you're already a member of **{existing_team.name}**.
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
✅ **Joined Team "{target_team.name}"**

Welcome {user.first_name}! You're now part of **{target_team.name}**.

**📊 Team Status:**
• **Current Stage:** {target_team.current_stage_index}
• **Score:** {target_team.total_score} points
• **Members:** {len(target_team.members) if target_team.members else 1} players

**🎮 Ready to continue the quest!**
""")
            else:
                await update.message.reply_text("❌ Could not join team. Please try again.")
        else:
            # Create new team
            try:
                new_team = db_manager.create_team(session.id, team_name, user.id)
                
                # Add creator to team members
                db_manager.join_team(new_team.id, user.id)
                
                await update.message.reply_text(f"""
🎉 **Team "{team_name}" Created!**

Congratulations {user.first_name}! You've created and joined **{team_name}**.

**📊 Team Details:**
• **Captain:** {user.first_name}
• **Status:** Ready to start
• **Stage:** Waiting for first challenge

**👥 Other players can join with:**
`join team {team_name}`

**🚀 Your adventure begins now!**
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
❌ **Join a Team First**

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
💡 **No Hints Available**

{team.name}, this stage doesn't have any hints configured.

**💪 You've got this!** Try analyzing the narrative and location details more carefully.
""")
            return
        
        # Check hint schedule/delay
        elapsed_minutes = timer_status.get('elapsed_minutes', 0)
        hint_delay = current_stage.get('hint_delay_minutes', 5)  # Default 5 min delay
        
        if elapsed_minutes < hint_delay:
            remaining_time = hint_delay - elapsed_minutes
            await update.message.reply_text(f"""
💡 **Hint Not Ready Yet**

{team.name}, hints will be available in **{remaining_time:.1f} minutes**.

**⏰ Strategy:** Use this time to think through the challenge. Early hints aren't always needed!

**Current Status:**
• Stage: {current_stage['title']}
• Time Elapsed: {elapsed_minutes:.1f} minutes
• Hint Available: {hint_delay} minutes
""")
            return
        
        # Check if all hints have been used
        if hints_used >= len(stage_hints):
            await update.message.reply_text(f"""
💡 **All Hints Used**

{team.name}, you've used all {len(stage_hints)} available hints for this stage.

**🎯 Current Challenge:** {current_stage['title']}
**💪 Keep trying!** The answer is within reach.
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
💡 **Hint #{total_hints_used} for {team.name}**

🔍 **Stage {team.current_stage_index}:** {current_stage['title']}

**💭 Hint:** {hint_text}

**📊 Hint Impact:**
• **Cost:** -{hint_penalty} points when you answer correctly
• **Hints Used:** {total_hints_used}/{len(stage_hints)}
• **Remaining:** {len(stage_hints) - total_hints_used} hints

**💪 You're getting closer!** Use this clue wisely.
""")
        else:
            await update.message.reply_text(f"""
💡 **Hint Error**

{team.name}, there was a problem providing the hint. Please try again.
""")
            
    except Exception as e:
        logger.error(f"Error handling hint request: {e}")
        await update.message.reply_text(f"""
💡 **Hint for {team.name}**

🔍 **Stage {team.current_stage_index} Hint:**
Look carefully at the details mentioned in the narrative. The answer is usually something visible or clearly marked at the location.

**💰 Basic hint** (Advanced hint system temporarily unavailable)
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
📊 **{team.name} Progress Report**

**🎯 Current Status:**
• **Stage:** {team.current_stage_index}/{total_stages}
• **Score:** {team.total_score} points
• **Status:** {team.status.title()}
"""

        # Add timer info if active
        if timer_status.get('active'):
            elapsed = timer_status.get('elapsed_minutes', 0)
            progress_message += f"• **Current Stage Time:** {elapsed:.1f} minutes\n"
            
            if timer_status.get('time_limit_minutes'):
                remaining = timer_status.get('remaining_minutes', 0)
                progress_message += f"• **Time Remaining:** {remaining:.1f} minutes ⏰\n"

        progress_message += f"""
**📈 Performance Metrics:**
• **Accuracy:** {performance_stats.get('accuracy_rate', 0):.1%}
• **Current Streak:** {performance_stats.get('current_streak', 0)} ✅
• **Total Attempts:** {performance_stats.get('total_attempts', 0)}
• **Hints Used:** {performance_stats.get('total_hints_used', 0)} 💡
"""

        if performance_stats.get('average_time_per_stage', 0) > 0:
            progress_message += f"• **Avg Time/Stage:** {performance_stats['average_time_per_stage']:.1f} min\n"
        if performance_stats.get('best_time', 0) > 0:
            progress_message += f"• **Best Stage Time:** {performance_stats['best_time']:.1f} min ⚡\n"

        progress_message += f"""
**👥 Team Info:**
• **Members:** {len(team.members) if team.members else 1} players
• **Remaining Stages:** {total_stages - team.current_stage_index + 1}

**🎖️ Performance Rating:**
"""

        # Calculate performance rating
        accuracy = performance_stats.get('accuracy_rate', 0)
        streak = performance_stats.get('current_streak', 0)
        hints_ratio = performance_stats.get('total_hints_used', 0) / max(performance_stats.get('correct_attempts', 1), 1)

        if accuracy >= 0.9 and streak >= 3:
            rating = "🔥 **Legendary** - Unstoppable!"
        elif accuracy >= 0.8 and streak >= 2:
            rating = "🌟 **Excellent** - Great performance!"
        elif accuracy >= 0.7:
            rating = "👍 **Good** - Solid progress!"
        elif accuracy >= 0.5:
            rating = "📈 **Improving** - Building momentum!"
        else:
            rating = "🎯 **Learning** - Every attempt counts!"

        progress_message += f"• {rating}\n"

        # Add motivational message based on status
        if team.current_stage_index == total_stages:
            progress_message += "\n🏁 **Final stage!** You're almost there!"
        elif team.current_stage_index > total_stages * 0.75:
            progress_message += "\n🎯 **Final stretch!** Keep up the momentum!"
        elif streak >= 3:
            progress_message += "\n🔥 **On fire!** Amazing streak!"
        else:
            progress_message += "\n💪 **Keep going!** You've got this!"

        await update.message.reply_text(progress_message)
        
    except Exception as e:
        logger.error(f"Error showing progress: {e}")
        # Fallback to basic progress
        await update.message.reply_text(f"""
📊 **{team.name} Progress Report**

**🎯 Current Status:**
• **Stage:** {team.current_stage_index}/{total_stages}
• **Score:** {team.total_score} points
• **Status:** {team.status.title()}

**👥 Team Members:** {len(team.members) if team.members else 1} players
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
🏆 **Session Leaderboard**

"""
        
        for i, team in enumerate(teams[:10], 1):  # Top 10 teams
            emoji = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            status_emoji = "✅" if team.status == 'completed' else "🎯"
            
            leaderboard_text += f"""
{emoji} **{team.name}** {status_emoji}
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
📝 **Title unchanged**

**Current Description:** "{event.description}"

**Step 2/2: New Description**
Please enter the new description for your event:
(Send 'skip' to keep current description)
""")
                return
            
            # Store new title and move to description
            user_data['new_title'] = text
            user_data['edit_step'] = 'description'
            
            event = db_manager.get_event(event_id)
            await update.message.reply_text(f"""
✅ **New title saved:** {text}

**Current Description:** "{event.description}"

**Step 2/2: New Description**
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
✅ **Event Updated Successfully!**

**📝 Event #{event_id}: {event.title}**

**📋 Updated Details:**
• **Title:** {event.title}
• **Description:** {event.description}
• **Last Modified:** {event.updated_at.strftime('%Y-%m-%d %H:%M')}

**✨ Changes applied successfully!**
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
                
                await update.message.reply_text("**What would you like to do next?**", reply_markup=reply_markup)
                
            else:
                await update.message.reply_text("""
❌ **Failed to update event**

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

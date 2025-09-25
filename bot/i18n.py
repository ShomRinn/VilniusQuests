"""
Lightweight i18n module for system messages
"""

import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# Translation data
TRANSLATIONS = {
    'en': {
        # Start/Help
        'welcome_admin': "🏰 Welcome to VilniusQuests, {name}!\n\n🎯 Admin Access Confirmed\n• Create immersive quest events\n• Manage teams and scoring\n• Track progress in real-time\n• Moderate sessions\n\n📝 Quick Start:\n1. Use /create_event to create your first quest\n2. Add stages with tasks and challenges\n3. Publish your quest to get a Quest ID\n4. Add bot to group, make admin, use `/start #quest_id`\n\nType /help for all available commands.",
        'admin_access_confirmed': "🎯 Admin Access Confirmed",
        'create_event_button': "🎯 Create New Event",
        'my_events_button': "📋 My Events",
        'import_quest_button': "📥 Import Quest",
        'help_button': "❓ Help",
        'admin_features': "• Create immersive quest events\n• Manage teams and scoring\n• Track progress in real-time\n• Moderate sessions",
        'quick_start': "📝 Quick Start:",
        'quick_start_steps': "1. Use /create_event to create your first quest\n2. Add stages with tasks and challenges\n3. Publish your quest to get a Quest ID\n4. Add bot to group, make admin, use `/start #quest_id`",
        'help_command': "Type /help for all available commands.",
        'help_text': """
📖 VilniusQuests Bot Commands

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
• `/session_start session:<id>` - Start existing session
• `/session_start event:<id>` - Create and start new session
• `/session_status` - Check session status

👥 Team Commands (in groups):
• `join team [name]` - Join or create team
• `hint` - Request hint for current stage
• `progress` - View team progress  
• `leaderboard` - View team rankings

🌐 Language Settings:
• `/set_lang en` - Switch to English
• `/set_lang ru` - Переключить на русский

💡 Quick Start:
1. `/create_event` - Create your quest
2. `/add_stage <event_id>` - Add challenges
3. `/publish_event <event_id>` - Lock for sessions
4. `/create_session <event_id>` - Create session
5. Add bot to group → `/session_start session:<id>`

🔗 Tips:
- Use inline buttons for easier navigation
- All admin operations work in private chat
- Group sessions use real team competition
""",
        'language_settings_button': "🌐 Language Settings",
        'back_to_start_button': "🔙 Back to Start",
        
        # Access control
        'access_restricted': "🔒 Access Restricted",
        'access_restricted_message': "Hi {name}! This bot is for administrators only in private chats.",
        'for_players': "🎮 For Players:",
        'access_denied_full': """
🔒 Access Restricted

Hi {name}! This bot is for administrators only in private chats.

🎮 For Players:
• Join group chats where quests are running
• Form teams and solve challenges together
• Use team commands: hint, progress, leaderboard

Contact administrators for quest access.
""",
        'player_features': "• Join group chats where quests are running\n• Form teams and solve challenges together\n• Use team commands: hint, progress, leaderboard",
        'contact_admin': "Contact administrators for quest access.",
        
        # Event management
        'create_event_title': "🎯 Create New Quest Event",
        'create_event_description': "This will open the event creation interface where you can:\n• Set event title and description\n• Configure quest settings\n• Add stages and challenges\n• Publish your quest",
        'create_event_button': "Click the button below to start creating your quest!",
        
        'list_events_title': "📋 Your Events",
        'no_events': "You haven't created any events yet.",
        'create_first_event': "Use `/create_event` to create your first quest!",
        
        'event_published': "✅ Event Published!",
        'event_published_details': "Event #{id}: \"{title}\"\nStatus: Published ✅",
        'event_published_next': "You can now create sessions from this event using:\n• `/create_session {id}` - Create new session\n• `/session_start event:{id}` - Start session in group",
        
        # Session management
        'create_session_required': "❌ Please specify event ID: `/create_session <event_id>`",
        'create_session_example': "Example: `/create_session 12345`",
        'use_list_events': "💡 Use `/list_events` to see your published events",
        
        'session_private_warning': "⚠️ Private Chat Session",
        'session_private_message': "You're creating a session in a private chat. While this works for testing, sessions are designed for group chats where teams can compete.",
        'session_private_recommendation': "📱 For the best experience:\n1. Add me to a Telegram group\n2. Make me an admin in that group\n3. Run this command there instead",
        'session_private_continue': "Continue anyway?",
        
        'session_created_title': "🎮 Creating Session for Event #{id}",
        'session_created_details': "Event: \"{title}\"\nVersion: v{version}\nStatus: Published ✅\nStages: {stages} configured",
        'session_settings': "📋 Session Settings:",
        'session_settings_details': "• Mode: {mode}\n• Teams: Up to 10 teams (configurable)\n• Duration: No time limit (configurable)\n• Hints: Available with delay (configurable)",
        'session_ready': "⚙️ Ready to Create Session?",
        'session_ready_description': "This will generate a unique session that teams can join and start playing immediately.",
        
        'session_started_title': "🎮 Quest Session Started!",
        'session_started_details': "🏛️ Event: \"{title}\"\n📍 Location: Vilnius, Lithuania\n📊 Session ID: #{id}\n🎯 Stages: {stages} challenges ahead\n🏆 Mode: {mode}",
        'how_to_play': "📋 How to Play:",
        'how_to_play_steps': "1. Type `join team [name]` to create/join a team\n2. Teams will receive challenges one by one\n3. Submit answers to progress through stages\n4. Compete for the highest score!",
        'team_commands': "📱 Team Commands:",
        'team_commands_list': "• `join team TeamName` - Join or create a team\n• `hint` - Request a hint (costs points)\n• `progress` - See your team's current status\n• `leaderboard` - View team rankings",
        'ready_to_explore': "🚀 Ready to explore Vilnius!\nTeams can start joining now. The first stage will begin automatically.",
        
        # Group start
        'group_start_title': "🎮 Start a Quest Session",
        'group_start_usage': "Usage: `/start #quest_id`",
        'group_start_example': "Example: `/start #123`",
        'group_start_steps': "📋 Steps:\n1. Get Quest ID from published quest\n2. Add me to your group as admin\n3. Use `/start #quest_id` in the group\n4. Quest starts automatically!",
        'need_quest_id': "💡 Need Quest ID? Ask the quest creator for the published quest number.",
        
        'invalid_quest_id': "❌ Invalid Quest ID",
        'invalid_quest_format': "Please use a valid quest number:\n• `/start #123`\n• `/start 123`",
        
        'quest_not_found': "❌ Quest Not Found",
        'quest_not_found_details': "Quest #{id} doesn't exist.",
        'quest_not_found_check': "Please check:\n• Quest ID is correct\n• Quest has been published\n• Ask quest creator for the right ID",
        
        'quest_not_published': "❌ Quest Not Published",
        'quest_not_published_details': "Quest #{id} \"{title}\" is not published yet.",
        'quest_not_published_status': "Status: {status}",
        'ask_creator_publish': "Ask the quest creator to publish it first.",
        
        'quest_started_title': "🎮 Quest Started!",
        'quest_started_details': "🏛️ Quest: \"{title}\"\n📊 Session ID: #{id}\n🎯 Stages: {stages} challenges ahead\n🏆 Mode: {mode}\n👥 Players: {players} group members ready",
        'quest_how_to_play': "📋 How to Play:",
        'quest_how_to_play_details': "• All group members participate automatically (admins excluded)\n• Answer challenges directly in this chat\n• Everyone competes for the highest score!",
        'quest_commands': "📱 Commands:",
        'quest_commands_list': "• `/hint` - Request a hint (costs points)\n• `/progress` - See your progress\n• `/leaderboard` - View rankings\n• `/status` - Check quest status",
        'quest_adventure': "🚀 Let's start the adventure!\nThe first challenge will appear below.",
        
        # Team commands
        'team_commands_only_groups': "❌ Team Commands Only in Groups",
        'team_commands_message': "Team commands only work in group chats where quest sessions are running.",
        'join_group_session': "Join a group with an active quest session to participate!",
        
        'no_active_session': "❌ No Active Session",
        'no_active_session_message': "There's no active quest session in this group.",
        'ask_admin_start': "Ask an admin to start a quest session first.",
        
        'invalid_team_command': "❌ Invalid Command",
        'use_join_team': "Use: `join team TeamName`",
        'join_team_examples': "Examples:\n• `join team Team Alpha`\n• `join team Explorers`\n• `join team Vilnius Hunters`",
        
        'team_joined': "✅ Team Joined!",
        'team_joined_details': "Team: {name}\nSession: #{id}",
        'team_joined_next': "You can now participate in the quest!\nUse `hint`, `progress`, and `leaderboard` commands.",
        
        # Admin panel
        'admin_panel_title': "🛡️ Admin Control Panel",
        'admin_role': "👑 Your Role: {role}",
        'admin_commands': "📋 Admin Commands:",
        'admin_commands_list': "• `/admin_sessions` - Manage active sessions\n• `/create_event` - Create new quest events\n• `/list_events` - View your events\n• `/create_session <event_id>` - Create session from event\n• `/session_start event:<id>` - Start session in group",
        'quick_actions': "🚨 Quick Actions:",
        
        # Language
        'language_changed': "✅ Language Changed",
        'language_set': "Language set to: {language}",
        'language_change_confirm': "All system messages will now appear in {language}.",
        'language_failed': "❌ Failed to change language. Please try again.",
        'language_error': "❌ Error changing language: {error}",
        
        # Errors
        'error_generic': "❌ Error: {error}",
        'error_loading': "❌ Error loading: {error}",
        'try_again': "Please try again or contact support.",
        'invalid_format': "❌ Invalid Format",
        'invalid_event_id': "❌ Event ID must be a number",
        'event_not_found': "❌ Event #{id} not found",
        'session_not_found': "❌ Session #{id} not found",
        'permission_denied': "❌ You don't have permission to publish this event",
        'event_already_published': "⚠️ Event Already Published",
        'event_already_published_details': "Event #{id} \"{title}\" is already published.",
        'event_already_published_status': "Status: {status}",
        'publish_failed': "❌ Failed to publish event. Please try again.",
        'publish_error': "❌ Error publishing event: {error}",
        
        # Buttons
        'create_event': "🎯 Create New Event",
        'my_events': "📋 My Events",
        'import_quest': "📥 Import Quest",
        'help': "❓ Help",
        'create_event_btn': "🎯 Create Event",
        'cancel': "❌ Cancel",
        'create_session_btn': "✅ Create Session",
        'session_status': "📊 Session Status",
        'start_quest': "▶️ Start Quest",
        'pause_session': "⏸️ Pause Session",
        'end_session': "🏁 End Session",
        'back_to_admin': "🔙 Back to Admin Panel",
        'manage_session': "🎮 Manage #{id}",
        'end_session_btn': "🛑 End #{id}",
        
        # Session status translations
        'no_sessions_created': """
📊 Your Sessions

🎮 No sessions created yet

Create your first session:
1. Use `/create_session <event_id>` to create a session
2. Add bot to your group chat
3. Use `/session_start session:<id>` to start playing
""",
        'your_sessions_header': "📊 Your Sessions ({count})\n\n",
        'session_list_item': """
{session_id}. {status_emoji} {event_title}
   Status: {status} • Teams: {team_count}
   Chat: {chat_info} • Created: {created_date}
""",
        'session_button': "📊 Session #{session_id}",
        'manage_button': "🎮 Manage",
        'back_to_menu': "🔙 Back to Menu",
        'no_active_session_group': """
📊 Group Session Status

🎮 No active session in this group

To start a session:
1. Admin creates session with `/create_session <event_id>`
2. Admin uses `/session_start session:<id>` in this group
3. Players can join and start playing!
""",
        'group_session_status': """
📊 Session Status

🎮 Session #{session_id}
Event: {event_title}
Status: {status_emoji}
Teams: {team_count} registered
Chat: {chat_title}

📋 Session Info:
• Created: {created_date}
• Started: {started_time}
• Session Code: {session_code}
""",
        'not_started': "Not started",
        'full_status_button': "📊 Full Status",
        'leaderboard_button': "🏆 Leaderboard",
        'teams_button': "👥 Teams",
        'pause_button': "⏸️ Pause",
        'resume_button': "▶️ Resume",
        'end_session_button': "🏁 End Session",
        'session_status_error': "❌ Error loading session status: {error}",
        
        # Join functionality translations
        'no_active_session_join': """
❌ No Active Session

There is no active quest session in this group.

Ask an admin to start a session first.
""",
        'session_not_running_join': """
❌ Session Not Running

The session in this group is not currently running.

Status: {status}

Ask an admin to start the session.
""",
        'already_joined': """
✅ Already Joined

You have already joined this quest session.

Use `/progress` to check your status or `/session_status` to see session details.
""",
        'join_success': """
🎮 Welcome to the Quest!

👤 Player: {player_name}
🎯 Event: {event_title}
👥 Team: {team_name}
📊 Session: #{session_id}

🎉 You're now part of the adventure!
Total players: {player_count}

Use these commands:
• `/progress` - Check your team's progress
• `/hint` - Get help when stuck
• `/session_status` - View session details
""",
        'join_error': "❌ Join Error: {error}",
        'join_error_generic': "❌ Error joining session: {error}",
        'join_private_chat_error': """
❌ Join command only works in group chats

The `/join` command is used to join active quest sessions in group chats.
""",
        
        # Session start command translations
        'session_start_usage': """
❌ Please specify session or event ID:

• `/session_start session:<id>` - Start existing session
• `/session_start event:<id>` - Create and start new session

Examples:
• `/session_start session:123`
• `/session_start event:456`
""",
        'session_start_invalid_format': """
❌ Invalid {format_type} format

Please use the correct format:
• `{example}`

Examples:
• `/session_start session:123`
• `/session_start event:456`
""",
        'session_start_invalid_format_generic': """
❌ Invalid format

Please use one of these formats:
• `/session_start session:123` - Start existing session
• `/session_start event:456` - Create and start new session

Examples:
• `/session_start session:123`
• `/session_start event:456`
""",
        'session_not_found': "❌ Session #{session_id} not found",
        'session_creator_only': "❌ You can only start sessions you created",
        'event_not_found': "❌ Event #{event_id} not found",
        'event_not_published_session': """
❌ Event Not Published

Event #{event_id} "{title}" is not published yet.

Status: {status}
Required: Published

Use `/publish_event {event_id}` to publish the event first.
""",
        'session_created_started': """
🎮 Session Created & Started!

📋 Session #{session_id} is now running!
Event: "{event_title}"
Status: Running ✅

{player_instructions}
""",
        'session_started': """
🎮 Session Started!

📋 Session #{session_id} is now running!
Event: "{event_title}"
Status: Running ✅

{player_instructions}
""",
        'session_start_player_instructions': """
👥 Players can now:
• Use `/join` to join the default team
• Start solving quest stages
• Use `/hint` for help when stuck
• Check `/progress` to see team status

🚀 Let the quest begin!
""",
        'session_start_error': "❌ Error starting session: {error}",
        
        # Session end messages
        'no_active_session_end': """
❌ No Active Session

There's no active session in this chat to end.

To start a new session:
• Use `/session_start event:<id>` in a group
• Or `/session_start session:<id>` for existing sessions
""",
        'session_ended': """
✅ Session Ended

Session #{session_id} has been ended.

Event: {event_title}

You can now start a new session with `/session_start event:<id>`
""",
        'session_end_error': """
❌ Error Ending Session

There was a problem ending the session.

Error: {error}

Please try again or contact support.
""",
        'join_team_button': "🎮 Join Team",
        'session_status_button': "📊 Session Status",
        
        # Language switching translations
        'set_lang_usage': """
🌐 Language Settings

Usage: `/set_lang <language>`

Available languages:
• `en` - English
• `ru` - Русский

Examples:
• `/set_lang en` - Switch to English
• `/set_lang ru` - Переключить на русский
""",
        'set_lang_invalid': """
❌ Invalid Language

Supported languages:
• `en` - English
• `ru` - Русский

Use: `/set_lang en` or `/set_lang ru`
""",
        'set_lang_success': """
✅ Language Changed

Interface language changed to {language}.

All system messages will now be displayed in the selected language.
""",
        
        # Player help messages
        'player_help_private': """
🎮 Player Help

You're in a private chat. To play quests:

1. Join a group where quests are running
2. Use `/join` to participate in active sessions
3. Answer questions and compete with other players

Available commands:
• `/help` - Show this help
• `/set_lang <en|ru>` - Change language

To create quests, you need admin access.
""",
        'player_help_group': """
🎮 Quest Player Commands

Welcome to the quest! Here's how to play:

📋 Available Commands:
• `/join` - Join the current quest session
• `/session_status` - Check quest status
• `/set_lang <en|ru>` - Change language

🎯 How to Play:
1. Join a team with `/join`
2. Answer questions in this chat
3. Use hints when stuck
4. Compete for the highest score!

Good luck! 🚀
""",
    },
    
    'ru': {
        # Start/Help
        'welcome_admin': "🏰 Добро пожаловать в VilniusQuests, {name}!\n\n🎯 Доступ администратора подтвержден\n• Создавайте увлекательные квест-события\n• Управляйте командами и подсчетом очков\n• Отслеживайте прогресс в реальном времени\n• Модерируйте сессии\n\n📝 Быстрый старт:\n1. Используйте /create_event для создания первого квеста\n2. Добавляйте этапы с заданиями и вызовами\n3. Опубликуйте квест, чтобы получить ID квеста\n4. Добавьте бота в группу, сделайте админом, используйте `/start #quest_id`\n\nВведите /help для всех доступных команд.",
        'admin_access_confirmed': "🎯 Доступ администратора подтвержден",
        'create_event_button': "🎯 Создать новое событие",
        'my_events_button': "📋 Мои события",
        'import_quest_button': "📥 Импорт квеста",
        'help_button': "❓ Помощь",
        'admin_features': "• Создавайте захватывающие квесты\n• Управляйте командами и подсчетом очков\n• Отслеживайте прогресс в реальном времени\n• Модерируйте сессии",
        'quick_start': "📝 Быстрый старт:",
        'quick_start_steps': "1. Используйте /create_event для создания первого квеста\n2. Добавьте этапы с заданиями и вызовами\n3. Опубликуйте квест, чтобы получить ID квеста\n4. Добавьте бота в группу, сделайте админом, используйте `/start #quest_id`",
        'help_command': "Введите /help для всех доступных команд.",
        'help_text': """
📖 Команды бота VilniusQuests

🎯 Управление событиями:
• `/create_event` - Создать новое квест-событие
• `/list_events` - Просмотр ваших событий
• `/publish_event <id>` - Опубликовать событие для сессий

🏗️ Управление этапами:
• `/add_stage <event_id>` - Добавить этап к событию
• `/edit_stage <event_id> <stage_id>` - Редактировать этап
• `/list_stages <event_id>` - Просмотр этапов события
• `/delete_stage <event_id> <stage_id>` - Удалить этап
• `/duplicate_stage <event_id> <stage_id>` - Копировать этап

🎮 Управление сессиями:
• `/create_session <event_id>` - Создать сессию
• `/session_start session:<id>` - Запустить существующую сессию
• `/session_start event:<id>` - Создать и запустить новую сессию
• `/session_status` - Проверить статус сессии

👥 Команды команд (в группах):
• `join team [name]` - Присоединиться или создать команду
• `hint` - Запросить подсказку для текущего этапа
• `progress` - Просмотр прогресса команды
• `leaderboard` - Просмотр рейтинга команд

🌐 Настройки языка:
• `/set_lang en` - Переключить на английский
• `/set_lang ru` - Переключить на русский

💡 Быстрый старт:
1. `/create_event` - Создайте ваш квест
2. `/add_stage <event_id>` - Добавьте вызовы
3. `/publish_event <event_id>` - Заблокируйте для сессий
4. `/create_session <event_id>` - Создайте сессию
5. Добавьте бота в группу → `/session_start session:<id>`

🔗 Советы:
- Используйте встроенные кнопки для удобной навигации
- Все административные операции работают в личном чате
- Групповые сессии используют реальное командное соревнование
""",
        'language_settings_button': "🌐 Настройки языка",
        'back_to_start_button': "🔙 Назад к началу",
        
        # Access control
        'access_restricted': "🔒 Доступ ограничен",
        'access_restricted_message': "Привет {name}! Этот бот предназначен только для администраторов в личных чатах.",
        'for_players': "🎮 Для игроков:",
        'access_denied_full': """
🔒 Доступ ограничен

Привет {name}! Этот бот предназначен только для администраторов в личных чатах.

🎮 Для игроков:
• Присоединяйтесь к групповым чатам, где проходят квесты
• Создавайте команды и решайте вызовы вместе
• Используйте командные команды: hint, progress, leaderboard

Обратитесь к администраторам для доступа к квесту.
""",
        'player_features': "• Присоединяйтесь к групповым чатам, где проходят квесты\n• Формируйте команды и решайте вызовы вместе\n• Используйте команды команды: hint, progress, leaderboard",
        'contact_admin': "Обратитесь к администраторам для доступа к квесту.",
        
        # Event management
        'create_event_title': "🎯 Создать новый квест",
        'create_event_description': "Это откроет интерфейс создания события, где вы сможете:\n• Установить название и описание события\n• Настроить параметры квеста\n• Добавить этапы и вызовы\n• Опубликовать ваш квест",
        'create_event_button': "Нажмите кнопку ниже, чтобы начать создание квеста!",
        
        'list_events_title': "📋 Ваши события",
        'no_events': "Вы еще не создали ни одного события.",
        'create_first_event': "Используйте `/create_event` для создания первого квеста!",
        
        'event_published': "✅ Событие опубликовано!",
        'event_published_details': "Событие #{id}: \"{title}\"\nСтатус: Опубликовано ✅",
        'event_published_next': "Теперь вы можете создавать сессии из этого события:\n• `/create_session {id}` - Создать новую сессию\n• `/session_start event:{id}` - Запустить сессию в группе",
        
        # Session management
        'create_session_required': "❌ Пожалуйста, укажите ID события: `/create_session <event_id>`",
        'create_session_example': "Пример: `/create_session 12345`",
        'use_list_events': "💡 Используйте `/list_events` для просмотра опубликованных событий",
        
        'session_private_warning': "⚠️ Сессия в личном чате",
        'session_private_message': "Вы создаете сессию в личном чате. Хотя это работает для тестирования, сессии предназначены для групповых чатов, где команды могут соревноваться.",
        'session_private_recommendation': "📱 Для лучшего опыта:\n1. Добавьте меня в группу Telegram\n2. Сделайте меня администратором в этой группе\n3. Запустите эту команду там",
        'session_private_continue': "Продолжить?",
        
        'session_created_title': "🎮 Создание сессии для события #{id}",
        'session_created_details': "Событие: \"{title}\"\nВерсия: v{version}\nСтатус: Опубликовано ✅\nЭтапы: {stages} настроено",
        'session_settings': "📋 Настройки сессии:",
        'session_settings_details': "• Режим: {mode}\n• Команды: До 10 команд (настраивается)\n• Продолжительность: Без ограничения времени (настраивается)\n• Подсказки: Доступны с задержкой (настраивается)",
        'session_ready': "⚙️ Готовы создать сессию?",
        'session_ready_description': "Это создаст уникальную сессию, к которой команды смогут присоединиться и начать играть немедленно.",
        
        'session_started_title': "🎮 Сессия квеста запущена!",
        'session_started_details': "🏛️ Событие: \"{title}\"\n📍 Местоположение: Вильнюс, Литва\n📊 ID сессии: #{id}\n🎯 Этапы: {stages} вызовов впереди\n🏆 Режим: {mode}",
        'how_to_play': "📋 Как играть:",
        'how_to_play_steps': "1. Введите `join team [название]` для создания/присоединения к команде\n2. Команды будут получать вызовы один за другим\n3. Отправляйте ответы для прохождения этапов\n4. Соревнуйтесь за наивысший счет!",
        'team_commands': "📱 Команды команды:",
        'team_commands_list': "• `join team НазваниеКоманды` - Присоединиться или создать команду\n• `hint` - Запросить подсказку (стоит очков)\n• `progress` - Посмотреть текущий статус команды\n• `leaderboard` - Просмотр рейтинга команд",
        'ready_to_explore': "🚀 Готовы исследовать Вильнюс!\nКоманды могут начинать присоединяться. Первый этап начнется автоматически.",
        
        # Group start
        'group_start_title': "🎮 Запустить сессию квеста",
        'group_start_usage': "Использование: `/start #quest_id`",
        'group_start_example': "Пример: `/start #123`",
        'group_start_steps': "📋 Шаги:\n1. Получите ID квеста из опубликованного квеста\n2. Добавьте меня в вашу группу как админа\n3. Используйте `/start #quest_id` в группе\n4. Квест запустится автоматически!",
        'need_quest_id': "💡 Нужен ID квеста? Спросите создателя квеста о номере опубликованного квеста.",
        
        'invalid_quest_id': "❌ Неверный ID квеста",
        'invalid_quest_format': "Пожалуйста, используйте правильный номер квеста:\n• `/start #123`\n• `/start 123`",
        
        'quest_not_found': "❌ Квест не найден",
        'quest_not_found_details': "Квест #{id} не существует.",
        'quest_not_found_check': "Пожалуйста, проверьте:\n• ID квеста правильный\n• Квест был опубликован\n• Спросите создателя квеста о правильном ID",
        
        'quest_not_published': "❌ Квест не опубликован",
        'quest_not_published_details': "Квест #{id} \"{title}\" еще не опубликован.",
        'quest_not_published_status': "Статус: {status}",
        'ask_creator_publish': "Попросите создателя квеста сначала опубликовать его.",
        
        'quest_started_title': "🎮 Квест запущен!",
        'quest_started_details': "🏛️ Квест: \"{title}\"\n📊 ID сессии: #{id}\n🎯 Этапы: {stages} вызовов впереди\n🏆 Режим: {mode}\n👥 Игроки: {players} участников группы готовы",
        'quest_how_to_play': "📋 Как играть:",
        'quest_how_to_play_details': "• Все участники группы участвуют автоматически (админы исключены)\n• Отвечайте на вызовы прямо в этом чате\n• Все соревнуются за наивысший счет!",
        'quest_commands': "📱 Команды:",
        'quest_commands_list': "• `/hint` - Запросить подсказку (стоит очков)\n• `/progress` - Посмотреть ваш прогресс\n• `/leaderboard` - Просмотр рейтинга\n• `/status` - Проверить статус квеста",
        'quest_adventure': "🚀 Давайте начнем приключение!\nПервый вызов появится ниже.",
        
        # Team commands
        'team_commands_only_groups': "❌ Команды команды только в группах",
        'team_commands_message': "Команды команды работают только в групповых чатах, где проходят сессии квестов.",
        'join_group_session': "Присоединитесь к группе с активной сессией квеста для участия!",
        
        'no_active_session': "❌ Нет активной сессии",
        'no_active_session_message': "В этой группе нет активной сессии квеста.",
        'ask_admin_start': "Попросите админа сначала запустить сессию квеста.",
        
        'invalid_team_command': "❌ Неверная команда",
        'use_join_team': "Используйте: `join team НазваниеКоманды`",
        'join_team_examples': "Примеры:\n• `join team Команда Альфа`\n• `join team Исследователи`\n• `join team Охотники Вильнюса`",
        
        'team_joined': "✅ Команда присоединена!",
        'team_joined_details': "Команда: {name}\nСессия: #{id}",
        'team_joined_next': "Теперь вы можете участвовать в квесте!\nИспользуйте команды `hint`, `progress` и `leaderboard`.",
        
        # Admin panel
        'admin_panel_title': "🛡️ Панель управления администратора",
        'admin_role': "👑 Ваша роль: {role}",
        'admin_commands': "📋 Команды администратора:",
        'admin_commands_list': "• `/admin_sessions` - Управление активными сессиями\n• `/create_event` - Создание новых квестов\n• `/list_events` - Просмотр ваших событий\n• `/create_session <event_id>` - Создание сессии из события\n• `/session_start event:<id>` - Запуск сессии в группе",
        'quick_actions': "🚨 Быстрые действия:",
        
        # Language
        'language_changed': "✅ Язык изменен",
        'language_set': "Язык установлен: {language}",
        'language_change_confirm': "Все системные сообщения теперь будут отображаться на {language}.",
        'language_failed': "❌ Не удалось изменить язык. Попробуйте еще раз.",
        'language_error': "❌ Ошибка изменения языка: {error}",
        
        # Errors
        'error_generic': "❌ Ошибка: {error}",
        'error_loading': "❌ Ошибка загрузки: {error}",
        'try_again': "Попробуйте еще раз или обратитесь в поддержку.",
        'invalid_format': "❌ Неверный формат",
        'invalid_event_id': "❌ ID события должен быть числом",
        'event_not_found': "❌ Событие #{id} не найдено",
        'session_not_found': "❌ Сессия #{id} не найдена",
        'permission_denied': "❌ У вас нет разрешения на публикацию этого события",
        'event_already_published': "⚠️ Событие уже опубликовано",
        'event_already_published_details': "Событие #{id} \"{title}\" уже опубликовано.",
        'event_already_published_status': "Статус: {status}",
        'publish_failed': "❌ Не удалось опубликовать событие. Попробуйте еще раз.",
        'publish_error': "❌ Ошибка публикации события: {error}",
        
        # Buttons
        'create_event': "🎯 Создать новое событие",
        'my_events': "📋 Мои события",
        'import_quest': "📥 Импорт квеста",
        'help': "❓ Помощь",
        'create_event_btn': "🎯 Создать событие",
        'cancel': "❌ Отмена",
        'create_session_btn': "✅ Создать сессию",
        'session_status': "📊 Статус сессии",
        'start_quest': "▶️ Запустить квест",
        'pause_session': "⏸️ Приостановить сессию",
        'end_session': "🏁 Завершить сессию",
        'back_to_admin': "🔙 Назад к панели администратора",
        'manage_session': "🎮 Управление #{id}",
        'end_session_btn': "🛑 Завершить #{id}",
        
        # Session status translations
        'no_sessions_created': """
📊 Ваши сессии

🎮 Сессии еще не созданы

Создайте первую сессию:
1. Используйте `/create_session <event_id>` для создания сессии
2. Добавьте бота в групповой чат
3. Используйте `/session_start session:<id>` для запуска игры
""",
        'your_sessions_header': "📊 Ваши сессии ({count})\n\n",
        'session_list_item': """
{session_id}. {status_emoji} {event_title}
   Статус: {status} • Команды: {team_count}
   Чат: {chat_info} • Создано: {created_date}
""",
        'session_button': "📊 Сессия #{session_id}",
        'manage_button': "🎮 Управление",
        'back_to_menu': "🔙 Назад в меню",
        'no_active_session_group': """
📊 Статус сессии группы

🎮 Нет активной сессии в этой группе

Для запуска сессии:
1. Админ создает сессию с `/create_session <event_id>`
2. Админ использует `/session_start session:<id>` в этой группе
3. Игроки могут присоединиться и начать играть!
""",
        'group_session_status': """
📊 Статус сессии

🎮 Сессия #{session_id}
Событие: {event_title}
Статус: {status_emoji}
Команды: {team_count} зарегистрировано
Чат: {chat_title}

📋 Информация о сессии:
• Создано: {created_date}
• Запущено: {started_time}
• Код сессии: {session_code}
""",
        'not_started': "Не запущено",
        'full_status_button': "📊 Полный статус",
        'leaderboard_button': "🏆 Рейтинг",
        'teams_button': "👥 Команды",
        'pause_button': "⏸️ Пауза",
        'resume_button': "▶️ Продолжить",
        'end_session_button': "🏁 Завершить сессию",
        'session_status_error': "❌ Ошибка загрузки статуса сессии: {error}",
        
        # Join functionality translations
        'no_active_session_join': """
❌ Нет активной сессии

В этой группе нет активной сессии квеста.

Попросите админа сначала запустить сессию.
""",
        'session_not_running_join': """
❌ Сессия не запущена

Сессия в этой группе в настоящее время не запущена.

Статус: {status}

Попросите админа запустить сессию.
""",
        'already_joined': """
✅ Уже присоединились

Вы уже присоединились к этой сессии квеста.

Используйте `/progress` для проверки статуса или `/session_status` для просмотра деталей сессии.
""",
        'join_success': """
🎮 Добро пожаловать в квест!

👤 Игрок: {player_name}
🎯 Событие: {event_title}
👥 Команда: {team_name}
📊 Сессия: #{session_id}

🎉 Теперь вы часть приключения!
Всего игроков: {player_count}

Используйте эти команды:
• `/progress` - Проверить прогресс вашей команды
• `/hint` - Получить помощь, когда застряли
• `/session_status` - Просмотр деталей сессии
""",
        'join_error': "❌ Ошибка присоединения: {error}",
        'join_error_generic': "❌ Ошибка присоединения к сессии: {error}",
        'join_private_chat_error': """
❌ Команда присоединения работает только в групповых чатах

Команда `/join` используется для присоединения к активным сессиям квеста в групповых чатах.
""",
        
        # Session start command translations
        'session_start_usage': """
❌ Пожалуйста, укажите ID сессии или события:

• `/session_start session:<id>` - Запустить существующую сессию
• `/session_start event:<id>` - Создать и запустить новую сессию

Примеры:
• `/session_start session:123`
• `/session_start event:456`
""",
        'session_start_invalid_format': """
❌ Неверный формат {format_type}

Пожалуйста, используйте правильный формат:
• `{example}`

Примеры:
• `/session_start session:123`
• `/session_start event:456`
""",
        'session_start_invalid_format_generic': """
❌ Неверный формат

Пожалуйста, используйте один из этих форматов:
• `/session_start session:123` - Запустить существующую сессию
• `/session_start event:456` - Создать и запустить новую сессию

Примеры:
• `/session_start session:123`
• `/session_start event:456`
""",
        'session_not_found': "❌ Сессия #{session_id} не найдена",
        'session_creator_only': "❌ Вы можете запускать только сессии, которые создали",
        'event_not_found': "❌ Событие #{event_id} не найдено",
        'event_not_published_session': """
❌ Событие не опубликовано

Событие #{event_id} "{title}" еще не опубликовано.

Статус: {status}
Требуется: Опубликовано

Используйте `/publish_event {event_id}` для публикации события.
""",
        'session_created_started': """
🎮 Сессия создана и запущена!

📋 Сессия #{session_id} теперь работает!
Событие: "{event_title}"
Статус: Запущена ✅

{player_instructions}
""",
        'session_started': """
🎮 Сессия запущена!

📋 Сессия #{session_id} теперь работает!
Событие: "{event_title}"
Статус: Запущена ✅

{player_instructions}
""",
        'session_start_player_instructions': """
👥 Игроки теперь могут:
• Использовать `/join` для присоединения к команде
• Начать решать этапы квеста
• Использовать `/hint` для получения помощи
• Проверить `/progress` для просмотра статуса команды

🚀 Пусть квест начнется!
""",
        'session_start_error': "❌ Ошибка запуска сессии: {error}",
        
        # Session end messages
        'no_active_session_end': """
❌ Нет активной сессии

В этом чате нет активной сессии для завершения.

Чтобы начать новую сессию:
• Используйте `/session_start event:<id>` в группе
• Или `/session_start session:<id>` для существующих сессий
""",
        'session_ended': """
✅ Сессия завершена

Сессия #{session_id} была завершена.

Событие: {event_title}

Теперь вы можете начать новую сессию с `/session_start event:<id>`
""",
        'session_end_error': """
❌ Ошибка завершения сессии

Произошла проблема при завершении сессии.

Ошибка: {error}

Попробуйте снова или обратитесь в поддержку.
""",
        'join_team_button': "🎮 Присоединиться к команде",
        'session_status_button': "📊 Статус сессии",
        
        # Language switching translations
        'set_lang_usage': """
🌐 Настройки языка

Использование: `/set_lang <язык>`

Доступные языки:
• `en` - English
• `ru` - Русский

Примеры:
• `/set_lang en` - Переключить на английский
• `/set_lang ru` - Переключить на русский
""",
        'set_lang_invalid': """
❌ Неверный язык

Поддерживаемые языки:
• `en` - English
• `ru` - Русский

Используйте: `/set_lang en` или `/set_lang ru`
""",
        'set_lang_success': """
✅ Язык изменен

Язык интерфейса изменен на {language}.

Теперь все системные сообщения будут отображаться на выбранном языке.
""",
        
        # Player help messages
        'player_help_private': """
🎮 Помощь игрока

Вы в личном чате. Чтобы играть в квесты:

1. Присоединитесь к группе, где проходят квесты
2. Используйте `/join` для участия в активных сессиях
3. Отвечайте на вопросы и соревнуйтесь с другими игроками

Доступные команды:
• `/help` - Показать эту помощь
• `/set_lang <en|ru>` - Изменить язык

Для создания квестов нужен доступ администратора.
""",
        'player_help_group': """
🎮 Команды игрока квеста

Добро пожаловать в квест! Вот как играть:

📋 Доступные команды:
• `/join` - Присоединиться к текущей сессии квеста
• `/session_status` - Проверить статус квеста
• `/set_lang <en|ru>` - Изменить язык

🎯 Как играть:
1. Присоединитесь к команде с `/join`
2. Отвечайте на вопросы в этом чате
3. Используйте подсказки, когда застряли
4. Соревнуйтесь за наивысший счет!

Удачи! 🚀
""",
    }
}

DEFAULT_LOCALE = 'en'

def set_language_for_context(context, locale_str: str) -> None:
    """Set language for the current context scope."""
    if not locale_str or locale_str not in TRANSLATIONS:
        locale_str = DEFAULT_LOCALE
    
    # For group chats, store in chat_data
    if hasattr(context, 'chat_data') and context.chat_data is not None:
        context.chat_data['lang'] = locale_str
    # For private chats, store in user_data
    elif hasattr(context, 'user_data') and context.user_data is not None:
        context.user_data['lang'] = locale_str

def get_language_from_context(context) -> str:
    """Get language from context, fallback to default."""
    # Try chat_data first (for groups)
    if hasattr(context, 'chat_data') and context.chat_data and 'lang' in context.chat_data:
        return context.chat_data['lang']
    # Try user_data (for private chats)
    elif hasattr(context, 'user_data') and context.user_data and 'lang' in context.user_data:
        return context.user_data['lang']
    # Fallback to default
    return DEFAULT_LOCALE

def t(key: str, locale: str = None, **kwargs) -> str:
    """Get translated string for key and locale."""
    if not locale or locale not in TRANSLATIONS:
        locale = DEFAULT_LOCALE
    
    # Get translation
    translation = TRANSLATIONS[locale].get(key, TRANSLATIONS[DEFAULT_LOCALE].get(key, key))
    
    # Format with kwargs if provided
    try:
        return translation.format(**kwargs)
    except (KeyError, ValueError) as e:
        logger.warning(f"Translation formatting error for key '{key}' with locale '{locale}': {e}")
        return translation

def t_with_context(key: str, context, **kwargs) -> str:
    """Get translated string using context to determine locale."""
    locale = get_language_from_context(context)
    return t(key, locale, **kwargs)

def get_lang(context) -> str:
    """Helper function to get language from context with fallback to 'en'."""
    return get_language_from_context(context)
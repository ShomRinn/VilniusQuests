# 🤖 VilniusQuests Telegram Bot - Testing Guide

## 🚀 Quick Start

### 1. Setup
```bash
# Install dependencies (already done)
py -m pip install python-telegram-bot sqlalchemy python-dotenv

# Test bot components
py test_bot.py

# Test bot connectivity
py quick_test.py
```

### 2. Run the Bot
```bash
py run_bot.py
```

The bot will start polling for messages and display:
```
🚀 Starting VilniusQuests Telegram Bot...
📱 Bot Token configured
💾 Database: SQLite (vilniusquests.db)
🔄 Starting polling...
```

## 📱 Testing in Telegram

### Bot Information
- **Bot Name**: Vilnius_Quests
- **Username**: @Vilnius_QuestsBot
- **Bot ID**: 7691208605

### 1. Private Chat Testing

#### Start the Bot
1. Find `@Vilnius_QuestsBot` in Telegram
2. Send `/start`
3. You should see a welcome message with inline buttons

#### Test Commands
- `/start` - Welcome message with menu
- `/help` - Full command reference
- `/create_event` - Start event creation workflow
- `/list_events` - View events (shows demo data)

#### Test Event Creation
1. Send `/create_event` or click "Create New Event"
2. Follow the 4-step process:
   - **Step 1**: Enter event title (e.g., "My Vilnius Quest")
   - **Step 2**: Enter description (e.g., "Explore Old Town")
   - **Step 3**: Choose mode: `auto`, `manual`, or `mixed`
   - **Step 4**: Confirm with `yes`

### 2. Group Chat Testing

#### Setup Group
1. Create a new Telegram group
2. Add `@Vilnius_QuestsBot` to the group
3. Make the bot an admin (required for sending messages)

#### Test Session Commands
- `/create_session 1` - Create session for event #1
- `/session_start` - Start quest in the group
- `/session_status` - Check current progress

#### Test Quest Gameplay
1. After starting a session, the bot posts the first challenge
2. Try answering with demo answers like:
   - `1997` (for Uzupis Republic question)
   - `angel`
   - `republic`
3. The bot should respond with success/failure messages

## 🎯 Features to Test

### ✅ Implemented Features
- [x] Bot connectivity and token validation
- [x] Command handlers (/start, /help, /create_event)
- [x] Interactive event creation workflow
- [x] Inline keyboard navigation
- [x] Group session management
- [x] Basic quest answer validation
- [x] Demo quest with scoring
- [x] SQLite database integration
- [x] Progress tracking and hints

### 🔧 Core Commands

| Command | Description | Where to Use |
|---------|-------------|--------------|
| `/start` | Welcome & main menu | Private chat |
| `/help` | Full command list | Private/Group |
| `/create_event` | Create new quest | Private chat |
| `/list_events` | View your events | Private chat |
| `/create_session <event_id>` | Create session | Private chat |
| `/session_start` | Start quest | Group chat |
| `/session_status` | Check progress | Group chat |

### 🎮 Interactive Features

#### Event Creation Flow
1. **Title** → Enter quest name
2. **Description** → Describe the quest
3. **Mode** → Choose validation type
4. **Confirm** → Create the event

#### Quest Gameplay
1. **Start Session** → Begin quest in group
2. **Answer Questions** → Type responses
3. **Get Hints** → Use `/hint` or buttons
4. **Track Progress** → Check scores and status

## 🗄️ Database

The bot uses SQLite database (`vilniusquests.db`) with these tables:
- `events` - Quest events
- `stages` - Quest stages/challenges  
- `sessions` - Active game sessions
- `teams` - Team information
- `attempts` - Player answers
- `scores` - Point tracking

## 🐛 Troubleshooting

### Common Issues

#### Bot Not Responding
```bash
# Check if bot is running
py quick_test.py

# Restart bot
py run_bot.py
```

#### Import Errors
```bash
# Test imports
py test_bot.py

# Check dependencies
py -m pip list
```

#### Database Issues
- Delete `vilniusquests.db` to reset
- Check file permissions
- Restart bot after changes

### Expected Behavior

#### ✅ Working Features
- Bot responds to `/start` with welcome message
- Event creation works through 4 steps
- Group commands respond appropriately
- Demo quest answers are validated
- Inline buttons navigate correctly

#### 🚧 Demo Data
- Events show placeholder data
- Scores are simulated
- Some features show "coming soon" messages

## 📊 Testing Checklist

### Private Chat
- [ ] `/start` shows welcome with buttons
- [ ] `/help` displays command reference  
- [ ] `/create_event` starts creation workflow
- [ ] Event creation completes successfully
- [ ] `/list_events` shows demo events
- [ ] Inline buttons work correctly

### Group Chat
- [ ] Bot accepts admin permissions
- [ ] `/session_start` begins quest
- [ ] Quest questions are posted
- [ ] Answers are validated (try: `1997`, `angel`)
- [ ] `/session_status` shows progress
- [ ] Hint buttons provide clues

### Error Handling
- [ ] Invalid commands show helpful messages
- [ ] Wrong answers provide feedback
- [ ] Missing permissions are detected
- [ ] Malformed input is handled gracefully

## 🎯 Demo Quest: "Vilnius Adventure"

The bot includes a demo quest for testing:

### Stage 1: Cathedral Square
- **Task**: Find monument with three crosses
- **Answer**: Any photo or "found"
- **Points**: 50

### Stage 2: Uzupis Republic  
- **Task**: What year was the republic declared?
- **Answer**: `1997`
- **Points**: 50

### Stage 3: Gediminas Tower
- **Task**: Count windows on main tower
- **Answer**: Any number
- **Points**: 50

## 💡 Next Steps

After testing, you can:
1. Create real events with custom stages
2. Configure PostgreSQL for production
3. Deploy to a server for 24/7 operation
4. Add more advanced features
5. Customize for specific Vilnius locations

## 🆘 Support

If you encounter issues:
1. Check the console output for errors
2. Verify bot token is correct
3. Ensure all dependencies are installed
4. Try restarting the bot
5. Check Telegram bot permissions

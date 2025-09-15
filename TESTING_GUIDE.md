# 🧪 VilniusQuests Bot - Complete Testing Guide

## 🚀 Quick Start Testing

### 1. Check Services
```bash
# Verify all services are running
docker-compose ps

# Expected output:
# - postgres: Up (healthy)
# - redis: Up (healthy)  
# - bot: Running or Restarting
```

### 2. Test Bot Token
Your bot details:
- **Bot Name**: Vilnius_Quests
- **Username**: @Vilnius_QuestsBot  
- **Token**: 7691208605:AAGOxoAdVqD1QJ6PdmcCUoQovvUUf0VowAY

## 📱 Telegram Testing

### **Phase 1: Private Chat Testing**

#### Test 1: Basic Commands
1. **Open Telegram** (mobile or web.telegram.org)
2. **Search**: `@Vilnius_QuestsBot`
3. **Start chat** and send: `/start`

**✅ Expected Result:**
```
🏰 Welcome to VilniusQuests, [Your Name]!

I'm your guide for creating and managing interactive quests in Vilnius! 

🎯 What can I do?
• Create immersive quest events
• Manage teams and scoring
• Track progress in real-time
• Moderate sessions

📝 Quick Start:
1. Use /create_event to create your first quest
2. Add stages with tasks and challenges  
3. Create a session and invite your group
4. Start the adventure!

Type /help for all available commands.
```

#### Test 2: Help Command
**Send**: `/help`

**✅ Expected Result:**
- Detailed command reference
- Categories: Event Management, Stage Management, Session Management
- Admin commands

#### Test 3: Event Creation
**Send**: `/create_event` or click "Create New Event" button

**✅ Expected Flow:**
```
Step 1: Enter title → "My Test Quest"
Step 2: Enter description → "Testing in Vilnius"  
Step 3: Choose mode → "auto"
Step 4: Confirm → "yes"
```

**✅ Expected Result:**
```
🎉 Event Created Successfully!

📋 Event Details:
• ID: #12345
• Title: My Test Quest
• Mode: Auto
• Status: Draft

🏗️ Next Steps:
1. Add stages with /add_stage 12345
2. Configure tasks and challenges
3. Publish when ready
4. Create sessions to start playing!
```

#### Test 4: List Events
**Send**: `/list_events`

**✅ Expected Result:**
- Shows demo events
- Interactive buttons for editing
- Options to create sessions

### **Phase 2: Group Chat Testing**

#### Setup Group
1. **Create** a new Telegram group
2. **Add** @Vilnius_QuestsBot to the group
3. **Make bot admin** (Settings → Edit → Administrators → Add Administrator)
4. **Grant permissions**: Send messages, Delete messages

#### Test 5: Session Management
**In the group, send**: `/session_start`

**✅ Expected Result:**
```
🚀 Quest Session Started!

Group: [Your Group Name]
Quest: Vilnius Adventure (Demo)
Status: Running

🎯 Stage 1: Welcome to Vilnius
Your adventure begins at Cathedral Square. Find the monument with three crosses and send a photo!

💡 Hints available: Use /hint for clues
📊 Progress: Use /status to check your progress
👥 Team: All group members are automatically part of the team

Ready? Let's explore Vilnius! 🏰
```

#### Test 6: Quest Gameplay
**Try these answers in the group:**

**Answer 1**: Type `1997`
**✅ Expected Result:**
```
🎉 Correct Answer by [Your Name]!

✅ Stage Completed: Uzupis Republic
🏆 Points Earned: +50 points
⏱️ Time Bonus: +10 points

📈 Team Progress:
• Total Score: 200 points
• Current Stage: 3/5 - "Gediminas Tower"

🎯 Next Challenge:
Head to Gediminas Tower and count the windows...
```

**Answer 2**: Type `angel`
**✅ Should also work as correct answer**

**Wrong Answer**: Type `wrong`
**✅ Expected Result:**
```
❌ Not quite right, [Your Name]

Attempts remaining: 2
💡 Tip: Think about when Uzupis declared independence

🔍 Need help? Use /hint for a clue (-5 points)
```

#### Test 7: Session Status
**Send**: `/session_status`

**✅ Expected Result:**
```
📊 Session Status

Quest: Vilnius Adventure
Group: [Your Group]
Status: 🟢 Running

📈 Progress:
• Current Stage: 2/5 - "Historical Hunt"
• Completed: Welcome, Cathedral Square
• Next: Uzupis Republic

👥 Team Stats:
• Members: X active players
• Score: XXX points
• Hints used: X/10

⏱️ Timing:
• Started: X minutes ago
• Stage deadline: X minutes remaining
```

## 🔧 Technical Testing

### Test Database Connection
```bash
# Test PostgreSQL
docker-compose exec postgres psql -U vilniusquests_user -d vilniusquests -c "SELECT * FROM connection_test;"

# Expected: Shows test data
```

### Test Bot Components
```bash
# Check bot logs
docker-compose logs --tail=20 bot

# Look for:
# - "✅ Database initialized successfully"
# - "✅ Bot Token configured"
# - Bot polling messages
```

### Test Environment Variables
```bash
# Verify .env is loaded
docker-compose exec bot env | grep BOT_TOKEN

# Should show: BOT_TOKEN=7691208605:...
```

## 🎯 Feature Testing Checklist

### ✅ Core Features
- [ ] Bot responds to `/start`
- [ ] Welcome message shows with buttons
- [ ] `/help` shows command reference
- [ ] Event creation works (4 steps)
- [ ] Inline buttons are clickable
- [ ] Group sessions can be started
- [ ] Quest answers are validated
- [ ] Scoring system works
- [ ] Hints are available
- [ ] Progress tracking updates

### ✅ Interactive Elements
- [ ] "Create New Event" button works
- [ ] "My Events" button shows events
- [ ] "Help" button shows help
- [ ] "Get Hint" button provides hints
- [ ] Navigation buttons work correctly

### ✅ Group Functionality  
- [ ] Bot accepts admin permissions
- [ ] `/session_start` begins quest
- [ ] Multiple users can participate
- [ ] Answers from any user count
- [ ] Team scoring accumulates
- [ ] Status updates show progress

## 🐛 Troubleshooting

### Bot Not Responding
```bash
# 1. Check if services are running
docker-compose ps

# 2. Restart if needed
docker-compose restart bot

# 3. Check logs for errors
docker-compose logs bot
```

### Database Issues
```bash
# Test database connection
docker-compose exec postgres psql -U vilniusquests_user -d vilniusquests

# Reset database if needed
docker-compose down -v
docker-compose up -d
```

### Permission Issues in Groups
1. Remove bot from group
2. Re-add bot as administrator
3. Grant all necessary permissions
4. Try `/session_start` again

## 📊 Expected Test Results

### ✅ Success Indicators
- Bot responds within 1-2 seconds
- All interactive buttons work
- Event creation completes successfully
- Group sessions start properly
- Quest answers are validated correctly
- Database operations work smoothly

### ❌ Failure Signs
- Bot doesn't respond after 30 seconds
- Buttons show "Unknown action"
- Event creation fails or hangs
- Database errors in logs
- Permission denied in groups

## 🎮 Demo Quest Flow

### Complete Test Scenario
```
1. Start: /start → Welcome message
2. Create: /create_event → "Test Quest" → auto → yes
3. Group: Add bot to group → Make admin
4. Session: /session_start → Quest begins
5. Play: Answer "1997" → Next stage
6. Status: /session_status → Progress shown
7. Hint: Click hint button → Clue appears
8. Continue: Complete more stages
```

## 💡 Advanced Testing

### Load Testing
- Create multiple events
- Run multiple group sessions
- Test with several users simultaneously

### Error Testing  
- Try invalid commands
- Test with wrong permissions
- Submit malformed answers

### Integration Testing
- Test all command combinations
- Verify state persistence
- Check data consistency

## 🎯 Ready to Test!

**Start with the simplest test:**
1. Open Telegram
2. Search: @Vilnius_QuestsBot  
3. Send: /start
4. Click buttons and explore!

Your bot is ready and waiting! 🚀

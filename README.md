# VilniusQuests - Interactive City Quest Telegram Bot

A Telegram bot for creating and managing interactive city quests and scavenger hunts. Quest creators can build multi-stage challenges with automatic scoring, hints, timers, and team management. Perfect for city tours, team building events, educational activities, and entertainment.

## 🎯 Features

### For Quest Creators (Admins)
- **Quest Builder**: Multi-step wizard for creating events with customizable stages
- **Rich Content**: Add narratives, questions, images, and hints to each stage
- **Flexible Validation**: Auto-validated text answers or manual review
- **Stage Management**: Edit, reorder, duplicate, and delete stages
- **Import/Export**: Share quests as JSON files between bots
- **Publishing System**: Draft mode with version control
- **Analytics Dashboard**: Track team performance, completion rates, and engagement

### For Players
- **Team Play**: Group chat support with automatic member registration
- **Real-time Scoring**: Points, bonuses, and penalties tracked automatically
- **Hint System**: Progressive hints with configurable delays and penalties
- **Leaderboards**: Multiple ranking modes (score, speed, accuracy)
- **Voting System**: Democratic quest start via text or sticker voting
- **Progress Tracking**: Check team status and remaining stages

### Technical Features
- **Multi-Session Support**: Multiple groups can play the same quest simultaneously
- **Timer Enforcement**: Optional time limits per stage
- **Audit Trail**: Complete logging of admin actions
- **Bug Reporting**: Built-in issue reporting with automatic log collection
- **Docker Deployment**: Production-ready containerized setup
- **PostgreSQL Backend**: Scalable database with full relationship tracking

## 🚀 Quick Start with Docker

### Prerequisites

- Docker and Docker Compose installed
- Telegram bot token from [@BotFather](https://t.me/BotFather)

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd VilniusQuests
   ```

2. **Create your `.env` file**:
   ```bash
   cp env.example .env
   ```

3. **Configure environment variables** in `.env`:
   ```env
   # Required: Get from @BotFather on Telegram
   BOT_TOKEN=your_bot_token_here

   # Database password (change in production!)
   DB_PASSWORD=secure_password_123

   # Optional settings
   APP_DEBUG=false
   LOG_LEVEL=INFO
   ```

4. **Start the application**:
   ```bash
   docker-compose up -d
   ```

5. **Check bot status**:
   ```bash
   docker-compose logs -f bot
   ```

### Getting Your Bot Token

1. Open Telegram and search for [@BotFather](https://t.me/BotFather)
2. Send `/newbot` command
3. Follow the prompts to choose a name and username
4. Copy the token provided (format: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)
5. Paste it into your `.env` file as `BOT_TOKEN`

### Adding Your First Admin

By default, the bot has one hardcoded admin (user ID: 1956170809). To add yourself as admin:

**Option 1: Via Database (Recommended for Production)**
```bash
# Connect to the database
docker-compose exec postgres psql -U vilniusquests_user -d vilniusquests

# Add yourself as admin (get your user_id from bot logs when you send /start)
INSERT INTO audit_log (admin_user_id, action, target_type, details, created_at)
VALUES (YOUR_USER_ID, 'add_admin', 'user', '{"role": "super_admin"}', NOW());
```

**Option 2: Temporarily Change Hardcoded Admin**
Edit `bot/handlers/command_handlers.py` line 34:
```python
heorhi_user_id = YOUR_USER_ID  # Replace with your Telegram user ID
```

## 📱 Using the Bot

### For Quest Creators

1. **Start conversation**: Find your bot in Telegram and send `/start`
2. **Create your first quest**: Use `/create_event` and follow the wizard
3. **Add stages**: Use `/add_stage <event_id>` to add challenges
4. **Publish**: Use `/publish_event <event_id>` when ready
5. **Create session**: Use `/create_session` to start a playable instance

### For Players (Group Chat)

1. **Add bot to group**: Make it admin for full functionality
2. **Start quest**: Admin sends `/session_start` or use voting
3. **Answer questions**: Send text answers directly to the chat
4. **Get hints**: Type "hint" or use `/hint` command
5. **Check progress**: Use `/session_status` to see team state

## 📁 Project Structure

```
VilniusQuests/
├── bot/                          # Main bot package
│   ├── telegram_bot.py          # Bot application and handler registration
│   ├── handlers/                # Message and command handlers
│   │   ├── command_handlers.py  # /start, /help, /create_event, etc.
│   │   ├── message_handlers.py  # Text, photo, document processing
│   │   ├── import_export_commands.py # Quest import/export
│   │   └── callbacks/           # Modular callback handlers (83 handlers)
│   │       ├── __init__.py      # Central dispatcher
│   │       ├── navigation_callbacks.py    # Help, back, bug reports
│   │       ├── voting_callbacks.py        # Quest voting system
│   │       ├── import_export_callbacks.py # Quest import/export UI
│   │       ├── analytics_callbacks.py     # Analytics & leaderboards
│   │       ├── session_callbacks.py       # Session lifecycle
│   │       ├── event_callbacks.py         # Event CRUD operations
│   │       └── stage_callbacks.py         # Stage management
│   ├── database/                # Database layer
│   │   ├── models.py            # SQLAlchemy models (10 tables)
│   │   └── db_manager.py        # Database operations (80+ methods)
│   └── services/                # Business logic services
│       └── player_service.py    # Player management utilities
├── run_bot.py                   # Bot entry point
├── docker-compose.yml           # Docker orchestration
├── Dockerfile                   # Bot container configuration
├── requirements.txt             # Python dependencies
├── requirements-dev.txt         # Development dependencies
├── env.example                  # Environment variables template
├── init-db.sql                  # Database initialization script
├── docs/                        # Design notes, feature checklist, testing plan
├── logs/                        # Application logs
├── uploads/                     # Uploaded stage images
└── temp/                        # Temporary files (imports, etc.)
```

## 🐳 Docker Commands

### Start Services
```bash
# Start all services in background
docker-compose up -d

# Start and view logs
docker-compose up

# Start specific service
docker-compose up -d bot
```

### Stop Services
```bash
# Stop all services
docker-compose down

# Stop and remove volumes (⚠️ deletes data)
docker-compose down -v
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f bot
docker-compose logs -f postgres

# Last 100 lines
docker-compose logs --tail=100 bot
```

### Restart Services
```bash
# Restart after code changes
docker-compose restart bot

# Rebuild after dependency changes
docker-compose up -d --build
```

### Database Access
```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U vilniusquests_user -d vilniusquests

# Backup database
docker-compose exec postgres pg_dump -U vilniusquests_user vilniusquests > backup.sql

# Restore database
cat backup.sql | docker-compose exec -T postgres psql -U vilniusquests_user -d vilniusquests
```

### Debugging
```bash
# Enter bot container
docker-compose exec bot bash

# Enter database container
docker-compose exec postgres bash

# Check container status
docker-compose ps

# View resource usage
docker stats
```

## ⚙️ Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `BOT_TOKEN` | ✅ Yes | - | Telegram bot token from @BotFather |
| `DB_PASSWORD` | ✅ Yes | - | PostgreSQL password |
| `DATABASE_URL` | No | Auto-generated | Full database connection string |
| `APP_DEBUG` | No | `false` | Enable debug mode |
| `LOG_LEVEL` | No | `INFO` | Logging level (DEBUG/INFO/WARNING/ERROR) |
| `APP_NAME` | No | `VilniusQuests` | Application name |
| `APP_VERSION` | No | `1.0.0` | Version number |

### Docker Compose Services

- **postgres**: PostgreSQL 15 database with persistent storage
- **bot**: Python Telegram bot application
- **redis**: Redis cache (optional, for future features)

### Volumes

- `postgres_data`: Database files
- `redis_data`: Redis persistence
- `uploads_data`: User-uploaded images
- `temp_data`: Temporary files
- `./logs`: Application logs (mounted from host)

## 🛠️ Development

### Local Development (Without Docker)

1. **Create virtual environment**:
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS/Linux
   source venv/bin/activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

3. **Set up local PostgreSQL** or use SQLite:
   ```env
   # SQLite for development
   DATABASE_URL=sqlite:///./vilniusquests.db

   # Or local PostgreSQL
   DATABASE_URL=postgresql://user:password@localhost:5432/vilniusquests
   ```

4. **Run the bot**:
   ```bash
   python run_bot.py
   ```

### Code Quality Tools

```bash
# Format code
black bot/ run_bot.py

# Sort imports
isort bot/ run_bot.py

# Lint
flake8 bot/ run_bot.py

# Type checking
mypy bot/ run_bot.py

# Run all checks
black . && isort . && flake8 . && mypy .
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=bot --cov-report=html

# Run specific test file
pytest tests/test_db_manager.py

# Run with verbose output
pytest -v
```

## 📊 Database Schema

### Core Tables

- **events**: Quest definitions (title, description, mode)
- **event_versions**: Immutable published snapshots
- **stages**: Individual quest challenges
- **sessions**: Active quest instances per group
- **teams**: Player groups within sessions
- **attempts**: Player answer submissions
- **scores**: Point tracking with types (base/bonus/penalty)
- **hint_usage**: Hint request history
- **votes**: Player participation votes
- **audit_log**: Admin action tracking

## 🎮 Quest Creation Guide

### Event Creation (4 Steps)
1. **Title**: Quest name (e.g., "Vilnius Old Town Adventure")
2. **Description**: Overview of the quest
3. **Mode**: auto (text answers) / manual (admin review) / mixed
4. **Confirmation**: Review and create

### Stage Creation (8 Steps)
1. **Title**: Stage name (e.g., "Cathedral Square")
2. **Narrative & Question**: Story text and the challenge
3. **Task Type**: auto/manual/mixed
4. **Correct Answers**: Accepted answers (one per line)
5. **Points**: Base score (0-1000)
6. **Hints** (Optional): Semicolon-separated hints
7. **Timer** (Optional): Time limit in minutes
8. **Image** (Optional): Upload stage photo

### Publishing
1. Run `/publish_event <event_id>`
2. System validates (minimum 1 stage, all have answers)
3. Creates immutable version snapshot
4. Ready for session creation

## 🔒 Security Considerations

### Production Deployment

1. **Change default passwords**:
   ```env
   DB_PASSWORD=use_strong_random_password_here
   SECRET_KEY=generate_secure_random_key
   JWT_SECRET=another_secure_random_key
   ```

2. **Disable debug mode**:
   ```env
   APP_DEBUG=false
   LOG_LEVEL=WARNING
   ```

3. **Secure `.env` file**:
   ```bash
   chmod 600 .env
   # Never commit .env to git (already in .gitignore)
   ```

4. **Use secrets management** for cloud deployment:
   - AWS Secrets Manager
   - Docker Swarm secrets
   - Kubernetes secrets

5. **Enable firewall rules**:
   ```bash
   # Only expose necessary ports
   # PostgreSQL: only from bot container
   # Bot: no external ports needed
   ```

## 📝 Available Commands

### Admin Commands (Private Chat)
- `/start` - Show admin menu
- `/help` - Display all commands
- `/create_event` - Create new quest
- `/list_events` - View your quests
- `/add_stage <event_id>` - Add quest stage
- `/edit_stage <event_id> <stage_id>` - Edit stage
- `/list_stages <event_id>` - View all stages
- `/delete_stage <event_id> <stage_id>` - Remove stage
- `/duplicate_stage <event_id> <stage_id>` - Clone stage
- `/publish_event <event_id>` - Publish quest
- `/create_session` - Create playable instance
- `/export_quest <event_id>` - Export to JSON
- `/import_quest` - Import quest from JSON
- `/admin` - Admin dashboard
- `/analytics` - View statistics

### Session Commands (Group Chat)
- `/session_start` - Start quest (admin only)
- `/session_status` - Check team progress
- `/session_end` - End quest (admin only)
- `/join` - Join/create team
- `/hint` - Request hint
- `/leaderboard` - View rankings

### Player Commands (Group Chat)
- `/start` - Join quest and get instructions
- `/help` - Show player help
- Just send answers as text messages!

## 🆘 Troubleshooting

### Bot Not Starting

```bash
# Check logs
docker-compose logs bot

# Common issues:
# 1. Missing BOT_TOKEN in .env
# 2. Database not ready (wait for health check)
# 3. Port 5432 already in use (change in docker-compose.yml)
```

### Database Connection Errors

```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Check database health
docker-compose exec postgres pg_isready -U vilniusquests_user

# Restart database
docker-compose restart postgres
```

### Bot Not Responding

1. Check bot is running: `docker-compose ps`
2. Verify token is correct in `.env`
3. Check Telegram API status: https://status.telegram.org/
4. Restart bot: `docker-compose restart bot`

### Image Upload Fails

1. Check uploads directory exists and is writable
2. Verify file size < 20MB (Telegram limit)
3. Check bot container has disk space: `docker exec vilniusquests-bot df -h`

### Performance Issues

```bash
# Check resource usage
docker stats

# Increase container limits in docker-compose.yml:
services:
  bot:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📞 Support

- **Issues**: Report bugs via GitHub Issues
- **Questions**: Check existing issues or create new discussion
- **Documentation**: See additional docs in repository

## 🎉 Acknowledgments

Built with:
- [python-telegram-bot](https://python-telegram-bot.org/) - Telegram Bot API wrapper
- [SQLAlchemy](https://www.sqlalchemy.org/) - Database ORM
- [PostgreSQL](https://www.postgresql.org/) - Database
- [Docker](https://www.docker.com/) - Containerization

---

**Ready to create amazing city quests!** 🗺️✨

Start with `docker-compose up -d` and send `/start` to your bot in Telegram!

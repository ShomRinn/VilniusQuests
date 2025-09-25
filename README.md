# VilniusQuests Telegram Bot

A Telegram bot for creating and managing quest events and sessions in Vilnius.

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Telegram Bot Token (from @BotFather)

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd VilniusQuests
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   ```bash
   # Copy the example environment file
   cp env.example .env
   
   # Edit .env with your bot token and database settings
   notepad .env  # Windows
   # or
   nano .env     # macOS/Linux
   ```

5. **Run the bot**:
   ```bash
   python run_bot.py
   ```

### Docker Setup (Alternative)

1. **Build and run with Docker**:
   ```bash
   docker-compose up --build
   ```

2. **Or use the provided scripts**:
   ```bash
   # Windows
   rebuild_docker.bat
   
   # PowerShell
   rebuild_docker.ps1
   ```

## 🔧 Database Migration for Admin Roles

### SQLite (Default)
The User table with `is_admin` field will be created automatically when you first run the bot.

### PostgreSQL (Docker)
If you're using PostgreSQL in Docker, you may need to manually add the `is_admin` column:

```sql
-- Connect to your PostgreSQL database and run:
ALTER TABLE users ADD COLUMN is_admin BOOLEAN DEFAULT FALSE;

-- To grant admin access to a specific user (replace USER_ID with actual Telegram user ID):
UPDATE users SET is_admin = TRUE WHERE user_id = USER_ID;
```

### Developer Admin Toggle
For development/testing, use the provided utility script:

```bash
# Check user admin status
python scripts/toggle_admin.py USER_ID --status

# Grant admin access
python scripts/toggle_admin.py USER_ID --on

# Remove admin access  
python scripts/toggle_admin.py USER_ID --off
```

**Note**: The user must interact with the bot first to be created in the database.

## 🐳 Docker & Admin Toggle

### Accessing PostgreSQL Container

When using Docker with PostgreSQL, you can directly access the database to toggle admin status:

1. **Find the PostgreSQL container**:
   ```bash
   docker ps
   ```
   Look for a container with PostgreSQL (usually named something like `vilniusquests_postgres` or similar).

2. **Access the PostgreSQL container**:
   ```bash
   docker exec -it <pg_container_name> psql -U vilniusquests_user -d vilniusquests
   ```
   
   Replace `<pg_container_name>` with the actual container name from step 1.

3. **Grant admin access to a user**:
   ```sql
   UPDATE users SET is_admin = TRUE 
   WHERE user_id = <YOUR_TELEGRAM_ID>;
   ```
   
   Replace `<YOUR_TELEGRAM_ID>` with your actual Telegram user ID.

4. **Verify the change**:
   ```sql
   SELECT user_id, username, is_admin FROM users WHERE user_id = <YOUR_TELEGRAM_ID>;
   ```

5. **Exit PostgreSQL**:
   ```sql
   \q
   ```

### Alternative: Using the Toggle Script

If you prefer not to access the database directly, use the provided script:

```bash
# Make sure the bot has run at least once to create the user
python scripts/toggle_admin.py <YOUR_TELEGRAM_ID> --on

# Check admin status
python scripts/toggle_admin.py <YOUR_TELEGRAM_ID> --status
```

## 📁 Project Structure

```
VilniusQuests/
├── bot/                           # Bot core modules
│   ├── database/                  # Database models and manager
│   │   ├── models.py             # SQLAlchemy models
│   │   └── db_manager.py         # Database operations
│   ├── handlers/                  # Command and message handlers
│   │   ├── command_handlers.py   # Bot commands
│   │   ├── callback_handlers.py # Inline button callbacks
│   │   └── message_handlers.py  # Text message processing
│   ├── i18n.py                   # Internationalization
│   └── telegram_bot.py           # Bot application setup
├── scripts/                       # Utility scripts
│   └── toggle_admin.py           # Admin role management
├── run_bot.py                     # Main entry point
├── requirements.txt               # Production dependencies
├── requirements-dev.txt           # Development dependencies
├── env.example                    # Environment variables template
├── docker-compose.yml             # Docker configuration
├── Dockerfile                     # Docker image definition
└── README.md                      # This file
```

## ⚙️ Configuration

The bot uses environment variables for configuration. Key variables include:

- `BOT_TOKEN`: Telegram bot token (required)
- `DATABASE_URL`: Database connection string (default: SQLite)
- `ADMIN_USER_IDS`: Comma-separated list of admin user IDs (optional)
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)

### Environment Variables

Copy `env.example` to `.env` and configure:

```bash
# Required
BOT_TOKEN=your_telegram_bot_token_here

# Optional
DATABASE_URL=sqlite:///./vilniusquests.db
ADMIN_USER_IDS=123456789,987654321
LOG_LEVEL=INFO
```

### Getting a Bot Token

1. Message @BotFather on Telegram
2. Use `/newbot` command
3. Follow the instructions to create your bot
4. Copy the token to your `.env` file

## 🤖 Bot Commands

### Admin Commands (Private Chat)
- `/start` - Initialize bot
- `/help` - Show available commands
- `/create_event` - Create a new quest event
- `/list_events` - View your events
- `/publish_event <id>` - Publish event for sessions
- `/add_stage <event_id>` - Add stage to event
- `/edit_stage <event_id> <stage_id>` - Edit a stage
- `/list_stages <event_id>` - View event stages
- `/delete_stage <event_id> <stage_id>` - Remove a stage
- `/duplicate_stage <event_id> <stage_id>` - Copy a stage
- `/create_session <event_id>` - Create a session
- `/session_start session:<id>` - Start existing session
- `/session_start event:<id>` - Create and start new session
- `/session_status` - Check session status
- `/set_lang <en|ru>` - Switch language

### Player Commands (Group Chat)
- `join team [name]` - Join or create team
- `hint` - Request hint for current stage
- `progress` - View team progress
- `leaderboard` - View team rankings

## 🛠️ Development

### Install Development Dependencies

```bash
pip install -r requirements-dev.txt
```

### Code Formatting and Linting

```bash
# Format code with black
black .

# Sort imports
isort .

# Lint with flake8
flake8 .

# Type checking with mypy
mypy .
```

### Testing

```bash
# Run all tests
pytest -q

# Run tests with coverage
pytest --cov=bot --cov-report=html

# Run specific test file
pytest tests/test_min_flow.py -v

# Run tests with verbose output
pytest -v
```

### Pre-commit Hooks

Set up pre-commit hooks to automatically format and lint code:

```bash
pre-commit install
```

## 📝 Environment Variables

### Required Variables

- `SECRET_KEY`: A secure secret key for your application
- `DATABASE_URL`: Database connection string

### Optional Variables

- `APP_DEBUG`: Set to `True` for development
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `API_KEY`: External API key if needed

## 🗃️ Database

The application is configured to work with various databases:

- **SQLite** (default for development): `sqlite:///./vilniusquests.db`
- **PostgreSQL**: `postgresql://user:password@localhost:5432/dbname`
- **MySQL**: `mysql://user:password@localhost:3306/dbname`

Update the `DATABASE_URL` in your `.env` file accordingly.

## 🚀 Deployment

### Production Setup

1. Set `APP_DEBUG=False` in your `.env` file
2. Use a production-ready database (PostgreSQL recommended)
3. Set secure values for `SECRET_KEY` and other sensitive variables
4. Configure proper logging levels

### Docker (Optional)

Create a `Dockerfile` for containerized deployment:

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["python", "main.py"]
```

## 📚 Dependencies

### Core Dependencies

- `python-dotenv`: Environment variable management
- `requests`: HTTP library for API calls
- `fastapi`: Modern web framework (optional)
- `sqlalchemy`: Database ORM
- `pydantic`: Data validation

### Development Dependencies

- `pytest`: Testing framework
- `black`: Code formatter
- `flake8`: Linting
- `mypy`: Type checking

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Troubleshooting

### Common Issues

1. **Module not found errors**: Make sure your virtual environment is activated and dependencies are installed
2. **Permission errors**: Check file permissions and ensure you're running with appropriate privileges
3. **Database connection errors**: Verify your `DATABASE_URL` in the `.env` file

### Getting Help

- Check the logs in `app.log` for detailed error information
- Ensure all required environment variables are set
- Verify Python version compatibility (3.8+)

## 📞 Support

For questions or issues, please:
1. Check existing issues in the repository
2. Create a new issue with detailed information
3. Include relevant logs and environment details

# 🔒 Environment Variables Setup

## 🚨 Security Notice

**NEVER commit your `.env` file to version control!** It contains sensitive information like API keys and database passwords.

## 📝 Setup Instructions

### 1. Copy Environment Template
```bash
copy env.example .env
```

### 2. Edit .env File
Open `.env` in your text editor and configure:

```env
# Bot Configuration
BOT_TOKEN=7691208605:AAGOxoAdVqD1QJ6PdmcCUoQovvUUf0VowAY

# PostgreSQL Database
DATABASE_URL=postgresql://vilniusquests_user:your_secure_password@localhost:5432/vilniusquests

# Application Settings
APP_NAME=VilniusQuests
APP_DEBUG=True
APP_PORT=8000

# Security
SECRET_KEY=your_unique_secret_key_here
JWT_SECRET=your_jwt_secret_here

# Logging
LOG_LEVEL=DEBUG
LOG_FILE=app.log
```

### 3. Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `BOT_TOKEN` | Telegram bot token from @BotFather | `1234567890:ABC...` |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://user:pass@host:5432/db` |

### 4. Optional Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_DEBUG` | `False` | Enable debug mode |
| `LOG_LEVEL` | `INFO` | Logging level |
| `SECRET_KEY` | Required | Application secret key |

## 🛡️ Security Best Practices

### 1. Strong Passwords
- Use complex passwords for database
- Generate random secret keys
- Never reuse passwords

### 2. File Permissions
```bash
# Restrict .env file access (Linux/macOS)
chmod 600 .env

# Windows: Right-click → Properties → Security → Advanced
```

### 3. Environment Validation
The bot checks for required variables on startup:
```
❌ BOT_TOKEN not found in environment variables!
💡 Please set BOT_TOKEN in your .env file
```

## 🧪 Testing Configuration

### Verify Setup
```bash
# Test environment loading
py -c "from dotenv import load_dotenv; import os; load_dotenv(); print('✅ Bot token:', 'SET' if os.getenv('BOT_TOKEN') else 'MISSING')"
```

### Run Bot
```bash
py run_bot.py
```

Expected output:
```
✅ Bot Token configured
💾 Database: postgresql://...
🔄 Starting polling...
```

## 🔄 Environment Management

### Development vs Production

#### Development (.env)
```env
APP_DEBUG=True
DATABASE_URL=postgresql://user:pass@localhost:5432/vilniusquests_dev
LOG_LEVEL=DEBUG
```

#### Production (.env.production)
```env
APP_DEBUG=False
DATABASE_URL=postgresql://user:pass@prod-host:5432/vilniusquests
LOG_LEVEL=INFO
BOT_TOKEN=production_bot_token
```

### Load Different Environments
```python
# In code
from dotenv import load_dotenv
load_dotenv('.env.production')  # Load specific env file
```

## ❌ Common Mistakes

### 1. Quotes in .env
```env
# ❌ Wrong - don't use quotes
BOT_TOKEN="1234567890:ABC..."

# ✅ Correct
BOT_TOKEN=1234567890:ABC...
```

### 2. Spaces Around =
```env
# ❌ Wrong
BOT_TOKEN = 1234567890:ABC...

# ✅ Correct
BOT_TOKEN=1234567890:ABC...
```

### 3. Committing .env
```bash
# Make sure .env is in .gitignore
echo ".env" >> .gitignore
```

## 🆘 Troubleshooting

### Bot Won't Start
1. Check `.env` file exists
2. Verify BOT_TOKEN is set
3. Confirm DATABASE_URL format
4. Check file permissions

### Database Connection Fails
1. Verify PostgreSQL is running
2. Check database credentials
3. Test connection manually
4. Confirm database exists

### Environment Not Loading
1. Check `.env` file location (project root)
2. Verify `python-dotenv` is installed
3. Check for syntax errors in `.env`

## 📋 .env Checklist

- [ ] `.env` file created from template
- [ ] BOT_TOKEN configured with your bot token
- [ ] DATABASE_URL set for PostgreSQL
- [ ] File permissions restricted (600)
- [ ] `.env` added to `.gitignore`
- [ ] Required variables validated
- [ ] Bot starts successfully

Your environment is ready! 🎉

# 🐘 PostgreSQL Setup for VilniusQuests Bot

## 📋 Prerequisites

### 1. Install PostgreSQL
- **Windows**: Download from https://www.postgresql.org/download/windows/
- **macOS**: `brew install postgresql`
- **Linux**: `sudo apt-get install postgresql postgresql-contrib`

### 2. Start PostgreSQL Service
```bash
# Windows (as Administrator)
net start postgresql-x64-14

# macOS
brew services start postgresql

# Linux
sudo systemctl start postgresql
```

## 🛠️ Database Setup

### 1. Create Database and User
```sql
-- Connect to PostgreSQL as superuser
psql -U postgres

-- Create database
CREATE DATABASE vilniusquests;

-- Create user
CREATE USER vilniusquests_user WITH ENCRYPTED PASSWORD 'your_secure_password';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE vilniusquests TO vilniusquests_user;

-- Connect to the new database
\c vilniusquests;

-- Grant schema privileges
GRANT ALL ON SCHEMA public TO vilniusquests_user;

-- Exit
\q
```

### 2. Configure Environment Variables

Edit your `.env` file:
```env
# Bot Configuration
BOT_TOKEN=7691208605:AAGOxoAdVqD1QJ6PdmcCUoQovvUUf0VowAY

# PostgreSQL Database
DATABASE_URL=postgresql://vilniusquests_user:your_secure_password@localhost:5432/vilniusquests
```

## 🧪 Test Database Connection

### 1. Test Connection
```bash
# Test PostgreSQL connection
psql -U vilniusquests_user -d vilniusquests -h localhost

# If successful, you should see:
# vilniusquests=>
```

### 2. Verify Bot Setup
```bash
# Test bot with PostgreSQL
py run_bot.py
```

Expected output:
```
🚀 Starting VilniusQuests Telegram Bot...
✅ Bot Token configured
💾 Database: postgresql://vilniusquests_user:***@localhost:5432/vilniusquests
🔄 Starting polling...
```

## 🔧 Alternative Local Setup

### Quick Docker PostgreSQL (Optional)
```bash
# Run PostgreSQL in Docker
docker run --name vilniusquests-postgres \
  -e POSTGRES_DB=vilniusquests \
  -e POSTGRES_USER=vilniusquests_user \
  -e POSTGRES_PASSWORD=your_secure_password \
  -p 5432:5432 \
  -d postgres:14

# Use same DATABASE_URL as above
```

## 🔍 Troubleshooting

### Common Issues

#### 1. "psql: command not found"
- Add PostgreSQL bin directory to PATH
- Windows: `C:\Program Files\PostgreSQL\14\bin`

#### 2. "FATAL: password authentication failed"
- Check username/password in .env file
- Verify user exists: `psql -U postgres -c "\du"`

#### 3. "FATAL: database does not exist"
- Create database: `createdb -U postgres vilniusquests`

#### 4. "asyncpg.exceptions.InvalidAuthorizationSpecificationError"
- Grant proper permissions to user
- Check connection string format

### Connection Testing
```python
# Test script (test_pg_connection.py)
import asyncio
import os
from dotenv import load_dotenv
import asyncpg

load_dotenv()

async def test_connection():
    try:
        database_url = os.getenv('DATABASE_URL')
        conn = await asyncpg.connect(database_url)
        result = await conn.fetchrow('SELECT version()')
        print(f"✅ PostgreSQL connection successful!")
        print(f"📊 Version: {result['version']}")
        await conn.close()
    except Exception as e:
        print(f"❌ Connection failed: {e}")

asyncio.run(test_connection())
```

## 🚀 Production Considerations

### Security
- Use strong passwords
- Enable SSL connections
- Restrict network access
- Regular backups

### Performance
- Configure connection pooling
- Set appropriate `max_connections`
- Monitor database performance
- Regular maintenance

### Environment Variables for Production
```env
# Production settings
DATABASE_URL=postgresql://user:password@prod-host:5432/vilniusquests?sslmode=require
BOT_TOKEN=your_production_bot_token
APP_DEBUG=False
LOG_LEVEL=INFO
```

## 📊 Database Schema

The bot will automatically create these tables:
- `events` - Quest events
- `event_versions` - Published event snapshots
- `stages` - Quest stages/challenges
- `sessions` - Active game instances
- `teams` - Player teams
- `attempts` - Player submissions
- `scores` - Scoring entries
- `hint_usage` - Hint tracking
- `audit_log` - Admin actions

## ✅ Verification Checklist

- [ ] PostgreSQL installed and running
- [ ] Database `vilniusquests` created
- [ ] User `vilniusquests_user` created with permissions
- [ ] `.env` file configured with correct DATABASE_URL
- [ ] Bot dependencies installed (`asyncpg`, `psycopg2-binary`)
- [ ] Connection test successful
- [ ] Bot starts without database errors

Once all items are checked, your bot is ready to use PostgreSQL! 🎉

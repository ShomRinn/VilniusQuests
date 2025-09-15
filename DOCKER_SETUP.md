# 🐳 Docker Setup for VilniusQuests Bot

## 📋 Prerequisites

### 1. Install Docker
- **Windows**: [Docker Desktop for Windows](https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe)
- **macOS**: [Docker Desktop for Mac](https://desktop.docker.com/mac/main/amd64/Docker.dmg)
- **Linux**: [Docker Engine](https://docs.docker.com/engine/install/)

### 2. Install Docker Compose
- Included with Docker Desktop
- Linux: `sudo apt-get install docker-compose-plugin`

## 🚀 Quick Start

### 1. Setup Environment
```bash
# Copy the Docker environment template
copy env.docker .env

# Edit .env with your bot token (if different)
notepad .env
```

### 2. Start Services
```bash
# Build and start all services
docker-compose up --build -d

# Or use the Windows batch script
docker-commands.bat
```

### 3. Verify Setup
```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs -f bot
```

## 🏗️ Architecture

### Services Overview
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Telegram Bot  │    │   PostgreSQL    │    │     Redis       │
│                 │◄──►│                 │    │   (Optional)    │
│   Port: 8000    │    │   Port: 5432    │    │   Port: 6379    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Components

#### Bot Service
- **Image**: Custom (built from Dockerfile)
- **Purpose**: Runs the Telegram bot
- **Dependencies**: PostgreSQL
- **Health Check**: Environment validation

#### PostgreSQL Service  
- **Image**: postgres:15-alpine
- **Purpose**: Main database
- **Data**: Persistent volume
- **Init**: Automatic schema setup

#### Redis Service
- **Image**: redis:7-alpine  
- **Purpose**: Caching (future use)
- **Data**: Persistent volume

## 🔧 Configuration

### Environment Variables (.env)
```env
# Required
BOT_TOKEN=your_bot_token_here
DB_PASSWORD=secure_password_123

# Optional
APP_DEBUG=true
LOG_LEVEL=DEBUG
```

### Docker Compose Override
Create `docker-compose.override.yml` for local customization:
```yaml
version: '3.8'
services:
  bot:
    environment:
      - APP_DEBUG=true
    volumes:
      - ./:/app
```

## 📊 Database Management

### Access Database
```bash
# PostgreSQL shell
docker-compose exec postgres psql -U vilniusquests_user -d vilniusquests

# Or use the batch script
docker-commands.bat
# Choose option 7
```

### Database Operations
```sql
-- List tables
\dt

-- Check test table
SELECT * FROM connection_test;

-- View bot tables (after first run)
SELECT table_name FROM information_schema.tables 
WHERE table_schema = 'public';
```

### Backup/Restore
```bash
# Backup
docker-compose exec postgres pg_dump -U vilniusquests_user vilniusquests > backup.sql

# Restore
docker-compose exec -T postgres psql -U vilniusquests_user vilniusquests < backup.sql
```

## 🔄 Development Workflow

### Local Development
```bash
# Start services
docker-compose up -d

# Develop with live reload (mount code)
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

# View logs
docker-compose logs -f bot

# Stop services
docker-compose down
```

### Testing
```bash
# Run tests in container
docker-compose exec bot python -m pytest

# Test database connection
docker-compose exec bot python test_bot.py
```

## 🔍 Troubleshooting

### Common Issues

#### 1. Port Already in Use
```bash
# Check what's using the port
netstat -ano | findstr :5432

# Stop conflicting services
net stop postgresql-x64-14
```

#### 2. Database Connection Failed
```bash
# Check PostgreSQL logs
docker-compose logs postgres

# Verify database is ready
docker-compose exec postgres pg_isready -U vilniusquests_user
```

#### 3. Bot Won't Start
```bash
# Check bot logs
docker-compose logs bot

# Verify environment variables
docker-compose exec bot env | grep BOT_TOKEN
```

#### 4. Permissions Issues
```bash
# Reset volume permissions
docker-compose down -v
docker volume prune -f
docker-compose up --build -d
```

### Health Checks
```bash
# Check all service health
docker-compose ps

# Manual health check
docker-compose exec bot python -c "print('Bot is healthy!')"
docker-compose exec postgres pg_isready -U vilniusquests_user
```

## 📋 Available Commands

### Docker Compose Commands
```bash
# Start services
docker-compose up -d

# Build and start
docker-compose up --build -d

# Stop services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# View logs
docker-compose logs -f [service_name]

# Execute command in service
docker-compose exec [service] [command]

# Scale services
docker-compose up -d --scale bot=2
```

### Windows Batch Script (docker-commands.bat)
```
1. Build and start services
2. Start services (existing)  
3. Stop services
4. View logs
5. Reset database
6. Shell into bot container
7. Shell into postgres container
8. Exit
```

## 🚀 Production Deployment

### Production Overrides
Create `docker-compose.prod.yml`:
```yaml
version: '3.8'
services:
  bot:
    restart: always
    environment:
      - APP_DEBUG=false
      - LOG_LEVEL=INFO
  
  postgres:
    environment:
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - /var/lib/postgresql/data:/var/lib/postgresql/data
```

### Deploy to Production
```bash
# Production deployment
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# With specific environment
docker-compose --env-file .env.prod up -d
```

## 🔒 Security Considerations

### Environment Security
- Use strong passwords
- Don't commit `.env` files
- Use Docker secrets for production

### Network Security
```yaml
# Custom network with isolation
networks:
  vilniusquests-network:
    driver: bridge
    internal: true  # No external access
```

### Volume Security
```yaml
# Read-only mounts where possible
volumes:
  - ./.env:/app/.env:ro
  - ./logs:/app/logs:rw
```

## ✅ Setup Checklist

- [ ] Docker Desktop installed and running
- [ ] `.env` file configured with bot token
- [ ] Services start successfully: `docker-compose up -d`
- [ ] Bot connects to Telegram: Check logs
- [ ] Database accessible: `docker-compose exec postgres psql -U vilniusquests_user -d vilniusquests`
- [ ] Bot responds in Telegram: Send `/start`
- [ ] All health checks pass: `docker-compose ps`

Your Docker setup is complete! 🎉

## 🆘 Quick Commands Reference

```bash
# Start everything
docker-compose up -d

# View bot logs
docker-compose logs -f bot

# Access database
docker-compose exec postgres psql -U vilniusquests_user -d vilniusquests

# Stop everything
docker-compose down

# Reset everything
docker-compose down -v && docker-compose up --build -d
```

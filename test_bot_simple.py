#!/usr/bin/env python3
"""
Simple test script to verify bot works with PostgreSQL
"""

import os
import sys
import asyncio
import logging
from dotenv import load_dotenv

# Load environment
load_dotenv()

# Add bot directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'bot'))

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_database_connection():
    """Test database connection only."""
    try:
        from database.db_manager import DatabaseManager
        
        # Use localhost since we're connecting from outside Docker
        os.environ['DATABASE_URL'] = 'postgresql://vilniusquests_user:secure_password_123@localhost:5432/vilniusquests'
        
        db_manager = DatabaseManager()
        await db_manager.initialize()
        
        print("✅ Database connection successful!")
        return True
        
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

async def test_bot_token():
    """Test bot token without starting polling."""
    try:
        from telegram import Bot
        
        bot_token = os.getenv('BOT_TOKEN')
        if not bot_token:
            print("❌ BOT_TOKEN not found")
            return False
            
        bot = Bot(bot_token)
        me = await bot.get_me()
        
        print(f"✅ Bot token valid: @{me.username}")
        return True
        
    except Exception as e:
        print(f"❌ Bot token test failed: {e}")
        return False

async def main():
    """Run all tests."""
    print("🧪 Testing VilniusQuests Bot Components")
    print("=" * 50)
    
    # Test database
    print("\n💾 Testing PostgreSQL connection...")
    db_success = await test_database_connection()
    
    # Test bot token
    print("\n🤖 Testing Telegram bot token...")
    bot_success = await test_bot_token()
    
    if db_success and bot_success:
        print("\n🎉 All tests passed!")
        print("✅ PostgreSQL: Connected")
        print("✅ Bot Token: Valid")
        print("✅ Dependencies: Installed")
        print("\n💡 Bot is ready to run in Docker!")
        return True
    else:
        print("\n❌ Some tests failed!")
        return False

if __name__ == '__main__':
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted")
    except Exception as e:
        print(f"❌ Test error: {e}")
        sys.exit(1)

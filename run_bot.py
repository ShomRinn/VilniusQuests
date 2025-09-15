#!/usr/bin/env python3
"""
Run the VilniusQuests Telegram Bot
"""

import os
import sys
import asyncio
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add bot directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'bot'))

# Import and run bot
from telegram_bot import VilniusQuestsBot

async def main():
    """Main async function to run the bot."""
    print("🚀 Starting VilniusQuests Telegram Bot...")
    
    # Check required environment variables
    bot_token = os.getenv('BOT_TOKEN')
    database_url = os.getenv('DATABASE_URL')
    
    if not bot_token:
        print("❌ BOT_TOKEN not found in environment variables!")
        print("💡 Please set BOT_TOKEN in your .env file")
        print("   Example: BOT_TOKEN=your_bot_token_here")
        return 1
    
    if not database_url:
        print("❌ DATABASE_URL not found in environment variables!")
        print("💡 Please set DATABASE_URL in your .env file")
        print("   Example: DATABASE_URL=postgresql://user:password@localhost:5432/vilniusquests")
        return 1
    
    print("✅ Bot Token configured")
    print(f"💾 Database: {database_url}")
    print("🔄 Starting polling...")
    print("\n💡 To test the bot:")
    print("1. Find your bot in Telegram")
    print("2. Send /start to begin")
    print("3. Try creating an event with /create_event")
    print("\n🛑 Press Ctrl+C to stop the bot\n")
    
    bot = VilniusQuestsBot()
    
    # Setup signal handlers for graceful shutdown
    bot.setup_signal_handlers()
    
    try:
        await bot.start()
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user")
    except Exception as e:
        print(f"❌ Bot error: {e}")
        logging.error(f"Bot error: {e}")
        return 1
    
    return 0

def run_bot():
    """Entry point that handles the event loop properly."""
    try:
        # Create new event loop for clean start
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        # Run the main function
        result = loop.run_until_complete(main())
        
        return result
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user")
        return 0
    except Exception as e:
        print(f"❌ Bot startup error: {e}")
        logging.error(f"Bot startup error: {e}")
        return 1
    finally:
        # Clean up the event loop
        try:
            # Cancel any remaining tasks
            pending = asyncio.all_tasks(loop)
            for task in pending:
                task.cancel()
            
            # Wait for tasks to complete cancellation
            if pending:
                loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
                
            loop.close()
        except Exception as e:
            print(f"Warning: Error during cleanup: {e}")

if __name__ == '__main__':
    sys.exit(run_bot())

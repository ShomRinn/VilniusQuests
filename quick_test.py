#!/usr/bin/env python3
"""
Quick test to check if bot token works
"""

import asyncio
import os
from telegram import Bot

async def test_bot_token():
    """Test if the bot token is valid."""
    try:
        # Set token
        token = '7691208605:AAGOxoAdVqD1QJ6PdmcCUoQovvUUf0VowAY'
        
        # Create bot instance
        bot = Bot(token)
        
        # Get bot info
        me = await bot.get_me()
        
        print(f"🤖 Bot connected successfully!")
        print(f"📱 Bot name: {me.first_name}")
        print(f"🆔 Bot username: @{me.username}")
        print(f"🔢 Bot ID: {me.id}")
        
        # Test setting commands
        commands = [
            ("start", "Start using the bot"),
            ("help", "Show help information"),
            ("create_event", "Create a new quest event"),
            ("list_events", "View your events")
        ]
        
        await bot.set_my_commands(commands)
        print("✅ Bot commands configured")
        
        return True
        
    except Exception as e:
        print(f"❌ Bot connection failed: {e}")
        return False

def main():
    """Main test function."""
    print("🧪 Testing Telegram Bot Connection...")
    print("=" * 40)
    
    try:
        success = asyncio.run(test_bot_token())
        
        if success:
            print("\n🎉 Bot is ready for testing!")
            print("\n📱 Testing Instructions:")
            print("1. Find your bot in Telegram")
            print("2. Send /start to begin")
            print("3. Try creating an event")
            print("4. Test in a group chat")
            print("\n🔄 Bot should be running with: py run_bot.py")
        else:
            print("\n❌ Bot connection failed!")
            
    except Exception as e:
        print(f"❌ Test error: {e}")

if __name__ == '__main__':
    main()

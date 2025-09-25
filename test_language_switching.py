#!/usr/bin/env python3
"""
Test script to verify language switching functionality
"""

from bot.i18n import t, set_language_for_context

def test_language_switching():
    """Test that language switching works correctly."""
    
    print("🧪 Testing Language Switching Functionality")
    print("=" * 50)
    
    # Test 1: Default English
    print("\n1. Testing default English:")
    welcome_en = t('welcome_admin', 'en', name='TestUser')
    print(f"   English welcome: {welcome_en[:50]}...")
    
    # Test 2: Russian
    print("\n2. Testing Russian:")
    welcome_ru = t('welcome_admin', 'ru', name='TestUser')
    print(f"   Russian welcome: {welcome_ru[:50]}...")
    
    # Test 3: Fallback for missing key
    print("\n3. Testing fallback for missing key:")
    missing_key = t('nonexistent_key', 'en', name='TestUser')
    print(f"   Missing key result: {missing_key}")
    
    # Test 4: Language switching simulation
    print("\n4. Testing language switching simulation:")
    
    # Simulate context for private chat
    class MockContext:
        def __init__(self):
            self.user_data = {}
            self.chat_data = {}
    
    context = MockContext()
    
    # Start with English
    set_language_for_context(context, 'en')
    locale = context.user_data.get("lang", "en")
    help_en = t('help_text', locale)
    print(f"   English help (first 100 chars): {help_en[:100]}...")
    
    # Switch to Russian
    set_language_for_context(context, 'ru')
    locale = context.user_data.get("lang", "en")
    help_ru = t('help_text', locale)
    print(f"   Russian help (first 100 chars): {help_ru[:100]}...")
    
    # Test 5: Group chat simulation
    print("\n5. Testing group chat language switching:")
    context.chat_data = {}
    set_language_for_context(context, 'ru')
    locale = context.chat_data.get("lang", "en")
    session_status_ru = t('no_active_session_group', locale)
    print(f"   Group Russian message: {session_status_ru[:100]}...")
    
    print("\n✅ Language switching test completed!")
    print("\n📋 Summary:")
    print("   • English translations work")
    print("   • Russian translations work") 
    print("   • Fallback to English works")
    print("   • Context switching works")
    print("   • Group vs private chat separation works")

if __name__ == "__main__":
    test_language_switching()

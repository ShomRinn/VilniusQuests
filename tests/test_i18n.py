"""
Test internationalization functionality.
"""
import pytest
from unittest.mock import Mock

from bot.i18n import t, t_with_context, set_language_for_context, get_language_from_context, TRANSLATIONS


class TestI18n:
    """Test internationalization features."""
    
    def test_translation_keys_exist(self):
        """Test that all required translation keys exist."""
        required_keys = [
            'welcome_message',
            'help_message',
            'access_restricted',
            'event_created',
            'session_created',
            'session_started',
            'error_generic'
        ]
        
        for locale in ['en', 'ru']:
            assert locale in TRANSLATIONS
            for key in required_keys:
                assert key in TRANSLATIONS[locale], f"Missing key '{key}' in locale '{locale}'"
    
    def test_translation_function(self):
        """Test the t() function with different locales."""
        # Test English
        en_text = t('welcome_message', 'en')
        assert en_text is not None
        assert isinstance(en_text, str)
        assert len(en_text) > 0
        
        # Test Russian
        ru_text = t('welcome_message', 'ru')
        assert ru_text is not None
        assert isinstance(ru_text, str)
        assert len(ru_text) > 0
        
        # Test that they're different
        assert en_text != ru_text
    
    def test_translation_fallback(self):
        """Test that missing keys fall back to English."""
        # Test with non-existent key
        fallback_text = t('non_existent_key', 'ru')
        assert fallback_text == 'non_existent_key'  # Should return the key itself
        
        # Test with non-existent locale
        fallback_text = t('welcome_message', 'fr')
        assert fallback_text is not None
        assert isinstance(fallback_text, str)
    
    def test_translation_with_kwargs(self):
        """Test translation with keyword arguments."""
        # Test with formatting
        formatted_text = t('access_restricted_message', 'en', name="Test User")
        assert "Test User" in formatted_text
        
        formatted_text_ru = t('access_restricted_message', 'ru', name="Test User")
        assert "Test User" in formatted_text_ru
    
    def test_context_language_setting(self):
        """Test setting language in context."""
        context = Mock()
        context.chat_data = {}
        context.user_data = {}
        
        # Test setting language for chat
        set_language_for_context(context, 'ru')
        assert context.chat_data['lang'] == 'ru'
        
        # Test setting language for user
        context.chat_data = None
        set_language_for_context(context, 'en')
        assert context.user_data['lang'] == 'en'
    
    def test_context_language_retrieval(self):
        """Test retrieving language from context."""
        context = Mock()
        context.chat_data = {'lang': 'ru'}
        context.user_data = {}
        
        # Test chat data priority
        lang = get_language_from_context(context)
        assert lang == 'ru'
        
        # Test user data fallback
        context.chat_data = {}
        context.user_data = {'lang': 'en'}
        lang = get_language_from_context(context)
        assert lang == 'en'
        
        # Test default fallback
        context.chat_data = {}
        context.user_data = {}
        lang = get_language_from_context(context)
        assert lang == 'en'  # Default locale
    
    def test_t_with_context(self):
        """Test t_with_context function."""
        context = Mock()
        context.chat_data = {'lang': 'ru'}
        context.user_data = {}
        
        # Test with context language
        text = t_with_context('welcome_message', context)
        assert text is not None
        assert isinstance(text, str)
        
        # Test with kwargs
        text = t_with_context('access_restricted_message', context, name="Test")
        assert "Test" in text
    
    def test_all_locales_have_same_keys(self):
        """Test that all locales have the same set of keys."""
        en_keys = set(TRANSLATIONS['en'].keys())
        ru_keys = set(TRANSLATIONS['ru'].keys())
        
        # Check that both locales have the same keys
        assert en_keys == ru_keys, f"Key mismatch: EN has {en_keys - ru_keys}, RU has {ru_keys - en_keys}"
    
    def test_translation_quality(self):
        """Test that translations are not empty and contain meaningful content."""
        for locale in ['en', 'ru']:
            for key, translation in TRANSLATIONS[locale].items():
                assert isinstance(translation, str), f"Translation for {key} in {locale} is not a string"
                assert len(translation.strip()) > 0, f"Translation for {key} in {locale} is empty"
                assert translation != key, f"Translation for {key} in {locale} is not translated (same as key)"
    
    def test_special_characters(self):
        """Test that translations handle special characters correctly."""
        # Test with emojis and special characters
        for locale in ['en', 'ru']:
            for key, translation in TRANSLATIONS[locale].items():
                # Should not raise any encoding errors
                try:
                    encoded = translation.encode('utf-8')
                    decoded = encoded.decode('utf-8')
                    assert decoded == translation
                except UnicodeError:
                    pytest.fail(f"Unicode error in translation for {key} in {locale}")
    
    def test_placeholder_handling(self):
        """Test that placeholders in translations are handled correctly."""
        # Test with various placeholder patterns
        test_cases = [
            ('access_restricted_message', {'name': 'Test User'}),
            ('session_created', {'session_id': 123, 'event_title': 'Test Event'}),
        ]
        
        for key, kwargs in test_cases:
            if key in TRANSLATIONS['en']:
                # Test English
                try:
                    result = t(key, 'en', **kwargs)
                    assert isinstance(result, str)
                    assert len(result) > 0
                except (KeyError, ValueError) as e:
                    pytest.fail(f"Error formatting {key} in English: {e}")
                
                # Test Russian
                try:
                    result = t(key, 'ru', **kwargs)
                    assert isinstance(result, str)
                    assert len(result) > 0
                except (KeyError, ValueError) as e:
                    pytest.fail(f"Error formatting {key} in Russian: {e}")

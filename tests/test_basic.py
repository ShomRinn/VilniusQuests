"""
Basic tests to verify the test setup works.
"""
import pytest
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from bot.database.db_manager import DatabaseManager
from bot.i18n import t, TRANSLATIONS


class TestBasic:
    """Basic tests to verify the setup works."""
    
    def test_imports_work(self):
        """Test that we can import the main modules."""
        from bot.database.models import User, Event, Session
        from bot.handlers.command_handlers import create_event_command
        from bot.handlers.callback_handlers import button_callback
        from bot.telegram_bot import TelegramBot
        
        # If we get here, imports work
        assert True
    
    def test_database_manager_creation(self):
        """Test that we can create a database manager."""
        db_manager = DatabaseManager()
        assert db_manager is not None
        assert hasattr(db_manager, 'initialize')
        assert hasattr(db_manager, 'create_event')
        assert hasattr(db_manager, 'ensure_user')
    
    def test_i18n_basic(self):
        """Test that i18n module works."""
        # Test that we have translations
        assert 'en' in TRANSLATIONS
        assert 'ru' in TRANSLATIONS
        
        # Test basic translation
        en_text = t('welcome_message', 'en')
        assert isinstance(en_text, str)
        assert len(en_text) > 0
        
        ru_text = t('welcome_message', 'ru')
        assert isinstance(ru_text, str)
        assert len(ru_text) > 0
    
    def test_temp_db_fixture(self, temp_db):
        """Test that the temp_db fixture works."""
        assert temp_db is not None
        
        # Test basic database operations
        user = temp_db.ensure_user(123456789, "test_user")
        assert user is not None
        assert user.user_id == 123456789
        assert user.username == "test_user"
    
    def test_admin_operations(self, temp_db):
        """Test admin operations."""
        user_id = 123456789
        
        # Ensure user exists
        user = temp_db.ensure_user(user_id, "test_admin")
        assert user is not None
        
        # Set as admin
        temp_db.set_admin(user_id, True)
        assert temp_db.is_admin(user_id) is True
        
        # Remove admin
        temp_db.set_admin(user_id, False)
        assert temp_db.is_admin(user_id) is False
    
    def test_event_creation(self, temp_db):
        """Test event creation."""
        creator_id = 123456789
        temp_db.ensure_user(creator_id, "test_creator")
        
        event = temp_db.create_event(
            title="Test Event",
            description="A test event",
            mode="auto",
            creator_id=creator_id
        )
        
        assert event is not None
        assert event.title == "Test Event"
        assert event.status == "draft"
    
    def test_session_creation(self, temp_db):
        """Test session creation."""
        creator_id = 123456789
        temp_db.ensure_user(creator_id, "test_creator")
        
        # Create and publish event
        event = temp_db.create_event(
            title="Test Event",
            description="A test event",
            mode="auto",
            creator_id=creator_id
        )
        temp_db.publish_event(event.id)
        
        # Create session
        session = temp_db.create_session_from_event(
            event_id=event.id,
            chat_id=-1001234567890,
            creator_id=creator_id
        )
        
        assert session is not None
        assert session.status == "ready"

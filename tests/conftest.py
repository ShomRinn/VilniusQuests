"""
Test configuration and fixtures for VilniusQuests bot tests.
"""
import pytest
import tempfile
import os
from pathlib import Path
from unittest.mock import Mock, AsyncMock
from telegram import Update, User, Chat, Message, CallbackQuery
from telegram.ext import Application

from bot.database.db_manager import DatabaseManager
from bot.database.models import Base


@pytest.fixture
def temp_db():
    """Create a temporary SQLite database for testing."""
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp_file:
        db_path = tmp_file.name
    
    # Create database manager with temp database
    db_manager = DatabaseManager()
    db_manager.database_url = f"sqlite:///{db_path}"
    db_manager.initialize()
    
    yield db_manager
    
    # Cleanup
    db_manager.close()
    os.unlink(db_path)


@pytest.fixture
def admin_user():
    """Create a mock admin user."""
    return Mock(
        id=123456789,
        username="test_admin",
        first_name="Test Admin"
    )


@pytest.fixture
def regular_user():
    """Create a mock regular user."""
    return Mock(
        id=987654321,
        username="test_user",
        first_name="Test User"
    )


@pytest.fixture
def group_chat():
    """Create a mock group chat."""
    return Mock(
        id=-1001234567890,
        type="group",
        title="Test Quest Group"
    )


@pytest.fixture
def private_chat():
    """Create a mock private chat."""
    return Mock(
        id=123456789,
        type="private"
    )


@pytest.fixture
def mock_message():
    """Create a mock Telegram message."""
    return Mock(
        message_id=1,
        text="/test",
        reply_text=AsyncMock(),
        edit_text=AsyncMock()
    )


@pytest.fixture
def mock_update(admin_user, private_chat, mock_message):
    """Create a mock Telegram Update."""
    update = Mock(spec=Update)
    update.effective_user = admin_user
    update.effective_chat = private_chat
    update.message = mock_message
    update.callback_query = None
    return update


@pytest.fixture
def mock_group_update(admin_user, group_chat, mock_message):
    """Create a mock Telegram Update for group chat."""
    update = Mock(spec=Update)
    update.effective_user = admin_user
    update.effective_chat = group_chat
    update.message = mock_message
    update.callback_query = None
    return update


@pytest.fixture
def mock_context():
    """Create a mock Telegram context."""
    context = Mock()
    context.user_data = {}
    context.chat_data = {}
    context.args = []
    context.bot = Mock()
    return context


@pytest.fixture
def mock_application():
    """Create a mock Telegram Application."""
    app = Mock(spec=Application)
    app.bot = Mock()
    return app


@pytest.fixture
def sample_event_data():
    """Sample event data for testing."""
    return {
        "title": "Test Quest Event",
        "description": "A test quest for validation",
        "mode": "auto"
    }


@pytest.fixture
def sample_stage_data():
    """Sample stage data for testing."""
    return {
        "title": "Test Stage",
        "description": "A test stage",
        "question": "What is the answer?",
        "answer": "test_answer",
        "hints": ["Hint 1", "Hint 2"]
    }

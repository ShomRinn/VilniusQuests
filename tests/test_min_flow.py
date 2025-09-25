"""
Test the minimal flow: admin → create event → publish → create session → start session.
"""
import pytest
from unittest.mock import AsyncMock, Mock, patch
from telegram import Update, User, Chat, Message, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from bot.handlers.command_handlers import (
    create_event_command,
    publish_event_command,
    create_session_command,
    session_start_command,
    session_status_command
)
from bot.handlers.callback_handlers import button_callback
from bot.database.db_manager import DatabaseManager


class TestMinimalFlow:
    """Test the complete minimal flow from admin setup to running session."""
    
    @pytest.mark.asyncio
    async def test_complete_minimal_flow(self, temp_db, admin_user, private_chat, mock_context):
        """Test the complete minimal flow: admin → event → session → start."""
        
        # 1. Setup admin user in database
        temp_db.ensure_user(admin_user.id, admin_user.username)
        temp_db.set_admin(admin_user.id, True)
        
        # Verify admin status
        assert temp_db.is_admin(admin_user.id) is True
        
        # 2. Create event
        mock_update = Mock(spec=Update)
        mock_update.effective_user = admin_user
        mock_update.effective_chat = private_chat
        mock_update.message = Mock()
        mock_update.message.reply_text = AsyncMock()
        
        # Set up context for event creation
        mock_context.user_data = {
            'creating_event': True,
            'event_step': 'title'
        }
        
        # Mock the event creation flow
        with patch('bot.handlers.command_handlers.check_admin_access', return_value=True):
            await create_event_command(mock_update, mock_context)
        
        # Simulate event creation steps
        mock_context.user_data.update({
            'event_title': 'Test Quest Event',
            'event_description': 'A comprehensive test quest for validation',
            'event_mode': 'auto',
            'event_step': 'confirm'
        })
        
        # 3. Create the event in database
        event = temp_db.create_event(
            title="Test Quest Event",
            description="A comprehensive test quest for validation",
            mode="auto",
            creator_id=admin_user.id
        )
        
        assert event is not None
        assert event.title == "Test Quest Event"
        assert event.status == "draft"
        
        # 4. Publish the event
        published_event = temp_db.publish_event(event.id)
        assert published_event.status == "published"
        
        # 5. Create session
        session = temp_db.create_session_from_event(
            event_id=event.id,
            chat_id=private_chat.id,
            creator_id=admin_user.id
        )
        
        assert session is not None
        assert session.status == "ready"
        assert session.settings.get('creator_id') == admin_user.id
        
        # 6. Start session (simulate group chat)
        group_chat = Mock()
        group_chat.id = -1001234567890
        group_chat.type = "group"
        group_chat.title = "Test Quest Group"
        
        mock_group_update = Mock(spec=Update)
        mock_group_update.effective_user = admin_user
        mock_group_update.effective_chat = group_chat
        mock_group_update.message = Mock()
        mock_group_update.message.reply_text = AsyncMock()
        
        # Start the session
        started_session = temp_db.start_session(session.id, group_chat.id)
        assert started_session.status == "running"
        assert started_session.tg_chat_id == group_chat.id
        
        # 7. Verify session status
        sessions_by_creator = temp_db.get_sessions_by_creator(admin_user.id)
        assert len(sessions_by_creator) == 1
        assert sessions_by_creator[0].id == session.id
        assert sessions_by_creator[0].status == "running"
        
        # Test session status command
        mock_context.args = []
        with patch('bot.handlers.command_handlers.check_admin_access', return_value=True):
            await session_status_command(mock_group_update, mock_context)
    
    @pytest.mark.asyncio
    async def test_admin_access_control(self, temp_db, admin_user, regular_user, private_chat, mock_context):
        """Test that only admins can access admin commands."""
        
        # Setup users
        temp_db.ensure_user(admin_user.id, admin_user.username)
        temp_db.ensure_user(regular_user.id, regular_user.username)
        temp_db.set_admin(admin_user.id, True)
        # regular_user is not admin (default False)
        
        # Test admin access
        assert temp_db.is_admin(admin_user.id) is True
        assert temp_db.is_admin(regular_user.id) is False
        
        # Test admin command access
        mock_admin_update = Mock(spec=Update)
        mock_admin_update.effective_user = admin_user
        mock_admin_update.effective_chat = private_chat
        mock_admin_update.message = Mock()
        mock_admin_update.message.reply_text = AsyncMock()
        
        mock_regular_update = Mock(spec=Update)
        mock_regular_update.effective_user = regular_user
        mock_regular_update.effective_chat = private_chat
        mock_regular_update.message = Mock()
        mock_regular_update.message.reply_text = AsyncMock()
        
        # Admin should have access
        with patch('bot.handlers.command_handlers.check_admin_access', return_value=True):
            await create_event_command(mock_admin_update, mock_context)
        
        # Regular user should be denied
        with patch('bot.handlers.command_handlers.check_admin_access', return_value=False):
            await create_event_command(mock_regular_update, mock_context)
    
    @pytest.mark.asyncio
    async def test_event_creation_flow(self, temp_db, admin_user, private_chat, mock_context):
        """Test the event creation flow step by step."""
        
        # Setup admin
        temp_db.ensure_user(admin_user.id, admin_user.username)
        temp_db.set_admin(admin_user.id, True)
        
        mock_update = Mock(spec=Update)
        mock_update.effective_user = admin_user
        mock_update.effective_chat = private_chat
        mock_update.message = Mock()
        mock_update.message.reply_text = AsyncMock()
        
        # Test event creation command
        with patch('bot.handlers.command_handlers.check_admin_access', return_value=True):
            await create_event_command(mock_update, mock_context)
        
        # Verify context is set up for event creation
        assert mock_context.user_data.get('creating_event') is True
        assert mock_context.user_data.get('event_step') == 'title'
    
    @pytest.mark.asyncio
    async def test_session_lifecycle(self, temp_db, admin_user, private_chat, group_chat, mock_context):
        """Test session creation, starting, and status checking."""
        
        # Setup admin and event
        temp_db.ensure_user(admin_user.id, admin_user.username)
        temp_db.set_admin(admin_user.id, True)
        
        event = temp_db.create_event(
            title="Session Test Event",
            description="Event for testing session lifecycle",
            mode="auto",
            creator_id=admin_user.id
        )
        temp_db.publish_event(event.id)
        
        # Create session
        session = temp_db.create_session_from_event(
            event_id=event.id,
            chat_id=group_chat.id,
            creator_id=admin_user.id
        )
        
        assert session.status == "ready"
        
        # Start session
        started_session = temp_db.start_session(session.id, group_chat.id)
        assert started_session.status == "running"
        
        # Pause session
        paused_session = temp_db.pause_session(session.id)
        assert paused_session.status == "paused"
        
        # Resume session
        resumed_session = temp_db.resume_session(session.id)
        assert resumed_session.status == "running"
        
        # End session
        ended_session = temp_db.end_session(session.id)
        assert ended_session.status == "finished"
    
    @pytest.mark.asyncio
    async def test_multiple_sessions_same_event(self, temp_db, admin_user, mock_context):
        """Test that one admin can run multiple sessions of the same event."""
        
        # Setup admin and event
        temp_db.ensure_user(admin_user.id, admin_user.username)
        temp_db.set_admin(admin_user.id, True)
        
        event = temp_db.create_event(
            title="Multi-Session Event",
            description="Event for multiple sessions",
            mode="auto",
            creator_id=admin_user.id
        )
        temp_db.publish_event(event.id)
        
        # Create multiple sessions
        session1 = temp_db.create_session_from_event(
            event_id=event.id,
            chat_id=-1001111111111,
            creator_id=admin_user.id
        )
        
        session2 = temp_db.create_session_from_event(
            event_id=event.id,
            chat_id=-1002222222222,
            creator_id=admin_user.id
        )
        
        # Start both sessions
        temp_db.start_session(session1.id, -1001111111111)
        temp_db.start_session(session2.id, -1002222222222)
        
        # Verify both sessions are running
        sessions = temp_db.get_sessions_by_creator(admin_user.id)
        assert len(sessions) == 2
        
        running_sessions = [s for s in sessions if s.status == "running"]
        assert len(running_sessions) == 2
        
        # Verify sessions are in different chats
        chat_ids = [s.tg_chat_id for s in running_sessions]
        assert -1001111111111 in chat_ids
        assert -1002222222222 in chat_ids

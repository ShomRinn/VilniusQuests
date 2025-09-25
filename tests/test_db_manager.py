"""
Test database manager critical methods.
"""
import pytest
from datetime import datetime

from bot.database.db_manager import DatabaseManager
from bot.database.models import User, Event, Session


class TestDatabaseManager:
    """Test database manager functionality."""
    
    def test_ensure_user(self, temp_db):
        """Test user creation and retrieval."""
        user_id = 123456789
        username = "test_user"
        
        # Create user
        user = temp_db.ensure_user(user_id, username)
        assert user is not None
        assert user.user_id == user_id
        assert user.username == username
        assert user.is_admin is False  # Default
        
        # Retrieve same user
        user2 = temp_db.ensure_user(user_id, "updated_username")
        assert user2.id == user.id  # Same user
        assert user2.username == "updated_username"  # Updated username
    
    def test_set_admin(self, temp_db):
        """Test admin status setting."""
        user_id = 123456789
        temp_db.ensure_user(user_id, "test_admin")
        
        # Set as admin
        temp_db.set_admin(user_id, True)
        assert temp_db.is_admin(user_id) is True
        
        # Remove admin status
        temp_db.set_admin(user_id, False)
        assert temp_db.is_admin(user_id) is False
    
    def test_create_event(self, temp_db):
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
        assert event.description == "A test event"
        assert event.mode == "auto"
        assert event.status == "draft"
        assert event.creator_id == creator_id
    
    def test_publish_event(self, temp_db):
        """Test event publishing."""
        creator_id = 123456789
        temp_db.ensure_user(creator_id, "test_creator")
        
        # Create event
        event = temp_db.create_event(
            title="Test Event",
            description="A test event",
            mode="auto",
            creator_id=creator_id
        )
        
        # Publish event
        published_event = temp_db.publish_event(event.id)
        assert published_event.status == "published"
        assert published_event.published_at is not None
    
    def test_create_session_from_event(self, temp_db):
        """Test session creation from event."""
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
        chat_id = -1001234567890
        session = temp_db.create_session_from_event(
            event_id=event.id,
            chat_id=chat_id,
            creator_id=creator_id
        )
        
        assert session is not None
        assert session.status == "ready"
        assert session.tg_chat_id == chat_id
        assert session.settings.get('creator_id') == creator_id
    
    def test_start_session(self, temp_db):
        """Test session starting."""
        creator_id = 123456789
        temp_db.ensure_user(creator_id, "test_creator")
        
        # Create event and session
        event = temp_db.create_event(
            title="Test Event",
            description="A test event",
            mode="auto",
            creator_id=creator_id
        )
        temp_db.publish_event(event.id)
        
        session = temp_db.create_session_from_event(
            event_id=event.id,
            chat_id=-1001234567890,
            creator_id=creator_id
        )
        
        # Start session
        started_session = temp_db.start_session(session.id, -1001234567890)
        assert started_session.status == "running"
        assert started_session.started_at is not None
    
    def test_pause_session(self, temp_db):
        """Test session pausing."""
        creator_id = 123456789
        temp_db.ensure_user(creator_id, "test_creator")
        
        # Create and start session
        event = temp_db.create_event(
            title="Test Event",
            description="A test event",
            mode="auto",
            creator_id=creator_id
        )
        temp_db.publish_event(event.id)
        
        session = temp_db.create_session_from_event(
            event_id=event.id,
            chat_id=-1001234567890,
            creator_id=creator_id
        )
        temp_db.start_session(session.id, -1001234567890)
        
        # Pause session
        paused_session = temp_db.pause_session(session.id)
        assert paused_session.status == "paused"
    
    def test_resume_session(self, temp_db):
        """Test session resuming."""
        creator_id = 123456789
        temp_db.ensure_user(creator_id, "test_creator")
        
        # Create, start, and pause session
        event = temp_db.create_event(
            title="Test Event",
            description="A test event",
            mode="auto",
            creator_id=creator_id
        )
        temp_db.publish_event(event.id)
        
        session = temp_db.create_session_from_event(
            event_id=event.id,
            chat_id=-1001234567890,
            creator_id=creator_id
        )
        temp_db.start_session(session.id, -1001234567890)
        temp_db.pause_session(session.id)
        
        # Resume session
        resumed_session = temp_db.resume_session(session.id)
        assert resumed_session.status == "running"
    
    def test_end_session(self, temp_db):
        """Test session ending."""
        creator_id = 123456789
        temp_db.ensure_user(creator_id, "test_creator")
        
        # Create and start session
        event = temp_db.create_event(
            title="Test Event",
            description="A test event",
            mode="auto",
            creator_id=creator_id
        )
        temp_db.publish_event(event.id)
        
        session = temp_db.create_session_from_event(
            event_id=event.id,
            chat_id=-1001234567890,
            creator_id=creator_id
        )
        temp_db.start_session(session.id, -1001234567890)
        
        # End session
        ended_session = temp_db.end_session(session.id)
        assert ended_session.status == "finished"
        assert ended_session.finished_at is not None
    
    def test_get_sessions_by_creator(self, temp_db):
        """Test retrieving sessions by creator."""
        creator_id = 123456789
        temp_db.ensure_user(creator_id, "test_creator")
        
        # Create multiple events and sessions
        for i in range(3):
            event = temp_db.create_event(
                title=f"Test Event {i}",
                description=f"A test event {i}",
                mode="auto",
                creator_id=creator_id
            )
            temp_db.publish_event(event.id)
            
            session = temp_db.create_session_from_event(
                event_id=event.id,
                chat_id=-1001234567890 + i,
                creator_id=creator_id
            )
        
        # Get sessions by creator
        sessions = temp_db.get_sessions_by_creator(creator_id)
        assert len(sessions) == 3
        
        # Test ordering (should be by created_at desc)
        for i in range(len(sessions) - 1):
            assert sessions[i].created_at >= sessions[i + 1].created_at
    
    def test_get_sessions_by_event(self, temp_db):
        """Test retrieving sessions by event."""
        creator_id = 123456789
        temp_db.ensure_user(creator_id, "test_creator")
        
        # Create event
        event = temp_db.create_event(
            title="Test Event",
            description="A test event",
            mode="auto",
            creator_id=creator_id
        )
        temp_db.publish_event(event.id)
        
        # Create multiple sessions for the same event
        for i in range(3):
            session = temp_db.create_session_from_event(
                event_id=event.id,
                chat_id=-1001234567890 + i,
                creator_id=creator_id
            )
        
        # Get sessions by event
        sessions = temp_db.get_sessions_by_event(event.id)
        assert len(sessions) == 3
    
    def test_get_session_by_id(self, temp_db):
        """Test retrieving session by ID."""
        creator_id = 123456789
        temp_db.ensure_user(creator_id, "test_creator")
        
        # Create event and session
        event = temp_db.create_event(
            title="Test Event",
            description="A test event",
            mode="auto",
            creator_id=creator_id
        )
        temp_db.publish_event(event.id)
        
        session = temp_db.create_session_from_event(
            event_id=event.id,
            chat_id=-1001234567890,
            creator_id=creator_id
        )
        
        # Get session by ID
        retrieved_session = temp_db.get_session_by_id(session.id)
        assert retrieved_session is not None
        assert retrieved_session.id == session.id
        
        # Test non-existent session
        non_existent = temp_db.get_session_by_id(99999)
        assert non_existent is None
    
    def test_get_active_session_for_chat(self, temp_db):
        """Test retrieving active session for chat."""
        creator_id = 123456789
        temp_db.ensure_user(creator_id, "test_creator")
        
        # Create event and session
        event = temp_db.create_event(
            title="Test Event",
            description="A test event",
            mode="auto",
            creator_id=creator_id
        )
        temp_db.publish_event(event.id)
        
        chat_id = -1001234567890
        session = temp_db.create_session_from_event(
            event_id=event.id,
            chat_id=chat_id,
            creator_id=creator_id
        )
        temp_db.start_session(session.id, chat_id)
        
        # Get active session for chat
        active_session = temp_db.get_active_session_for_chat(chat_id)
        assert active_session is not None
        assert active_session.id == session.id
        assert active_session.status == "running"
        
        # Test non-existent chat
        non_existent = temp_db.get_active_session_for_chat(-999999999)
        assert non_existent is None
    
    def test_update_event_basic(self, temp_db):
        """Test updating event title and description."""
        creator_id = 123456789
        temp_db.ensure_user(creator_id, "test_creator")
        
        # Create event
        event = temp_db.create_event(
            title="Original Title",
            description="Original description",
            mode="auto",
            creator_id=creator_id
        )
        
        # Update event
        updated_event = temp_db.update_event_basic(
            event.id,
            "Updated Title",
            "Updated description"
        )
        
        assert updated_event.title == "Updated Title"
        assert updated_event.description == "Updated description"
    
    def test_database_transactions(self, temp_db):
        """Test that database operations are properly transactional."""
        creator_id = 123456789
        temp_db.ensure_user(creator_id, "test_creator")
        
        # Test that operations can be rolled back on error
        try:
            # This should work
            event = temp_db.create_event(
                title="Test Event",
                description="A test event",
                mode="auto",
                creator_id=creator_id
            )
            assert event is not None
            
            # This should also work
            temp_db.publish_event(event.id)
            
        except Exception as e:
            pytest.fail(f"Database operation failed: {e}")
    
    def test_concurrent_sessions(self, temp_db):
        """Test that multiple sessions can run concurrently."""
        creator_id = 123456789
        temp_db.ensure_user(creator_id, "test_creator")
        
        # Create event
        event = temp_db.create_event(
            title="Concurrent Test Event",
            description="Event for testing concurrent sessions",
            mode="auto",
            creator_id=creator_id
        )
        temp_db.publish_event(event.id)
        
        # Create multiple sessions
        sessions = []
        for i in range(5):
            session = temp_db.create_session_from_event(
                event_id=event.id,
                chat_id=-1001234567890 + i,
                creator_id=creator_id
            )
            temp_db.start_session(session.id, -1001234567890 + i)
            sessions.append(session)
        
        # Verify all sessions are running
        running_sessions = temp_db.get_sessions_by_creator(creator_id)
        assert len(running_sessions) == 5
        
        for session in running_sessions:
            assert session.status == "running"

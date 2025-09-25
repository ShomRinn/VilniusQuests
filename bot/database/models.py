"""
Database models for VilniusQuests bot
"""

from sqlalchemy import Column, Integer, BigInteger, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    """User model for storing user information and admin status."""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False, unique=True)  # Telegram user ID
    username = Column(String(255))  # Telegram username
    first_name = Column(String(255))  # Telegram first name
    is_admin = Column(Boolean, default=False)  # Admin status
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Event(Base):
    """Quest event model."""
    __tablename__ = 'events'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    creator_id = Column(Integer, nullable=False)  # Telegram user ID
    mode = Column(String(20), default='auto')  # auto, manual, mixed
    status = Column(String(20), default='draft')  # draft, published, archived
    settings = Column(JSON)  # Global settings like scoring, deadlines
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    stages = relationship("Stage", back_populates="event", cascade="all, delete-orphan")
    event_versions = relationship("EventVersion", back_populates="event")

class EventVersion(Base):
    """Immutable published versions of events."""
    __tablename__ = 'event_versions'
    
    id = Column(Integer, primary_key=True)
    event_id = Column(Integer, ForeignKey('events.id'), nullable=False)
    version = Column(Integer, nullable=False)
    status = Column(String(20), default='published')
    snapshot_data = Column(JSON)  # Frozen copy of event + stages
    published_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    event = relationship("Event", back_populates="event_versions")
    sessions = relationship("Session", back_populates="event_version")

class Stage(Base):
    """Quest stage model."""
    __tablename__ = 'stages'
    
    id = Column(Integer, primary_key=True)
    event_id = Column(Integer, ForeignKey('events.id'), nullable=False)
    order_index = Column(Integer, nullable=False)
    title = Column(String(255), nullable=False)
    narrative = Column(Text)  # Story/description for players
    task_type = Column(String(50), default='text')  # text, photo, location, etc.
    
    # Validation settings
    correct_answers = Column(JSON)  # List of accepted answers
    validation_rules = Column(JSON)  # Case sensitivity, typo tolerance, etc.
    
    # Materials and media
    materials = Column(JSON)  # Images, files, links attached to stage
    
    # Scoring
    base_points = Column(Integer, default=50)
    scoring_rules = Column(JSON)  # Time bonuses, penalties, etc.
    
    # Hints
    hints = Column(JSON)  # List of hints with penalties
    hint_schedule = Column(JSON)  # Timer-based hint delivery
    
    # Transitions
    success_next_stage = Column(Integer)  # Next stage on success
    fail_action = Column(String(20), default='stay')  # stay, advance, end
    timeout_action = Column(String(20), default='stay')
    
    # Timing
    time_limit = Column(Integer)  # Stage deadline in minutes
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    event = relationship("Event", back_populates="stages")
    attempts = relationship("Attempt", back_populates="stage")

class Session(Base):
    """Quest session model (instance of an event in a group)."""
    __tablename__ = 'sessions'
    
    id = Column(Integer, primary_key=True)
    event_version_id = Column(Integer, ForeignKey('event_versions.id'), nullable=False)
    tg_chat_id = Column(BigInteger, nullable=True)  # Telegram group chat ID (set when session starts)
    name = Column(String(255))
    status = Column(String(20), default='ready')  # ready, running, paused, finished, aborted
    current_stage_index = Column(Integer, default=0)
    
    # Session overrides
    settings = Column(JSON)  # Override event defaults
    
    # Timing
    started_at = Column(DateTime)
    finished_at = Column(DateTime)
    paused_at = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    event_version = relationship("EventVersion", back_populates="sessions")
    teams = relationship("Team", back_populates="session", cascade="all, delete-orphan")
    players = relationship("Player", back_populates="session", cascade="all, delete-orphan")
    attempts = relationship("Attempt", back_populates="session")

class Player(Base):
    """Player model for tracking players in sessions."""
    __tablename__ = 'players'
    
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey('sessions.id'), nullable=False)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=True)  # Can be null initially
    user_id = Column(Integer, nullable=False)  # Telegram user ID
    username = Column(String(255))  # Telegram username
    first_name = Column(String(255))  # Telegram first name
    
    # Player status
    status = Column(String(20), default='active')  # active, inactive, left
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    session = relationship("Session", back_populates="players")
    team = relationship("Team", back_populates="players")

class Team(Base):
    """Team model (usually one per group, but can be multiple)."""
    __tablename__ = 'teams'
    
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey('sessions.id'), nullable=False)
    name = Column(String(255))
    tg_chat_id = Column(BigInteger)  # Same as session for single-team groups
    
    # Team members (JSON list of user IDs)
    members = Column(JSON)
    
    # Current progress
    current_stage_index = Column(Integer, default=0)
    total_score = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    session = relationship("Session", back_populates="teams")
    players = relationship("Player", back_populates="team", cascade="all, delete-orphan")
    attempts = relationship("Attempt", back_populates="team", cascade="all, delete-orphan")
    scores = relationship("Score", back_populates="team", cascade="all, delete-orphan")

class Attempt(Base):
    """Player attempt model."""
    __tablename__ = 'attempts'
    
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey('sessions.id'), nullable=False)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=False)
    stage_id = Column(Integer, ForeignKey('stages.id'), nullable=False)
    user_id = Column(Integer, nullable=False)  # Telegram user ID
    
    # Attempt data
    answer_text = Column(Text)
    media_file_id = Column(String(255))  # Telegram file ID for photos/docs
    location_lat = Column(String(50))
    location_lon = Column(String(50))
    
    # Validation result
    is_correct = Column(Boolean, default=False)
    validation_result = Column(JSON)  # Detailed validation info
    status = Column(String(20), default='pending')  # pending, approved, rejected
    
    # Admin moderation
    reviewed_by = Column(Integer)  # Admin user ID
    admin_comment = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    session = relationship("Session", back_populates="attempts")
    team = relationship("Team", back_populates="attempts")
    stage = relationship("Stage", back_populates="attempts")

class Score(Base):
    """Scoring entries model."""
    __tablename__ = 'scores'
    
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=False)
    stage_id = Column(Integer, ForeignKey('stages.id'))
    
    # Score details
    points = Column(Integer, nullable=False)
    score_type = Column(String(50))  # base, hint_penalty, time_bonus, manual_adjust
    description = Column(String(255))
    
    # Related to specific attempt or admin action
    attempt_id = Column(Integer, ForeignKey('attempts.id'))
    awarded_by = Column(Integer)  # Admin user ID for manual adjustments
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    team = relationship("Team", back_populates="scores")

class HintUsage(Base):
    """Track hint usage."""
    __tablename__ = 'hint_usage'
    
    id = Column(Integer, primary_key=True)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=False)
    stage_id = Column(Integer, ForeignKey('stages.id'), nullable=False)
    hint_index = Column(Integer, nullable=False)  # Which hint (0, 1, 2...)
    
    # Penalty applied
    penalty_points = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)

class AuditLog(Base):
    """Audit trail for admin actions."""
    __tablename__ = 'audit_log'
    
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey('sessions.id'))
    admin_user_id = Column(Integer, nullable=False)
    action = Column(String(100), nullable=False)  # session_start, approve_attempt, etc.
    target_type = Column(String(50))  # session, team, attempt, etc.
    target_id = Column(Integer)
    details = Column(JSON)  # Additional action details
    
    created_at = Column(DateTime, default=datetime.utcnow)

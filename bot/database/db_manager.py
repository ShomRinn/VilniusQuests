"""
Database manager for VilniusQuests bot
"""

import logging
import os
from datetime import datetime

from sqlalchemy import create_engine, func
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import Session, sessionmaker

from .models import (
    Attempt,
    AuditLog,
    Base,
    Event,
    EventVersion,
    HintUsage,
    Score,
)
from .models import Session as Session
from .models import (
    Stage,
    Team,
    Vote,
)

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manage database connections and operations."""

    def __init__(self):
        # Get database URL from environment
        self.database_url = os.getenv("DATABASE_URL")
        if not self.database_url:
            raise ValueError("DATABASE_URL environment variable is required")

        self.engine = None
        self.SessionLocal = None

    async def initialize(self):
        """Initialize database connection and create tables."""
        try:
            # For SQLite, use regular sync engine (async not always needed for small apps)
            if self.database_url.startswith("sqlite"):
                self.engine = create_engine(self.database_url, echo=False)
                self.SessionLocal = sessionmaker(bind=self.engine)
            else:
                # For PostgreSQL, use async engine
                async_url = self.database_url.replace("postgresql://", "postgresql+asyncpg://")
                self.engine = create_async_engine(async_url, echo=False)
                self.SessionLocal = async_sessionmaker(bind=self.engine, class_=AsyncSession)

            # Create tables
            if self.database_url.startswith("sqlite"):
                Base.metadata.create_all(bind=self.engine)
            else:
                async with self.engine.begin() as conn:
                    await conn.run_sync(Base.metadata.create_all)

            logger.info("✅ Database initialized successfully")

        except Exception as e:
            logger.error(f"❌ Database initialization failed: {e}")
            raise

    def get_session(self) -> Session:
        """Get database session."""
        if not self.SessionLocal:
            # Auto-initialize if needed
            logger.warning("Database not initialized, attempting auto-initialization...")
            self.initialize_sync()
        return self.SessionLocal()

    def initialize_sync(self):
        """Synchronous initialization for backward compatibility."""
        try:
            import os

            # Get database URL
            db_url = os.getenv(
                "DATABASE_URL",
                "postgresql://vilniusquests_user:secure_password_123@postgres:5432/vilniusquests",
            )

            # Create engine
            self.engine = create_engine(db_url, echo=False)

            # Create tables
            Base.metadata.create_all(self.engine)

            # Create session factory
            self.SessionLocal = sessionmaker(bind=self.engine)

            logger.info("✅ Database initialized successfully (sync)")

        except Exception as e:
            logger.error(f"❌ Database initialization failed (sync): {e}")
            raise

    # Event operations
    def create_event(
        self, title: str, description: str, creator_id: int, mode: str = "auto"
    ) -> Event:
        """Create a new event."""
        with self.get_session() as session:
            # Validate input
            if not title.strip():
                raise ValueError("Event title cannot be empty")
            if not description.strip():
                raise ValueError("Event description cannot be empty")

            # Check for duplicate title by same creator
            existing_event = (
                session.query(Event)
                .filter(
                    Event.creator_id == creator_id,
                    Event.title == title.strip(),
                    Event.status != "archived",
                )
                .first()
            )

            if existing_event:
                raise ValueError(
                    f"You already have an event titled '{title}'. Please choose a different title."
                )

            # Validate mode
            if mode not in ["auto", "manual", "mixed"]:
                raise ValueError(
                    f"Invalid event mode: {mode}. Must be 'auto', 'manual', or 'mixed'"
                )

            event = Event(
                title=title.strip(),
                description=description.strip(),
                creator_id=creator_id,
                mode=mode,
            )
            session.add(event)
            session.commit()
            session.refresh(event)
            logger.info(f"Created new event '{title}' (ID: {event.id}) by user {creator_id}")
            return event

    def get_events_by_creator(self, creator_id: int):
        """Get all events created by a user."""
        with self.get_session() as session:
            return session.query(Event).filter(Event.creator_id == creator_id).all()

    def get_all_events_for_admin(self):
        """Get all events for admin panel (all events created by any admin)."""
        with self.get_session() as session:
            return (
                session.query(Event)
                .filter(Event.status != "archived")
                .order_by(Event.created_at.desc())
                .all()
            )

    def get_event(self, event_id: int) -> Event:
        """Get event by ID."""
        with self.get_session() as session:
            return session.query(Event).filter(Event.id == event_id).first()

    # Stage operations
    def add_stage(self, event_id: int, title: str, narrative: str, order_index: int) -> Stage:
        """Add a stage to an event."""
        with self.get_session() as session:
            # Validate input
            if not title.strip():
                raise ValueError("Stage title cannot be empty")
            if not narrative.strip():
                raise ValueError("Stage narrative cannot be empty")

            # Check if event exists
            event = session.query(Event).filter(Event.id == event_id).first()
            if not event:
                raise ValueError(f"Event {event_id} not found")

            # Check for duplicate order_index in same event
            existing_stage = (
                session.query(Stage)
                .filter(Stage.event_id == event_id, Stage.order_index == order_index)
                .first()
            )

            if existing_stage:
                raise ValueError(
                    f"A stage with order_index {order_index} already exists in this event"
                )

            # Check for duplicate title in same event
            existing_title = (
                session.query(Stage)
                .filter(Stage.event_id == event_id, Stage.title == title.strip())
                .first()
            )

            if existing_title:
                raise ValueError(
                    f"A stage titled '{title}' already exists in this event. Please choose a different title."
                )

            stage = Stage(
                event_id=event_id,
                title=title.strip(),
                narrative=narrative.strip(),
                order_index=order_index,
            )
            session.add(stage)
            session.commit()
            session.refresh(stage)
            logger.info(
                f"Created new stage '{title}' (ID: {stage.id}) for event {event_id} at order {order_index}"
            )
            return stage

    def get_stages(self, event_id: int):
        """Get all stages for an event."""
        with self.get_session() as session:
            return (
                session.query(Stage)
                .filter(Stage.event_id == event_id)
                .order_by(Stage.order_index)
                .all()
            )

    def get_stage(self, stage_id: int):
        """Get a specific stage by ID."""
        with self.get_session() as session:
            return session.query(Stage).filter(Stage.id == stage_id).first()

    def move_stage_up(self, stage_id: int) -> bool:
        """Move a stage up in the order (decrease order_index)."""
        try:
            with self.get_session() as session:
                # Get the stage to move
                stage = session.query(Stage).filter(Stage.id == stage_id).first()
                if not stage:
                    return False

                # Find the stage directly above it
                prev_stage = (
                    session.query(Stage)
                    .filter(Stage.event_id == stage.event_id, Stage.order_index < stage.order_index)
                    .order_by(Stage.order_index.desc())
                    .first()
                )

                if not prev_stage:
                    return False  # Already at the top

                # Swap order_index values
                stage.order_index, prev_stage.order_index = (
                    prev_stage.order_index,
                    stage.order_index,
                )

                session.commit()
                return True
        except Exception as e:
            logger.error(f"❌ Error moving stage up: {e}")
            return False

    def move_stage_down(self, stage_id: int) -> bool:
        """Move a stage down in the order (increase order_index)."""
        try:
            with self.get_session() as session:
                # Get the stage to move
                stage = session.query(Stage).filter(Stage.id == stage_id).first()
                if not stage:
                    return False

                # Find the stage directly below it
                next_stage = (
                    session.query(Stage)
                    .filter(Stage.event_id == stage.event_id, Stage.order_index > stage.order_index)
                    .order_by(Stage.order_index.asc())
                    .first()
                )

                if not next_stage:
                    return False  # Already at the bottom

                # Swap order_index values
                stage.order_index, next_stage.order_index = (
                    next_stage.order_index,
                    stage.order_index,
                )

                session.commit()
                return True
        except Exception as e:
            logger.error(f"❌ Error moving stage down: {e}")
            return False

    # Session operations
    def create_session(self, event_version_id: int, tg_chat_id: int, name: str = None) -> Session:
        """Create a new quest session."""
        with self.get_session() as session:
            quest_session = Session(
                event_version_id=event_version_id, tg_chat_id=tg_chat_id, name=name
            )
            session.add(quest_session)
            session.commit()
            session.refresh(quest_session)
            return quest_session

    def get_session_by_chat(self, tg_chat_id: int) -> Session:
        """Get active session for a chat."""
        with self.get_session() as session:
            return (
                session.query(Session)
                .filter(
                    Session.tg_chat_id == tg_chat_id,
                    Session.status.in_(["ready", "running", "paused"]),
                )
                .first()
            )

    def get_session_by_id(self, session_id: int) -> Session:
        """Get a session by its ID."""
        with self.get_session() as session:
            return session.query(Session).filter(Session.id == session_id).first()

    def start_session(self, session_id: int):
        """Start a quest session."""
        with self.get_session() as session:
            quest_session = session.query(Session).filter(Session.id == session_id).first()
            if quest_session:
                quest_session.status = "running"
                from datetime import datetime

                quest_session.started_at = datetime.utcnow()
                session.commit()
                return quest_session
        return None

    # Team operations
    def create_team(self, session_id: int, tg_chat_id: int, name: str = None) -> Team:
        """Create a team for a session."""
        with self.get_session() as session:
            team = Team(session_id=session_id, tg_chat_id=tg_chat_id, name=name)
            session.add(team)
            session.commit()
            session.refresh(team)
            return team

    def update_team_members(self, team_id: int, member_ids: list) -> bool:
        """Update team members list."""
        with self.get_session() as session:
            team = session.query(Team).filter(Team.id == team_id).first()
            if team:
                team.members = member_ids
                session.commit()
                return True
            return False

    def get_user_stage_progress(self, session_id: int, user_id: int, stage_id: int) -> dict:
        """Get user's progress on a specific stage."""
        with self.get_session() as session:
            attempt = (
                session.query(Attempt)
                .filter(
                    Attempt.session_id == session_id,
                    Attempt.user_id == user_id,
                    Attempt.stage_id == stage_id,
                    Attempt.is_correct == True,
                )
                .first()
            )

            if attempt:
                return {
                    "completed": True,
                    "score": (
                        attempt.validation_result.get("score", 0)
                        if attempt.validation_result
                        else 0
                    ),
                }
            return {"completed": False, "score": 0}

    def add_individual_score(
        self,
        session_id: int,
        user_id: int,
        stage_id: int,
        points: int,
        score_type: str,
        attempt_id: int = None,
    ) -> bool:
        """Add score for individual player."""
        with self.get_session() as session:
            # Find the team for this session/chat
            team = session.query(Team).filter(Team.session_id == session_id).first()

            if team:
                score = Score(
                    team_id=team.id,
                    stage_id=stage_id,
                    points=points,
                    score_type=score_type,
                    description=f"User {user_id} - {score_type}",
                    attempt_id=attempt_id,
                )
                session.add(score)
                session.commit()
                return True
            return False

    def get_user_total_score(self, session_id: int, user_id: int) -> int:
        """Get total score for a user in a session."""
        with self.get_session() as session:
            # Find scores for this user via attempts
            total = (
                session.query(func.sum(Score.points))
                .join(Attempt)
                .filter(
                    Attempt.session_id == session_id,
                    Attempt.user_id == user_id,
                    Attempt.is_correct == True,
                )
                .scalar()
            )
            return total or 0

    def count_stage_completions(self, session_id: int, stage_id: int) -> int:
        """Count how many players completed a stage."""
        with self.get_session() as session:
            count = (
                session.query(Attempt)
                .filter(
                    Attempt.session_id == session_id,
                    Attempt.stage_id == stage_id,
                    Attempt.is_correct == True,
                )
                .count()
            )
            return count

    def advance_session_stage(self, session_id: int) -> bool:
        """Advance the entire session to the next stage."""
        with self.get_session() as session:
            quest_session = session.query(Session).filter(Session.id == session_id).first()
            if quest_session:
                quest_session.current_stage_index += 1
                session.commit()
                return True
            return False

    def add_team_member(self, session_id: int, tg_chat_id: int, user_id: int) -> bool:
        """Add a member to the group team."""
        with self.get_session() as session:
            team = (
                session.query(Team)
                .filter(Team.session_id == session_id, Team.tg_chat_id == tg_chat_id)
                .first()
            )

            if team:
                members = team.members or []
                if user_id not in members:
                    members.append(user_id)
                    team.members = members
                    session.commit()
                return True
            return False

    def get_team_by_chat(self, session_id: int, tg_chat_id: int) -> Team:
        """Get team for a chat in a session."""
        with self.get_session() as session:
            return (
                session.query(Team)
                .filter(Team.session_id == session_id, Team.tg_chat_id == tg_chat_id)
                .first()
            )

    def get_sessions_by_chat(self, tg_chat_id: int) -> list:
        """Get all sessions for a specific chat."""
        with self.get_session() as session:
            return session.query(Session).filter(Session.tg_chat_id == tg_chat_id).all()

    # Attempt operations
    def create_attempt(
        self,
        session_id: int,
        team_id: int,
        stage_id: int,
        user_id: int,
        answer_text: str = None,
        media_file_id: str = None,
    ) -> Attempt:
        """Create a new attempt."""
        with self.get_session() as session:
            attempt = Attempt(
                session_id=session_id,
                team_id=team_id,
                stage_id=stage_id,
                user_id=user_id,
                answer_text=answer_text,
                media_file_id=media_file_id,
            )
            session.add(attempt)
            session.commit()
            session.refresh(attempt)
            return attempt

    def validate_attempt(self, attempt_id: int, is_correct: bool, validation_result: dict = None):
        """Validate an attempt."""
        with self.get_session() as session:
            attempt = session.query(Attempt).filter(Attempt.id == attempt_id).first()
            if attempt:
                attempt.is_correct = is_correct
                attempt.validation_result = validation_result
                attempt.status = "approved" if is_correct else "rejected"
                session.commit()
                return attempt
        return None

    # Scoring operations
    def add_score(
        self,
        team_id: int,
        points: int,
        score_type: str,
        description: str = None,
        stage_id: int = None,
        attempt_id: int = None,
    ) -> Score:
        """Add score entry."""
        with self.get_session() as session:
            score = Score(
                team_id=team_id,
                stage_id=stage_id,
                points=points,
                score_type=score_type,
                description=description,
                attempt_id=attempt_id,
            )
            session.add(score)

            # Update team total score
            team = session.query(Team).filter(Team.id == team_id).first()
            if team:
                team.total_score += points

            session.commit()
            session.refresh(score)
            return score

    def get_team_score(self, team_id: int) -> int:
        """Get total score for a team."""
        with self.get_session() as session:
            team = session.query(Team).filter(Team.id == team_id).first()
            return team.total_score if team else 0

    # Event versioning operations
    def create_event_version(self, event_id: int) -> "EventVersion":
        """Create a published version of an event."""
        with self.get_session() as session:
            from datetime import datetime

            # Get event and all its stages
            event = session.query(Event).filter(Event.id == event_id).first()
            if not event:
                raise ValueError(f"Event {event_id} not found")

            stages = (
                session.query(Stage)
                .filter(Stage.event_id == event_id)
                .order_by(Stage.order_index)
                .all()
            )

            # Create snapshot data
            snapshot_data = {
                "event": {
                    "id": event.id,
                    "title": event.title,
                    "description": event.description,
                    "mode": event.mode,
                    "creator_id": event.creator_id,
                    "settings": event.settings,
                },
                "stages": [],
            }

            for stage in stages:
                stage_data = {
                    "id": stage.id,
                    "order_index": stage.order_index,
                    "title": stage.title,
                    "narrative": stage.narrative,
                    "task_type": stage.task_type,
                    "correct_answers": stage.correct_answers,
                    "validation_rules": stage.validation_rules,
                    "materials": stage.materials,
                    "base_points": stage.base_points,
                    "scoring_rules": stage.scoring_rules,
                    "hints": stage.hints,
                    "hint_schedule": stage.hint_schedule,
                    "success_next_stage": stage.success_next_stage,
                    "fail_action": stage.fail_action,
                    "timeout_action": stage.timeout_action,
                    "time_limit": stage.time_limit,
                }
                snapshot_data["stages"].append(stage_data)

            # Get next version number
            existing_versions = (
                session.query(EventVersion).filter(EventVersion.event_id == event_id).count()
            )
            version_number = existing_versions + 1

            # Create event version
            event_version = EventVersion(
                event_id=event_id,
                version=version_number,
                status="published",
                snapshot_data=snapshot_data,
                published_at=datetime.utcnow(),
            )

            session.add(event_version)

            # Update event status
            event.status = "published"

            session.commit()
            session.refresh(event_version)

            return event_version

    def get_event_version(self, event_version_id: int) -> "EventVersion":
        """Get event version by ID."""
        with self.get_session() as session:
            return session.query(EventVersion).filter(EventVersion.id == event_version_id).first()

    def get_latest_event_version(self, event_id: int) -> "EventVersion":
        """Get the latest published version of an event."""
        with self.get_session() as session:
            return (
                session.query(EventVersion)
                .filter(EventVersion.event_id == event_id, EventVersion.status == "published")
                .order_by(EventVersion.version.desc())
                .first()
            )

    def get_published_events(self, limit: int = 50, offset: int = 0) -> list:
        """Get all published events with pagination."""
        with self.get_session() as session:
            return (
                session.query(Event)
                .filter(Event.status == "published")
                .order_by(Event.updated_at.desc())
                .offset(offset)
                .limit(limit)
                .all()
            )

    def get_published_event_versions(self, limit: int = 50, offset: int = 0) -> list:
        """Get all published event versions with pagination."""
        with self.get_session() as session:
            return (
                session.query(EventVersion)
                .filter(EventVersion.status == "published")
                .order_by(EventVersion.published_at.desc())
                .offset(offset)
                .limit(limit)
                .all()
            )

    def has_active_sessions(self, event_id: int) -> bool:
        """Check if an event has any active sessions."""
        with self.get_session() as session:
            # Get all event versions for this event
            event_versions = (
                session.query(EventVersion).filter(EventVersion.event_id == event_id).all()
            )
            if not event_versions:
                return False

            # Check if any sessions exist for these versions
            for event_version in event_versions:
                active_sessions = (
                    session.query(Session)
                    .filter(
                        Session.event_version_id == event_version.id,
                        Session.status.in_(["running", "paused", "voting"]),
                    )
                    .count()
                )
                if active_sessions > 0:
                    return True

            return False

    def copy_event(self, event_id: int, new_title: str = None, creator_id: int = None) -> Event:
        """Create a copy of an event with all its stages."""
        with self.get_session() as session:
            from datetime import datetime

            # Get original event
            original_event = session.query(Event).filter(Event.id == event_id).first()
            if not original_event:
                raise ValueError(f"Event {event_id} not found")

            # Create new event
            new_event = Event(
                title=new_title or f"{original_event.title} (Copy)",
                description=original_event.description,
                creator_id=creator_id or original_event.creator_id,
                mode=original_event.mode,
                status="draft",  # Always start as draft
                settings=original_event.settings.copy() if original_event.settings else None,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )

            session.add(new_event)
            session.flush()  # Get the new event ID

            # Copy all stages
            original_stages = (
                session.query(Stage)
                .filter(Stage.event_id == event_id)
                .order_by(Stage.order_index)
                .all()
            )

            for original_stage in original_stages:
                new_stage = Stage(
                    event_id=new_event.id,
                    order_index=original_stage.order_index,
                    title=original_stage.title,
                    narrative=original_stage.narrative,
                    task_type=original_stage.task_type,
                    correct_answers=(
                        original_stage.correct_answers.copy()
                        if original_stage.correct_answers
                        else None
                    ),
                    validation_rules=(
                        original_stage.validation_rules.copy()
                        if original_stage.validation_rules
                        else None
                    ),
                    materials=original_stage.materials.copy() if original_stage.materials else None,
                    base_points=original_stage.base_points,
                    scoring_rules=(
                        original_stage.scoring_rules.copy()
                        if original_stage.scoring_rules
                        else None
                    ),
                    hints=original_stage.hints.copy() if original_stage.hints else None,
                    hint_schedule=(
                        original_stage.hint_schedule.copy()
                        if original_stage.hint_schedule
                        else None
                    ),
                    success_next_stage=original_stage.success_next_stage,
                    fail_action=original_stage.fail_action,
                    timeout_action=original_stage.timeout_action,
                    time_limit=original_stage.time_limit,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow(),
                )
                session.add(new_stage)

            session.commit()
            session.refresh(new_event)

            logger.info(f"Copied event {event_id} to new event {new_event.id}")
            return new_event

    # Enhanced stage operations
    def update_stage_details(
        self,
        stage_id: int,
        task_type: str = None,
        correct_answers: list = None,
        base_points: int = None,
        hints: list = None,
        time_limit: int = None,
    ) -> Stage:
        """Update stage details after creation."""
        with self.get_session() as session:
            stage = session.query(Stage).filter(Stage.id == stage_id).first()
            if not stage:
                raise ValueError(f"Stage {stage_id} not found")

            if task_type:
                stage.task_type = task_type
            if correct_answers:
                stage.correct_answers = correct_answers
            if base_points is not None:
                stage.base_points = base_points
            if hints:
                stage.hints = hints
            if time_limit is not None:
                stage.time_limit = time_limit

            session.commit()
            session.refresh(stage)
            return stage

    def delete_stage(self, stage_id: int) -> bool:
        """Delete a stage and renumber following stages."""
        with self.get_session() as session:
            stage = session.query(Stage).filter(Stage.id == stage_id).first()
            if not stage:
                return False

            event_id = stage.event_id
            order_index = stage.order_index

            # Delete the stage
            session.delete(stage)

            # Renumber following stages
            following_stages = (
                session.query(Stage)
                .filter(Stage.event_id == event_id, Stage.order_index > order_index)
                .all()
            )

            for following_stage in following_stages:
                following_stage.order_index -= 1

            session.commit()
            return True

    def duplicate_stage(self, stage_id: int) -> Stage:
        """Duplicate a stage."""
        with self.get_session() as session:
            original = session.query(Stage).filter(Stage.id == stage_id).first()
            if not original:
                raise ValueError(f"Stage {stage_id} not found")

            # Get current max order_index for the event
            max_order = session.query(Stage).filter(Stage.event_id == original.event_id).count()

            # Create duplicate
            duplicate = Stage(
                event_id=original.event_id,
                order_index=max_order + 1,
                title=f"{original.title} (Copy)",
                narrative=original.narrative,
                task_type=original.task_type,
                correct_answers=original.correct_answers,
                validation_rules=original.validation_rules,
                materials=original.materials,
                base_points=original.base_points,
                scoring_rules=original.scoring_rules,
                hints=original.hints,
                hint_schedule=original.hint_schedule,
                success_next_stage=original.success_next_stage,
                fail_action=original.fail_action,
                timeout_action=original.timeout_action,
                time_limit=original.time_limit,
            )

            session.add(duplicate)
            session.commit()
            session.refresh(duplicate)

            return duplicate

    def validate_event_for_publishing(self, event_id: int) -> dict:
        """Validate if an event is ready for publishing."""
        with self.get_session() as session:
            event = session.query(Event).filter(Event.id == event_id).first()
            if not event:
                return {"valid": False, "errors": ["Event not found"]}

            stages = session.query(Stage).filter(Stage.event_id == event_id).all()

            errors = []
            warnings = []

            # Check if event has title and description
            if not event.title or event.title.strip() == "":
                errors.append("Event must have a title")

            if not event.description or event.description.strip() == "":
                warnings.append("Event has no description")

            # Check if event has at least one stage
            if len(stages) == 0:
                errors.append("Event must have at least one stage")

            # Check each stage
            for stage in stages:
                stage_errors = []

                if not stage.title or stage.title.strip() == "":
                    stage_errors.append(f"Stage {stage.order_index} has no title")

                if not stage.narrative or stage.narrative.strip() == "":
                    stage_errors.append(f"Stage {stage.order_index} has no narrative")

                if not stage.correct_answers or len(stage.correct_answers) == 0:
                    stage_errors.append(f"Stage {stage.order_index} has no correct answers")

                if stage.base_points is None or stage.base_points < 0:
                    stage_errors.append(f"Stage {stage.order_index} has invalid points")

                errors.extend(stage_errors)

            return {
                "valid": len(errors) == 0,
                "errors": errors,
                "warnings": warnings,
                "stage_count": len(stages),
                "has_title": bool(event.title and event.title.strip()),
                "has_description": bool(event.description and event.description.strip()),
                "has_stages": len(stages) > 0,
                "stages_valid": len([e for e in errors if "Stage" in e]) == 0,
            }

    # Session lifecycle operations
    def create_session_from_event(self, event_id: int, chat_id: int, creator_id: int) -> Session:
        """Create a new session from a published event."""
        with self.get_session() as db_session:
            import secrets

            # First, check if the event exists and is published
            event = db_session.query(Event).filter(Event.id == event_id).first()
            if not event:
                raise ValueError(f"Event {event_id} not found")

            if event.status != "published":
                raise ValueError(
                    f"Event {event_id} must be published before creating sessions. Current status: {event.status}"
                )

            # Get latest event version
            event_version = (
                db_session.query(EventVersion)
                .filter(EventVersion.event_id == event_id, EventVersion.status == "published")
                .order_by(EventVersion.version.desc())
                .first()
            )

            if not event_version:
                raise ValueError(f"No published version found for event {event_id}")

            # Generate unique session code
            session_code = secrets.token_urlsafe(8)[:8].upper()

            # Create session
            new_session = Session(
                event_version_id=event_version.id,
                tg_chat_id=chat_id,
                name=f"Session for Event {event_id}",
                status="ready",
                settings={
                    "max_teams": 10,
                    "hint_delay_minutes": 5,
                    "auto_progress": True,
                    "time_limit_per_stage": None,
                    "creator_id": creator_id,  # Store creator_id in settings
                    "session_code": session_code,  # Store session_code in settings
                },
            )

            db_session.add(new_session)
            db_session.commit()
            db_session.refresh(new_session)

            return new_session

    def start_session(self, session_id: int, chat_id: int) -> Session:
        """Start a session in a specific chat."""
        with self.get_session() as session:
            from datetime import datetime

            session_obj = session.query(Session).filter(Session.id == session_id).first()
            if not session_obj:
                raise ValueError(f"Session {session_id} not found")

            session_obj.chat_id = chat_id
            session_obj.status = "running"
            session_obj.started_at = datetime.utcnow()

            session.commit()
            session.refresh(session_obj)

            return session_obj

    def get_active_session_for_chat(self, chat_id: int) -> Session:
        """Get active session for a chat."""
        with self.get_session() as session:
            return (
                session.query(Session)
                .filter(Session.tg_chat_id == chat_id, Session.status.in_(["running", "paused"]))
                .first()
            )

    def pause_session(self, session_id: int) -> bool:
        """Pause a running session."""
        with self.get_session() as session:
            session_obj = session.query(Session).filter(Session.id == session_id).first()
            if not session_obj:
                return False

            session_obj.status = "paused"
            session.commit()
            return True

    def resume_session(self, session_id: int) -> bool:
        """Resume a paused session."""
        with self.get_session() as session:
            session_obj = session.query(Session).filter(Session.id == session_id).first()
            if not session_obj:
                return False

            session_obj.status = "running"
            session.commit()
            return True

    def finish_session(self, session_id: int) -> bool:
        """Finish a session."""
        with self.get_session() as session:
            from datetime import datetime

            session_obj = session.query(Session).filter(Session.id == session_id).first()
            if not session_obj:
                return False

            session_obj.status = "finished"
            session_obj.finished_at = datetime.utcnow()
            session.commit()
            return True

    def update_session_status(self, session_id: int, status: str) -> bool:
        """Update session status."""
        with self.get_session() as session:
            session_obj = session.query(Session).filter(Session.id == session_id).first()
            if not session_obj:
                return False

            session_obj.status = status
            session.commit()
            return True

    def join_team(self, team_id: int, user_id: int) -> bool:
        """Add a user to a team."""
        with self.get_session() as session:
            team = session.query(Team).filter(Team.id == team_id).first()
            if not team:
                return False

            # Check if user is already in a team for this session
            from sqlalchemy import text

            existing_membership = (
                session.query(Team)
                .filter(Team.session_id == team.session_id, text("teams.members::jsonb ? :user_id"))
                .params(user_id=str(user_id))
                .first()
            )

            if existing_membership:
                return False

            # Add user to team members
            if not team.members:
                team.members = []

            if user_id not in team.members:
                team.members = team.members + [user_id]
                session.commit()

            return True

    def get_user_team(self, session_id: int, user_id: int) -> "Team":
        """Get the team a user belongs to in a session."""
        with self.get_session() as session:
            from sqlalchemy import text

            return (
                session.query(Team)
                .filter(Team.session_id == session_id, text("teams.members::jsonb ? :user_id"))
                .params(user_id=str(user_id))
                .first()
            )

    def get_teams(self, session_id: int) -> list:
        """Get all teams in a session."""
        with self.get_session() as session:
            return session.query(Team).filter(Team.session_id == session_id).all()

    def get_team(self, team_id: int) -> "Team":
        """Get a team by ID."""
        with self.get_session() as session:
            return session.query(Team).filter(Team.id == team_id).first()

    def get_sessions(self, limit: int = 50) -> list:
        """Get all sessions, ordered by creation date."""
        with self.get_session() as session:
            return session.query(Session).order_by(Session.created_at.desc()).limit(limit).all()

    # Voting operations
    def add_vote(
        self, session_id: int, user_id: int, vote_type: str, vote_method: str = "button"
    ) -> bool:
        """Add or update a user's vote for quest participation."""
        with self.get_session() as session:
            from database.models import Vote

            # Check if user already voted
            existing_vote = (
                session.query(Vote)
                .filter(Vote.session_id == session_id, Vote.user_id == user_id)
                .first()
            )

            if existing_vote:
                # Update existing vote
                existing_vote.vote_type = vote_type
                existing_vote.vote_method = vote_method
                from datetime import datetime

                existing_vote.created_at = datetime.utcnow()
            else:
                # Create new vote
                vote = Vote(
                    session_id=session_id,
                    user_id=user_id,
                    vote_type=vote_type,
                    vote_method=vote_method,
                )
                session.add(vote)

            session.commit()
            return True

    def get_votes(self, session_id: int) -> list:
        """Get all votes for a session."""
        with self.get_session() as session:
            from database.models import Vote

            return session.query(Vote).filter(Vote.session_id == session_id).all()

    def get_participate_votes(self, session_id: int) -> list:
        """Get all 'participate' votes for a session."""
        with self.get_session() as session:
            from database.models import Vote

            return (
                session.query(Vote)
                .filter(Vote.session_id == session_id, Vote.vote_type == "participate")
                .all()
            )

    def get_vote_stats(self, session_id: int) -> dict:
        """Get voting statistics for a session."""
        with self.get_session() as session:
            from database.models import Vote

            total_votes = session.query(Vote).filter(Vote.session_id == session_id).count()
            participate_votes = (
                session.query(Vote)
                .filter(Vote.session_id == session_id, Vote.vote_type == "participate")
                .count()
            )
            skip_votes = (
                session.query(Vote)
                .filter(Vote.session_id == session_id, Vote.vote_type == "skip")
                .count()
            )

            return {"total": total_votes, "participate": participate_votes, "skip": skip_votes}

    # Advanced scoring operations
    def calculate_stage_score(
        self,
        team_id: int,
        stage_index: int,
        base_points: int,
        stage_start_time,
        attempt_time,
        hint_count: int = 0,
    ) -> dict:
        """Calculate advanced scoring with time bonuses and penalties."""

        # Base scoring
        final_score = base_points
        scoring_details = {
            "base_points": base_points,
            "time_bonus": 0,
            "hint_penalty": 0,
            "streak_bonus": 0,
            "difficulty_multiplier": 1.0,
            "final_score": base_points,
        }

        # Time-based scoring
        if stage_start_time and attempt_time:
            from datetime import timezone

            # Ensure both datetimes have consistent timezone info
            if stage_start_time.tzinfo is None:
                stage_start_time = stage_start_time.replace(tzinfo=timezone.utc)
            if attempt_time.tzinfo is None:
                attempt_time = attempt_time.replace(tzinfo=timezone.utc)

            time_taken = (attempt_time - stage_start_time).total_seconds() / 60  # minutes

            # Time bonus: Full bonus if under 5 min, decreasing to 0 at 30 min
            if time_taken <= 5:
                time_bonus = int(base_points * 0.5)  # 50% bonus for speed
            elif time_taken <= 30:
                time_bonus = int(base_points * 0.5 * (30 - time_taken) / 25)
            else:
                time_bonus = 0

            scoring_details["time_bonus"] = time_bonus
            final_score += time_bonus

        # Hint penalty
        hint_penalty = hint_count * int(base_points * 0.1)  # 10% per hint
        scoring_details["hint_penalty"] = hint_penalty
        final_score -= hint_penalty

        # Streak bonus (check recent attempts)
        with self.get_session() as session:
            team = session.query(Team).filter(Team.id == team_id).first()
            if team:
                # Get last 3 attempts
                recent_attempts = (
                    session.query(Attempt)
                    .filter(Attempt.team_id == team_id, Attempt.stage_index < stage_index)
                    .order_by(Attempt.submitted_at.desc())
                    .limit(3)
                    .all()
                )

                # Check for streak
                consecutive_correct = 0
                for attempt in recent_attempts:
                    if attempt.is_correct:
                        consecutive_correct += 1
                    else:
                        break

                if consecutive_correct >= 2:
                    streak_bonus = int(base_points * 0.2 * consecutive_correct)  # 20% per streak
                    scoring_details["streak_bonus"] = streak_bonus
                    final_score += streak_bonus

        # Ensure minimum score
        final_score = max(final_score, int(base_points * 0.1))  # At least 10% of base
        scoring_details["final_score"] = final_score

        return scoring_details

    def start_stage_timer(
        self, team_id: int, stage_index: int, time_limit_minutes: int = None
    ) -> bool:
        """Start a timer for a team's stage attempt."""
        with self.get_session() as session:
            from datetime import datetime

            # Store timer start in team metadata
            team = session.query(Team).filter(Team.id == team_id).first()
            if not team:
                return False

            if not team.team_metadata:
                team.team_metadata = {}

            timer_data = {
                "stage_start_time": datetime.utcnow().isoformat(),
                "time_limit_minutes": time_limit_minutes,
                "hints_used": 0,
            }

            team.team_metadata[f"stage_{stage_index}_timer"] = timer_data
            session.commit()
            return True

    def get_stage_timer_status(self, team_id: int, stage_index: int) -> dict:
        """Get current timer status for a team's stage."""
        with self.get_session() as session:
            from datetime import datetime, timezone

            team = session.query(Team).filter(Team.id == team_id).first()
            if not team or not team.team_metadata:
                return {"active": False}

            timer_key = f"stage_{stage_index}_timer"
            timer_data = team.team_metadata.get(timer_key)

            if not timer_data:
                return {"active": False}

            start_time = datetime.fromisoformat(timer_data["stage_start_time"])
            # Ensure start_time is timezone-aware
            if start_time.tzinfo is None:
                start_time = start_time.replace(tzinfo=timezone.utc)

            time_limit = timer_data.get("time_limit_minutes")
            current_time = datetime.utcnow().replace(tzinfo=timezone.utc)

            elapsed_minutes = (current_time - start_time).total_seconds() / 60

            status = {
                "active": True,
                "start_time": start_time,
                "elapsed_minutes": elapsed_minutes,
                "hints_used": timer_data.get("hints_used", 0),
            }

            if time_limit:
                remaining_minutes = time_limit - elapsed_minutes
                status.update(
                    {
                        "time_limit_minutes": time_limit,
                        "remaining_minutes": max(0, remaining_minutes),
                        "expired": remaining_minutes <= 0,
                    }
                )

            return status

    def use_hint(self, team_id: int, stage_index: int, hint_index: int) -> dict:
        """Record hint usage and return hint content."""
        with self.get_session() as session:
            pass

            from database.models import EventVersion, HintUsage, Session, Team

            # Update hint count in timer
            team = session.query(Team).filter(Team.id == team_id).first()
            if not team:
                return {"success": False, "error": "Team not found"}

            # Get the actual stage_id from the stage_index
            session_obj = session.query(Session).filter(Session.id == team.session_id).first()
            if not session_obj:
                return {"success": False, "error": "Session not found"}

            event_version = (
                session.query(EventVersion)
                .filter(EventVersion.id == session_obj.event_version_id)
                .first()
            )
            if not event_version:
                return {"success": False, "error": "Event version not found"}

            # Get stage_id from the stage_index
            stages = event_version.snapshot_data["stages"]
            if stage_index >= len(stages):
                return {"success": False, "error": "Stage index out of bounds"}

            stage_id = stages[stage_index]["id"]

            if not team.team_metadata:
                team.team_metadata = {}

            timer_key = f"stage_{stage_index}_timer"
            if timer_key in team.team_metadata:
                team.team_metadata[timer_key]["hints_used"] += 1

            # Log hint usage
            hint_usage = HintUsage(team_id=team_id, stage_id=stage_id, hint_index=hint_index)

            session.add(hint_usage)
            session.commit()

            return {
                "success": True,
                "hints_used": (
                    team.team_metadata[timer_key].get("hints_used", 0)
                    if timer_key in team.team_metadata
                    else 1
                ),
            }

    def get_hints_used(self, team_id: int, stage_index: int) -> int:
        """Get the number of hints used by a team for a specific stage."""
        with self.get_session() as session:
            from database.models import EventVersion, HintUsage, Session, Team

            # Get the actual stage_id from the stage_index
            team = session.query(Team).filter(Team.id == team_id).first()
            if not team:
                return 0

            session_obj = session.query(Session).filter(Session.id == team.session_id).first()
            if not session_obj:
                return 0

            event_version = (
                session.query(EventVersion)
                .filter(EventVersion.id == session_obj.event_version_id)
                .first()
            )
            if not event_version:
                return 0

            # Get stage_id from the stage_index
            stages = event_version.snapshot_data["stages"]
            if stage_index >= len(stages):
                return 0

            stage_id = stages[stage_index]["id"]

            # Count hint usages for this team and stage_id
            hint_count = (
                session.query(HintUsage)
                .filter(HintUsage.team_id == team_id, HintUsage.stage_id == stage_id)
                .count()
            )

            return hint_count

    def get_team_performance_stats(self, team_id: int) -> dict:
        """Get comprehensive team performance statistics."""
        with self.get_session() as session:
            team = session.query(Team).filter(Team.id == team_id).first()
            if not team:
                return {}

            attempts = session.query(Attempt).filter(Attempt.team_id == team_id).all()
            hint_usages = session.query(HintUsage).filter(HintUsage.team_id == team_id).all()

            if not attempts:
                return {
                    "total_attempts": 0,
                    "correct_attempts": 0,
                    "accuracy_rate": 0,
                    "total_hints_used": len(hint_usages),
                    "average_time_per_stage": 0,
                    "current_streak": 0,
                }

            correct_attempts = [a for a in attempts if a.is_correct]

            # Calculate average time per stage
            stage_times = []
            if team.team_metadata:
                from datetime import timezone

                for key, timer_data in team.team_metadata.items():
                    if key.startswith("stage_") and key.endswith("_timer"):
                        start_time = datetime.fromisoformat(timer_data["stage_start_time"])
                        # Ensure start_time is timezone-aware
                        if start_time.tzinfo is None:
                            start_time = start_time.replace(tzinfo=timezone.utc)
                        # Find corresponding correct attempt
                        stage_index = int(key.split("_")[1])
                        correct_attempt = next(
                            (a for a in correct_attempts if a.stage_index == stage_index), None
                        )
                        if correct_attempt:
                            time_taken = (
                                correct_attempt.submitted_at - start_time
                            ).total_seconds() / 60
                            stage_times.append(time_taken)

            # Calculate current streak
            current_streak = 0
            for attempt in reversed(attempts):
                if attempt.is_correct:
                    current_streak += 1
                else:
                    break

            return {
                "total_attempts": len(attempts),
                "correct_attempts": len(correct_attempts),
                "accuracy_rate": len(correct_attempts) / len(attempts) if attempts else 0,
                "total_hints_used": len(hint_usages),
                "average_time_per_stage": sum(stage_times) / len(stage_times) if stage_times else 0,
                "current_streak": current_streak,
                "best_time": min(stage_times) if stage_times else 0,
                "total_score": team.total_score,
            }

    # Stage progression operations
    def advance_team_stage(self, team_id: int) -> bool:
        """Advance a team to the next stage."""
        with self.get_session() as session:
            team = session.query(Team).filter(Team.id == team_id).first()
            if not team:
                return False

            # Get session and event data to check max stages
            session_obj = session.query(Session).filter(Session.id == team.session_id).first()
            event_version = self.get_event_version(session_obj.event_version_id)
            max_stages = len(event_version.snapshot_data["stages"])

            # Increment stage index first
            team.current_stage_index += 1

            if team.current_stage_index >= max_stages:
                # Team has completed all stages
                team.status = "completed"
            else:
                # Start timer for next stage if there is one
                if team.current_stage_index <= max_stages:
                    next_stage = event_version.snapshot_data["stages"][team.current_stage_index - 1]
                    time_limit = next_stage.get("time_limit")
                    if time_limit:
                        self.start_stage_timer(team.id, team.current_stage_index, time_limit)

            session.commit()
            return True

    def record_team_attempt(
        self, team_id: int, stage_index: int, answer: str, is_correct: bool, points_awarded: int = 0
    ) -> "Attempt":
        """Record a team's attempt at a stage."""
        with self.get_session() as session:
            from datetime import datetime, timezone

            # Get team to find session_id
            team = session.query(Team).filter(Team.id == team_id).first()
            if not team:
                raise ValueError(f"Team {team_id} not found")

            # Get the actual stage ID from the event version
            from bot.database.models import EventVersion, Session

            session_obj = session.query(Session).filter(Session.id == team.session_id).first()
            if not session_obj:
                raise ValueError(f"Session {team.session_id} not found")

            event_version = (
                session.query(EventVersion)
                .filter(EventVersion.id == session_obj.event_version_id)
                .first()
            )
            if not event_version:
                raise ValueError(f"Event version {session_obj.event_version_id} not found")

            # Get stages from snapshot data
            stages = event_version.snapshot_data.get("stages", [])
            if stage_index >= len(stages):
                raise ValueError(f"Stage index {stage_index} out of range")

            stage_data = stages[stage_index]
            actual_stage_id = stage_data.get("id")

            attempt = Attempt(
                session_id=team.session_id,
                team_id=team_id,
                stage_id=actual_stage_id,  # Use actual stage ID from event data
                stage_index=stage_index,
                user_id=0,  # We don't track individual users in group quests
                answer_text=answer,
                is_correct=is_correct,
                submitted_at=datetime.utcnow().replace(tzinfo=timezone.utc),
            )

            session.add(attempt)

            # Update team score if correct
            if is_correct and points_awarded > 0:
                team = session.query(Team).filter(Team.id == team_id).first()
                if team:
                    team.total_score += points_awarded

            session.commit()
            session.refresh(attempt)

            return attempt

    def get_team_attempts(self, team_id: int, stage_index: int = None) -> list:
        """Get team's attempts, optionally filtered by stage."""
        with self.get_session() as session:
            query = session.query(Attempt).filter(Attempt.team_id == team_id)

            if stage_index is not None:
                query = query.filter(Attempt.stage_index == stage_index)

            return query.order_by(Attempt.submitted_at.desc()).all()

    # Admin management operations
    def add_admin(self, user_id: int, role: str = "moderator", added_by: int = None) -> bool:
        """Add a user as admin with specific role."""
        with self.get_session() as session:
            from datetime import datetime

            # Check if user is already admin
            existing = (
                session.query(AuditLog)
                .filter(
                    AuditLog.user_id == user_id,
                    AuditLog.action == "admin_role_assigned",
                    AuditLog.metadata.contains({"role": role}),
                )
                .first()
            )

            if existing:
                return False

            # Log admin role assignment
            audit_entry = AuditLog(
                user_id=added_by or user_id,
                action="admin_role_assigned",
                target_type="user",
                target_id=user_id,
                metadata={"role": role, "target_user": user_id, "assigned_by": added_by},
                timestamp=datetime.utcnow(),
            )

            session.add(audit_entry)
            session.commit()
            return True

    def remove_admin(self, user_id: int, removed_by: int) -> bool:
        """Remove admin role from user."""
        with self.get_session() as session:
            from datetime import datetime

            # Log admin role removal
            audit_entry = AuditLog(
                user_id=removed_by,
                action="admin_role_removed",
                target_type="user",
                target_id=user_id,
                metadata={"target_user": user_id, "removed_by": removed_by},
                timestamp=datetime.utcnow(),
            )

            session.add(audit_entry)
            session.commit()
            return True

    def is_admin(self, user_id: int, required_role: str = "moderator") -> bool:
        """Check if user has admin permissions."""
        with self.get_session() as session:
            # Check for admin role assignment
            admin_assignment = (
                session.query(AuditLog)
                .filter(AuditLog.action == "admin_role_assigned", AuditLog.target_id == user_id)
                .order_by(AuditLog.timestamp.desc())
                .first()
            )

            if not admin_assignment:
                return False

            # Check if role was later removed
            role_removal = (
                session.query(AuditLog)
                .filter(
                    AuditLog.action == "admin_role_removed",
                    AuditLog.target_id == user_id,
                    AuditLog.timestamp > admin_assignment.timestamp,
                )
                .first()
            )

            if role_removal:
                return False

            # Check role level (super_admin > admin > moderator)
            role_hierarchy = {"super_admin": 3, "admin": 2, "moderator": 1}
            user_role = admin_assignment.metadata.get("role", "moderator")

            return role_hierarchy.get(user_role, 0) >= role_hierarchy.get(required_role, 1)

    def get_admin_role(self, user_id: int) -> str:
        """Get user's admin role."""
        with self.get_session() as session:
            admin_assignment = (
                session.query(AuditLog)
                .filter(AuditLog.action == "admin_role_assigned", AuditLog.target_id == user_id)
                .order_by(AuditLog.timestamp.desc())
                .first()
            )

            if admin_assignment:
                # Check if role was removed
                role_removal = (
                    session.query(AuditLog)
                    .filter(
                        AuditLog.action == "admin_role_removed",
                        AuditLog.target_id == user_id,
                        AuditLog.timestamp > admin_assignment.timestamp,
                    )
                    .first()
                )

                if not role_removal:
                    return admin_assignment.metadata.get("role", "moderator")

            return None

    # Session moderation operations
    def force_end_session(self, session_id: int, admin_user_id: int, reason: str = None) -> bool:
        """Force end a session (admin action)."""
        with self.get_session() as session:
            from datetime import datetime

            session_obj = session.query(Session).filter(Session.id == session_id).first()
            if not session_obj:
                return False

            session_obj.status = "ended_by_admin"
            session_obj.finished_at = datetime.utcnow()

            # Log admin action
            audit_entry = AuditLog(
                user_id=admin_user_id,
                action="session_force_ended",
                target_type="session",
                target_id=session_id,
                metadata={
                    "reason": reason,
                    "original_status": session_obj.status,
                    "admin_action": True,
                },
                timestamp=datetime.utcnow(),
            )

            session.add(audit_entry)
            session.commit()
            return True

    def reset_team_progress(self, team_id: int, admin_user_id: int, reason: str = None) -> bool:
        """Reset team progress to beginning (admin action)."""
        with self.get_session() as session:
            from datetime import datetime

            team = session.query(Team).filter(Team.id == team_id).first()
            if not team:
                return False

            old_stage = team.current_stage_index
            old_score = team.total_score

            team.current_stage_index = 1
            team.total_score = 0

            # Log admin action
            audit_entry = AuditLog(
                user_id=admin_user_id,
                action="team_progress_reset",
                target_type="team",
                target_id=team_id,
                metadata={
                    "reason": reason,
                    "old_stage": old_stage,
                    "old_score": old_score,
                    "admin_action": True,
                },
                timestamp=datetime.utcnow(),
            )

            session.add(audit_entry)
            session.commit()
            return True

    def disqualify_team(self, team_id: int, admin_user_id: int, reason: str) -> bool:
        """Disqualify a team (admin action)."""
        with self.get_session() as session:
            from datetime import datetime

            team = session.query(Team).filter(Team.id == team_id).first()
            if not team:
                return False

            team.status = "disqualified"

            # Log admin action
            audit_entry = AuditLog(
                user_id=admin_user_id,
                action="team_disqualified",
                target_type="team",
                target_id=team_id,
                metadata={"reason": reason, "admin_action": True},
                timestamp=datetime.utcnow(),
            )

            session.add(audit_entry)
            session.commit()
            return True

    def ban_user(
        self, user_id: int, admin_user_id: int, reason: str, duration_hours: int = None
    ) -> bool:
        """Ban a user from participating (admin action)."""
        with self.get_session() as session:
            from datetime import datetime, timedelta

            expires_at = None
            if duration_hours:
                expires_at = datetime.utcnow() + timedelta(hours=duration_hours)

            # Log ban action
            audit_entry = AuditLog(
                user_id=admin_user_id,
                action="user_banned",
                target_type="user",
                target_id=user_id,
                metadata={
                    "reason": reason,
                    "duration_hours": duration_hours,
                    "expires_at": expires_at.isoformat() if expires_at else None,
                    "admin_action": True,
                },
                timestamp=datetime.utcnow(),
            )

            session.add(audit_entry)
            session.commit()
            return True

    def is_user_banned(self, user_id: int) -> dict:
        """Check if user is currently banned."""
        with self.get_session() as session:
            from datetime import datetime

            # Get latest ban
            ban_entry = (
                session.query(AuditLog)
                .filter(AuditLog.action == "user_banned", AuditLog.target_id == user_id)
                .order_by(AuditLog.timestamp.desc())
                .first()
            )

            if not ban_entry:
                return {"banned": False}

            # Check if ban was lifted
            unban_entry = (
                session.query(AuditLog)
                .filter(
                    AuditLog.action == "user_unbanned",
                    AuditLog.target_id == user_id,
                    AuditLog.timestamp > ban_entry.timestamp,
                )
                .first()
            )

            if unban_entry:
                return {"banned": False}

            # Check if ban expired
            expires_at_str = ban_entry.metadata.get("expires_at")
            if expires_at_str:
                from datetime import datetime

                expires_at = datetime.fromisoformat(expires_at_str)
                if datetime.utcnow() > expires_at:
                    return {"banned": False}

            return {
                "banned": True,
                "reason": ban_entry.metadata.get("reason"),
                "banned_at": ban_entry.timestamp,
                "expires_at": expires_at_str,
            }

    # Audit and monitoring operations
    def get_admin_actions(self, limit: int = 50) -> list:
        """Get recent admin actions."""
        with self.get_session() as session:
            return (
                session.query(AuditLog)
                .filter(AuditLog.metadata.contains({"admin_action": True}))
                .order_by(AuditLog.timestamp.desc())
                .limit(limit)
                .all()
            )

    def get_session_analytics(self, session_id: int = None) -> dict:
        """Get session analytics for monitoring."""
        with self.get_session() as session:
            if session_id:
                # Analytics for specific session
                session_obj = session.query(Session).filter(Session.id == session_id).first()
                if not session_obj:
                    return {}

                teams = session.query(Team).filter(Team.session_id == session_id).all()
                attempts = (
                    session.query(Attempt).join(Team).filter(Team.session_id == session_id).all()
                )

                return {
                    "session_id": session_id,
                    "status": session_obj.status,
                    "teams_count": len(teams),
                    "total_attempts": len(attempts),
                    "correct_attempts": len([a for a in attempts if a.is_correct]),
                    "average_score": sum(t.total_score for t in teams) / len(teams) if teams else 0,
                    "completion_rate": (
                        len([t for t in teams if t.status == "completed"]) / len(teams)
                        if teams
                        else 0
                    ),
                }
            else:
                # Global analytics
                all_sessions = session.query(Session).all()
                all_teams = session.query(Team).all()
                all_attempts = session.query(Attempt).all()

                return {
                    "total_sessions": len(all_sessions),
                    "active_sessions": len([s for s in all_sessions if s.status == "running"]),
                    "total_teams": len(all_teams),
                    "total_attempts": len(all_attempts),
                    "global_completion_rate": (
                        len([t for t in all_teams if t.status == "completed"]) / len(all_teams)
                        if all_teams
                        else 0
                    ),
                }

    # Advanced analytics operations
    def get_comprehensive_analytics(self, session_id: int = None, event_id: int = None) -> dict:
        """Get comprehensive analytics with detailed metrics."""
        with self.get_session() as session:
            from datetime import datetime, timedelta

            # Base filters
            teams_query = session.query(Team)
            attempts_query = session.query(Attempt)
            sessions_query = session.query(Session)

            if session_id:
                teams_query = teams_query.filter(Team.session_id == session_id)
                attempts_query = attempts_query.join(Team).filter(Team.session_id == session_id)
                sessions_query = sessions_query.filter(Session.id == session_id)
            elif event_id:
                # Get all sessions for this event
                event_versions = (
                    session.query(EventVersion).filter(EventVersion.event_id == event_id).all()
                )
                version_ids = [ev.id for ev in event_versions]
                sessions_query = sessions_query.filter(Session.event_version_id.in_(version_ids))
                session_ids = [s.id for s in sessions_query.all()]
                teams_query = teams_query.filter(Team.session_id.in_(session_ids))
                attempts_query = attempts_query.join(Team).filter(Team.session_id.in_(session_ids))

            teams = teams_query.all()
            attempts = attempts_query.all()
            sessions = sessions_query.all()

            if not teams:
                return {"error": "No data available"}

            # Calculate metrics
            correct_attempts = [a for a in attempts if a.is_correct]
            completed_teams = [t for t in teams if t.status == "completed"]
            active_teams = [t for t in teams if t.status == "active"]

            # Time-based analytics
            now = datetime.utcnow()
            week_ago = now - timedelta(days=7)
            day_ago = now - timedelta(days=1)

            recent_attempts = [a for a in attempts if a.submitted_at >= week_ago]
            today_attempts = [a for a in attempts if a.submitted_at >= day_ago]

            # Performance analytics
            team_scores = [t.total_score for t in teams if t.total_score > 0]
            team_accuracies = []
            team_completion_times = []

            for team in teams:
                team_attempts = [a for a in attempts if a.team_id == team.id]
                if team_attempts:
                    accuracy = len([a for a in team_attempts if a.is_correct]) / len(team_attempts)
                    team_accuracies.append(accuracy)

                if team.status == "completed" and team.team_metadata:
                    # Calculate completion time from metadata
                    timers = [
                        v
                        for k, v in team.team_metadata.items()
                        if k.startswith("stage_") and k.endswith("_timer")
                    ]
                    if timers:
                        try:
                            from datetime import timezone

                            start_time = min(
                                datetime.fromisoformat(t["stage_start_time"]) for t in timers
                            )
                            # Ensure start_time is timezone-aware
                            if start_time.tzinfo is None:
                                start_time = start_time.replace(tzinfo=timezone.utc)
                            end_time = max(a.submitted_at for a in team_attempts if a.is_correct)
                            completion_time = (
                                end_time - start_time
                            ).total_seconds() / 60  # minutes
                            team_completion_times.append(completion_time)
                        except:
                            pass

            return {
                "overview": {
                    "total_sessions": len(sessions),
                    "total_teams": len(teams),
                    "active_teams": len(active_teams),
                    "completed_teams": len(completed_teams),
                    "total_attempts": len(attempts),
                    "correct_attempts": len(correct_attempts),
                    "completion_rate": len(completed_teams) / len(teams) if teams else 0,
                    "overall_accuracy": len(correct_attempts) / len(attempts) if attempts else 0,
                },
                "performance": {
                    "average_score": sum(team_scores) / len(team_scores) if team_scores else 0,
                    "highest_score": max(team_scores) if team_scores else 0,
                    "lowest_score": min(team_scores) if team_scores else 0,
                    "average_accuracy": (
                        sum(team_accuracies) / len(team_accuracies) if team_accuracies else 0
                    ),
                    "average_completion_time": (
                        sum(team_completion_times) / len(team_completion_times)
                        if team_completion_times
                        else 0
                    ),
                    "fastest_completion": (
                        min(team_completion_times) if team_completion_times else 0
                    ),
                },
                "engagement": {
                    "attempts_this_week": len(recent_attempts),
                    "attempts_today": len(today_attempts),
                    "average_attempts_per_team": len(attempts) / len(teams) if teams else 0,
                    "peak_activity_hour": self._get_peak_activity_hour(attempts),
                    "retention_rate": (
                        len(
                            [
                                t
                                for t in teams
                                if len([a for a in attempts if a.team_id == t.id]) > 1
                            ]
                        )
                        / len(teams)
                        if teams
                        else 0
                    ),
                },
                "quality_metrics": {
                    "hint_usage_rate": (
                        len(
                            session.query(HintUsage)
                            .join(Team)
                            .filter(Team.id.in_([t.id for t in teams]))
                            .all()
                        )
                        / len(teams)
                        if teams
                        else 0
                    ),
                    "stage_difficulty_distribution": self._calculate_stage_difficulty(attempts),
                    "user_satisfaction_score": self._calculate_satisfaction_score(teams, attempts),
                },
            }

    def _get_peak_activity_hour(self, attempts):
        """Calculate peak activity hour from attempts."""
        if not attempts:
            return None

        hour_counts = {}
        for attempt in attempts:
            hour = attempt.submitted_at.hour
            hour_counts[hour] = hour_counts.get(hour, 0) + 1

        return max(hour_counts, key=hour_counts.get) if hour_counts else None

    def _calculate_stage_difficulty(self, attempts):
        """Calculate difficulty distribution across stages."""
        stage_stats = {}

        for attempt in attempts:
            stage = attempt.stage_index
            if stage not in stage_stats:
                stage_stats[stage] = {"total": 0, "correct": 0}

            stage_stats[stage]["total"] += 1
            if attempt.is_correct:
                stage_stats[stage]["correct"] += 1

        difficulty_dist = {}
        for stage, stats in stage_stats.items():
            accuracy = stats["correct"] / stats["total"] if stats["total"] > 0 else 0
            if accuracy >= 0.8:
                difficulty = "Easy"
            elif accuracy >= 0.6:
                difficulty = "Medium"
            elif accuracy >= 0.4:
                difficulty = "Hard"
            else:
                difficulty = "Very Hard"

            difficulty_dist[stage] = {
                "accuracy": accuracy,
                "difficulty": difficulty,
                "attempts": stats["total"],
            }

        return difficulty_dist

    def _calculate_satisfaction_score(self, teams, attempts):
        """Calculate user satisfaction score based on engagement metrics."""
        if not teams:
            return 0

        # Factors: completion rate, retry rate, hint usage efficiency
        completion_rate = len([t for t in teams if t.status == "completed"]) / len(teams)

        # Calculate average attempts per correct answer (lower is better)
        team_efficiency = []
        for team in teams:
            team_attempts = [a for a in attempts if a.team_id == team.id]
            correct_attempts = [a for a in team_attempts if a.is_correct]
            if correct_attempts:
                efficiency = len(team_attempts) / len(correct_attempts)
                team_efficiency.append(min(efficiency, 5))  # Cap at 5 for outliers

        avg_efficiency = sum(team_efficiency) / len(team_efficiency) if team_efficiency else 5
        efficiency_score = max(0, (5 - avg_efficiency) / 4)  # Normalize to 0-1

        # Overall satisfaction (weighted average)
        satisfaction = (completion_rate * 0.6) + (efficiency_score * 0.4)
        return min(satisfaction * 100, 100)  # Convert to percentage, cap at 100

    def get_leaderboard_data(
        self, session_id: int = None, category: str = "score", limit: int = 50
    ) -> list:
        """Get leaderboard data with various ranking categories."""
        with self.get_session() as session:
            query = session.query(Team)

            if session_id:
                query = query.filter(Team.session_id == session_id)

            teams = query.all()
            leaderboard_data = []

            for team in teams:
                try:
                    attempts = session.query(Attempt).filter(Attempt.team_id == team.id).all()
                    hint_usages = (
                        session.query(HintUsage).filter(HintUsage.team_id == team.id).all()
                    )

                    team_data = {
                        "team_id": team.id,
                        "team_name": team.name or f"Team {team.id}",  # Fallback for None names
                        "session_id": team.session_id,
                        "total_score": team.total_score or 0,  # Fallback for None scores
                        "current_stage": team.current_stage_index or 0,
                        "status": team.status or "active",
                        "members_count": len(team.members) if team.members else 1,
                        "total_attempts": len(attempts),
                        "correct_attempts": len([a for a in attempts if a.is_correct]),
                        "accuracy": (
                            len([a for a in attempts if a.is_correct]) / len(attempts)
                            if attempts
                            else 0
                        ),
                        "hints_used": len(hint_usages),
                        "created_at": team.created_at,
                    }

                    # Calculate completion time for completed teams
                    if team.status == "completed" and attempts:
                        try:
                            from datetime import timezone

                            # Filter out attempts with None submitted_at
                            valid_attempts = [a for a in attempts if a.submitted_at is not None]

                            if valid_attempts:
                                max_submitted = max(a.submitted_at for a in valid_attempts)

                                # Ensure both datetimes are timezone-aware for comparison
                                if max_submitted.tzinfo is None:
                                    max_submitted = max_submitted.replace(tzinfo=timezone.utc)
                                if team.created_at.tzinfo is None:
                                    team_created = team.created_at.replace(tzinfo=timezone.utc)
                                else:
                                    team_created = team.created_at

                                completion_time = (
                                    max_submitted - team_created
                                ).total_seconds() / 60
                                team_data["completion_time"] = completion_time
                            else:
                                team_data["completion_time"] = None
                        except Exception as e:
                            logger.warning(
                                f"Error calculating completion time for team {team.id}: {e}"
                            )
                            team_data["completion_time"] = None
                    else:
                        team_data["completion_time"] = None

                    # Calculate current streak
                    current_streak = 0
                    for attempt in reversed(attempts):
                        if attempt.is_correct:
                            current_streak += 1
                        else:
                            break
                    team_data["current_streak"] = current_streak

                    leaderboard_data.append(team_data)

                except Exception as e:
                    logger.warning(f"Error processing team {team.id} for leaderboard: {e}")
                    # Continue with next team instead of failing completely
                    continue

            # Sort based on category
            if category == "score":
                leaderboard_data.sort(key=lambda x: x["total_score"], reverse=True)
            elif category == "accuracy":
                leaderboard_data.sort(key=lambda x: x["accuracy"], reverse=True)
            elif category == "speed" and any(t["completion_time"] for t in leaderboard_data):
                completed_teams = [t for t in leaderboard_data if t["completion_time"] is not None]
                incomplete_teams = [t for t in leaderboard_data if t["completion_time"] is None]
                completed_teams.sort(key=lambda x: x["completion_time"])
                leaderboard_data = completed_teams + incomplete_teams
            elif category == "streak":
                leaderboard_data.sort(key=lambda x: x["current_streak"], reverse=True)
            elif category == "efficiency":
                # Sort by accuracy / hints_used ratio
                for team in leaderboard_data:
                    hints_penalty = max(1, team["hints_used"])
                    team["efficiency_score"] = team["accuracy"] / hints_penalty
                leaderboard_data.sort(key=lambda x: x["efficiency_score"], reverse=True)

            return leaderboard_data[:limit]

    def export_session_data(self, session_id: int, format: str = "json") -> dict:
        """Export comprehensive session data for analysis."""
        with self.get_session() as session:
            # Get session details
            session_obj = session.query(Session).filter(Session.id == session_id).first()
            if not session_obj:
                return {"error": "Session not found"}

            # Get event version data
            event_version = self.get_event_version(session_obj.event_version_id)

            # Get all related data
            teams = session.query(Team).filter(Team.session_id == session_id).all()
            attempts = session.query(Attempt).join(Team).filter(Team.session_id == session_id).all()
            hints = session.query(HintUsage).join(Team).filter(Team.session_id == session_id).all()
            scores = session.query(Score).join(Team).filter(Team.session_id == session_id).all()

            export_data = {
                "session": {
                    "id": session_obj.id,
                    "status": session_obj.status,
                    "created_at": session_obj.created_at.isoformat(),
                    "started_at": (
                        session_obj.started_at.isoformat() if session_obj.started_at else None
                    ),
                    "finished_at": (
                        session_obj.finished_at.isoformat() if session_obj.finished_at else None
                    ),
                    "settings": session_obj.settings,
                    "chat_id": session_obj.chat_id,
                    "session_code": session_obj.session_code,
                },
                "event": {
                    "version_id": event_version.id,
                    "version": event_version.version,
                    "event_data": event_version.snapshot_data,
                },
                "teams": [],
                "attempts": [],
                "hints": [],
                "scores": [],
            }

            # Add team data
            for team in teams:
                team_data = {
                    "id": team.id,
                    "name": team.name,
                    "creator_user_id": team.creator_user_id,
                    "members": team.members,
                    "current_stage_index": team.current_stage_index,
                    "total_score": team.total_score,
                    "status": team.status,
                    "created_at": team.created_at.isoformat(),
                    "metadata": team.metadata,
                }
                export_data["teams"].append(team_data)

            # Add attempt data
            for attempt in attempts:
                attempt_data = {
                    "id": attempt.id,
                    "team_id": attempt.team_id,
                    "stage_index": attempt.stage_index,
                    "answer_text": attempt.answer_text,
                    "is_correct": attempt.is_correct,
                    "points_awarded": attempt.points_awarded,
                    "submitted_at": attempt.submitted_at.isoformat(),
                }
                export_data["attempts"].append(attempt_data)

            # Add hint data
            for hint in hints:
                hint_data = {
                    "id": hint.id,
                    "team_id": hint.team_id,
                    "stage_index": hint.stage_index,
                    "hint_index": hint.hint_index,
                    "used_at": hint.used_at.isoformat(),
                }
                export_data["hints"].append(hint_data)

            # Add score data
            for score in scores:
                score_data = {
                    "id": score.id,
                    "team_id": score.team_id,
                    "stage_index": score.stage_index,
                    "points": score.points,
                    "scoring_details": score.scoring_details,
                    "awarded_at": score.awarded_at.isoformat(),
                }
                export_data["scores"].append(score_data)

            return export_data

    # Event management operations
    def delete_event(self, event_id: int) -> bool:
        """Delete an event and all related data."""
        try:
            with self.get_session() as session:
                # Get the event
                event = session.query(Event).filter(Event.id == event_id).first()
                if not event:
                    logger.warning(f"Event {event_id} not found for deletion")
                    return False

                # Delete related data in proper order to respect foreign key constraints

                # First get all event versions for this event
                event_versions = (
                    session.query(EventVersion).filter(EventVersion.event_id == event_id).all()
                )
                version_ids = [ev.id for ev in event_versions]

                if version_ids:
                    # Get all sessions for these versions
                    sessions = (
                        session.query(Session)
                        .filter(Session.event_version_id.in_(version_ids))
                        .all()
                    )
                    session_ids = [s.id for s in sessions]

                    if session_ids:
                        # 1. Delete attempts first
                        attempts = (
                            session.query(Attempt)
                            .join(Team)
                            .filter(Team.session_id.in_(session_ids))
                            .all()
                        )
                        for attempt in attempts:
                            session.delete(attempt)

                        # 2. Delete hint usage
                        hints = (
                            session.query(HintUsage)
                            .join(Team)
                            .filter(Team.session_id.in_(session_ids))
                            .all()
                        )
                        for hint in hints:
                            session.delete(hint)

                        # 3. Delete scores
                        scores = (
                            session.query(Score)
                            .join(Team)
                            .filter(Team.session_id.in_(session_ids))
                            .all()
                        )
                        for score in scores:
                            session.delete(score)

                        # 4. Delete votes
                        votes = session.query(Vote).filter(Vote.session_id.in_(session_ids)).all()
                        for vote in votes:
                            session.delete(vote)

                        # 5. Delete teams
                        teams = session.query(Team).filter(Team.session_id.in_(session_ids)).all()
                        for team in teams:
                            session.delete(team)

                    # 6. Delete sessions
                    for sess in sessions:
                        session.delete(sess)

                # 7. Delete event versions
                event_versions = (
                    session.query(EventVersion).filter(EventVersion.event_id == event_id).all()
                )
                for version in event_versions:
                    session.delete(version)

                # 8. Delete stages
                stages = session.query(Stage).filter(Stage.event_id == event_id).all()
                for stage in stages:
                    session.delete(stage)

                # 9. Finally delete the event
                session.delete(event)

                session.commit()
                logger.info(f"Successfully deleted event {event_id} and all related data")
                return True

        except Exception as e:
            logger.error(f"Error deleting event {event_id}: {e}")
            return False

    def get_sessions_by_event(self, event_id: int) -> list:
        """Get all sessions for a specific event."""
        try:
            with self.get_session() as session:
                # Get all event versions for this event
                event_versions = (
                    session.query(EventVersion).filter(EventVersion.event_id == event_id).all()
                )
                version_ids = [ev.id for ev in event_versions]

                # Get all sessions for these versions
                sessions = (
                    session.query(Session).filter(Session.event_version_id.in_(version_ids)).all()
                )
                return sessions

        except Exception as e:
            logger.error(f"Error getting sessions for event {event_id}: {e}")
            return []

    def update_event(self, event_id: int, title: str = None, description: str = None) -> bool:
        """Update event title and/or description."""
        try:
            with self.get_session() as session:
                event = session.query(Event).filter(Event.id == event_id).first()
                if not event:
                    logger.warning(f"Event {event_id} not found for update")
                    return False

                # Check if event is published (cannot edit published events)
                if event.status == "published":
                    logger.warning(f"Cannot edit published event {event_id}")
                    return False

                # Update fields if provided
                if title is not None:
                    event.title = title
                if description is not None:
                    event.description = description

                event.updated_at = func.now()
                session.commit()

                logger.info(f"Successfully updated event {event_id}")
                return True

        except Exception as e:
            logger.error(f"Error updating event {event_id}: {e}")
            return False

    def update_stage_materials(self, stage_id: int, materials: dict) -> bool:
        """Update stage materials (images, files, etc.)."""
        try:
            with self.get_session() as session:
                stage = session.query(Stage).filter(Stage.id == stage_id).first()
                if not stage:
                    raise ValueError(f"Stage {stage_id} not found")

                # Update materials field
                stage.materials = materials
                stage.updated_at = func.now()
                session.commit()

                logger.info(f"Successfully updated materials for stage {stage_id}")
                return True

        except Exception as e:
            logger.error(f"Error updating stage materials {stage_id}: {e}")
            raise

    # ============================================================================
    # IMPORT/EXPORT FUNCTIONS
    # ============================================================================

    def export_quest_to_json(self, event_id: int, exported_by: int) -> dict:
        """Export event and all stages to JSON format."""
        try:
            with self.get_session() as session:
                # Get event
                event = session.query(Event).filter(Event.id == event_id).first()
                if not event:
                    raise ValueError(f"Event {event_id} not found")

                # Get all stages
                stages = (
                    session.query(Stage)
                    .filter(Stage.event_id == event_id)
                    .order_by(Stage.order_index)
                    .all()
                )

                # Create export data structure
                export_data = {
                    "metadata": {
                        "export_version": "1.0",
                        "exported_at": datetime.now().isoformat(),
                        "exported_by": exported_by,
                        "bot_version": "1.0.0",
                        "original_event_id": event_id,
                    },
                    "event": {
                        "title": event.title,
                        "description": event.description,
                        "mode": event.mode,
                        "status": event.status,
                        "settings": event.settings or {},
                    },
                    "stages": [],
                }

                # Add stages
                for stage in stages:
                    stage_data = {
                        "order_index": stage.order_index,
                        "title": stage.title,
                        "narrative": stage.narrative,
                        "task_type": stage.task_type,
                        "correct_answers": stage.correct_answers or [],
                        "validation_rules": stage.validation_rules or {},
                        "base_points": stage.base_points,
                        "scoring_rules": stage.scoring_rules or {},
                        "hints": stage.hints or [],
                        "hint_schedule": stage.hint_schedule or {},
                        "time_limit": stage.time_limit,
                        "timeout_action": stage.timeout_action,
                        "fail_action": stage.fail_action,
                        "materials": stage.materials or {},
                    }
                    export_data["stages"].append(stage_data)

                logger.info(f"Successfully exported event {event_id} with {len(stages)} stages")
                return export_data

        except Exception as e:
            logger.error(f"Error exporting event {event_id}: {e}")
            raise

    def import_quest_from_json(
        self, import_data: dict, imported_by: int, import_mode: str = "new"
    ) -> Event:
        """Import event and stages from JSON data."""
        try:
            # Validate import data structure
            self._validate_import_data(import_data)

            with self.get_session() as session:
                # Create new event
                event_data = import_data["event"]

                # Check for duplicate event title by same creator
                original_title = event_data["title"].strip()
                title = original_title
                counter = 1

                while True:
                    existing_event = (
                        session.query(Event)
                        .filter(
                            Event.creator_id == imported_by,
                            Event.title == title,
                            Event.status != "archived",
                        )
                        .first()
                    )

                    if not existing_event:
                        break

                    # Generate unique title
                    counter += 1
                    title = f"{original_title} (Import {counter})"

                new_event = Event(
                    title=title,
                    description=event_data["description"],
                    creator_id=imported_by,
                    mode=event_data["mode"],
                    status="draft",  # Always import as draft
                    settings=event_data.get("settings", {}),
                )

                session.add(new_event)
                session.flush()  # Get the ID

                # Import stages
                stages_data = import_data["stages"]
                stage_titles = set()  # Track stage titles for duplicates

                for stage_data in stages_data:
                    # Check for duplicate stage titles within the import
                    stage_title = stage_data["title"].strip()
                    if stage_title in stage_titles:
                        raise ValueError(f"Duplicate stage title found in import: '{stage_title}'")
                    stage_titles.add(stage_title)

                    new_stage = Stage(
                        event_id=new_event.id,
                        order_index=stage_data["order_index"],
                        title=stage_title,
                        narrative=stage_data["narrative"].strip(),
                        task_type=stage_data.get("task_type", "auto"),
                        correct_answers=stage_data.get("correct_answers", []),
                        validation_rules=stage_data.get("validation_rules", {}),
                        base_points=stage_data.get("base_points", 50),
                        scoring_rules=stage_data.get("scoring_rules", {}),
                        hints=stage_data.get("hints", []),
                        hint_schedule=stage_data.get("hint_schedule", {}),
                        time_limit=stage_data.get("time_limit"),
                        timeout_action=stage_data.get("timeout_action", "stay"),
                        fail_action=stage_data.get("fail_action", "stay"),
                        materials=stage_data.get("materials", {}),
                    )
                    session.add(new_stage)

                session.commit()

                logger.info(
                    f"Successfully imported event '{new_event.title}' with {len(stages_data)} stages"
                )
                return new_event

        except Exception as e:
            logger.error(f"Error importing quest: {e}")
            raise

    def _validate_import_data(self, data: dict) -> None:
        """Validate the structure of import data."""
        # Check required top-level keys
        required_keys = ["metadata", "event", "stages"]
        for key in required_keys:
            if key not in data:
                raise ValueError(f"Missing required key: {key}")

        # Check metadata
        metadata = data["metadata"]
        if "export_version" not in metadata:
            raise ValueError("Missing export_version in metadata")

        # Check version compatibility
        export_version = metadata["export_version"]
        if export_version != "1.0":
            raise ValueError(f"Unsupported export version: {export_version}")

        # Check event data
        event = data["event"]
        required_event_keys = ["title", "description", "mode"]
        for key in required_event_keys:
            if key not in event:
                raise ValueError(f"Missing required event key: {key}")

        # Validate mode
        if event["mode"] not in ["auto", "manual", "mixed"]:
            raise ValueError(f"Invalid event mode: {event['mode']}")

        # Check stages
        stages = data["stages"]
        if not isinstance(stages, list):
            raise ValueError("Stages must be a list")

        if len(stages) == 0:
            raise ValueError("Import must contain at least one stage")

        # Validate each stage
        for i, stage in enumerate(stages):
            required_stage_keys = ["order_index", "title", "narrative", "task_type"]
            for key in required_stage_keys:
                if key not in stage:
                    raise ValueError(f"Missing required key '{key}' in stage {i+1}")

            # Validate task type
            valid_task_types = ["auto", "manual", "mixed"]
            if stage["task_type"] not in valid_task_types:
                raise ValueError(f"Invalid task_type in stage {i+1}: {stage['task_type']}")

            # Validate answers for stages that require them
            answer_required_types = ["auto", "mixed"]
            if stage["task_type"] in answer_required_types:
                answers = stage.get("correct_answers", [])
                if not answers or len(answers) == 0:
                    raise ValueError(
                        f"Stage {i+1} with task_type '{stage['task_type']}' must have correct_answers"
                    )

        # Validate order indices are sequential
        order_indices = [stage["order_index"] for stage in stages]
        expected_indices = list(range(1, len(stages) + 1))
        if sorted(order_indices) != expected_indices:
            raise ValueError("Stage order_index values must be sequential starting from 1")

        # Check for duplicate stage order indices
        if len(order_indices) != len(set(order_indices)):
            raise ValueError("Duplicate stage order_index values found")

        # Validate stage titles and narratives are not empty
        for i, stage in enumerate(stages):
            if not stage.get("title", "").strip():
                raise ValueError(f"Stage {i+1} title cannot be empty")
            if not stage.get("narrative", "").strip():
                raise ValueError(f"Stage {i+1} narrative cannot be empty")

        # Validate event title is not empty
        if not event.get("title", "").strip():
            raise ValueError("Event title cannot be empty")
        if not event.get("description", "").strip():
            raise ValueError("Event description cannot be empty")

        logger.info("Import data validation completed successfully")

    def close(self):
        """Close database connections."""
        if self.engine:
            self.engine.dispose()
            logger.info("Database connections closed")

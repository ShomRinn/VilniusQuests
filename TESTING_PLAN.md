# VilniusQuests Bot - Comprehensive Testing Plan

**Last Updated:** 2025-10-18

This document outlines the complete testing strategy for the VilniusQuests Telegram bot, including setup, test structure, and implementation priorities.

---

## 📊 Current Testing Status

**Test Coverage:** ~5% (manual testing only)

**Risks:**
- No automated regression testing
- 13,000+ lines of code untested
- High risk of breaking changes
- Difficult to refactor with confidence
- No performance benchmarks

**Goal:** Achieve 80%+ test coverage across all critical paths

---

## 🎯 Testing Strategy

### Testing Pyramid

```
           /\
          /  \         E2E Tests (5%)
         /____\        - Full gameplay scenarios
        /      \
       / Integration \   Integration Tests (25%)
      /    Tests     \  - Workflow testing
     /______________\
    /                \ Unit Tests (70%)
   /   Unit Tests     \ - Database operations
  /____________________\ - Validation logic
```

---

## 1. Unit Tests (Priority: HIGH)

**Target Coverage:** 70% of codebase

### 1.1 Database Operations (`tests/unit/test_db_manager.py`)

#### Event Operations
- [ ] `test_create_event_success()` - Valid event creation
- [ ] `test_create_event_duplicate_title()` - Duplicate detection
- [ ] `test_create_event_invalid_mode()` - Mode validation
- [ ] `test_get_event_exists()` - Retrieve existing event
- [ ] `test_get_event_not_found()` - Non-existent event
- [ ] `test_update_event_title()` - Title update
- [ ] `test_update_event_description()` - Description update
- [ ] `test_delete_event_cascade()` - Cascading delete verification
- [ ] `test_copy_event()` - Event cloning

#### Stage Operations
- [ ] `test_add_stage_success()` - Valid stage creation
- [ ] `test_add_stage_invalid_event()` - Non-existent event
- [ ] `test_get_stages_ordered()` - Order index verification
- [ ] `test_update_stage_details()` - Batch field update
- [ ] `test_delete_stage()` - Stage removal
- [ ] `test_duplicate_stage()` - Stage cloning
- [ ] `test_move_stage_up()` - Reordering up
- [ ] `test_move_stage_down()` - Reordering down
- [ ] `test_stage_materials_storage()` - JSON field handling

#### Session Operations
- [ ] `test_create_session()` - Session creation from event
- [ ] `test_start_session()` - State transition to RUNNING
- [ ] `test_pause_session()` - State transition to PAUSED
- [ ] `test_resume_session()` - PAUSED → RUNNING
- [ ] `test_finish_session()` - State transition to FINISHED
- [ ] `test_get_active_session()` - Active session retrieval
- [ ] `test_multiple_sessions_isolation()` - Session isolation
- [ ] `test_session_not_found()` - Non-existent session handling

#### Team Operations
- [ ] `test_create_team()` - Team creation
- [ ] `test_join_team()` - User joining team
- [ ] `test_add_team_member()` - Member addition
- [ ] `test_get_user_team()` - User team lookup
- [ ] `test_advance_team_stage()` - Stage progression
- [ ] `test_team_members_json()` - JSON array handling

#### Scoring Operations
- [ ] `test_add_score_base()` - Base points
- [ ] `test_add_score_bonus()` - Bonus points
- [ ] `test_add_score_penalty()` - Penalty points
- [ ] `test_calculate_stage_score()` - Score calculation
- [ ] `test_get_team_score()` - Total score retrieval
- [ ] `test_score_types()` - All score type handling

#### Answer Validation
- [ ] `test_record_attempt()` - Attempt storage
- [ ] `test_get_team_attempts()` - Attempt retrieval
- [ ] `test_attempt_status_pending()` - Pending status
- [ ] `test_attempt_status_approved()` - Approved status
- [ ] `test_attempt_status_rejected()` - Rejected status

#### Admin Operations
- [ ] `test_is_admin()` - Admin check
- [ ] `test_add_admin()` - Grant admin role
- [ ] `test_remove_admin()` - Revoke admin
- [ ] `test_ban_user()` - User ban
- [ ] `test_is_user_banned()` - Ban status check

#### Publishing & Versioning
- [ ] `test_validate_event_for_publishing()` - Pre-publish validation
- [ ] `test_publish_event_creates_version()` - Version snapshot
- [ ] `test_published_event_immutable()` - Immutability check

#### Import/Export
- [ ] `test_export_quest_to_json()` - JSON generation
- [ ] `test_import_quest_from_json()` - Import parsing
- [ ] `test_import_validation()` - Validation logic
- [ ] `test_import_duplicate_detection()` - Duplicate handling

---

### 1.2 Validation Logic (`tests/unit/test_validation.py`)

#### Answer Validation
- [ ] `test_exact_match_case_insensitive()` - Text matching
- [ ] `test_multiple_correct_answers()` - Array handling
- [ ] `test_answer_trimming()` - Whitespace handling
- [ ] `test_empty_answer_rejection()` - Empty validation

#### Input Validation
- [ ] `test_event_title_required()` - Required field
- [ ] `test_event_title_max_length()` - Length limit
- [ ] `test_stage_points_range()` - 0-1000 validation
- [ ] `test_timer_minutes_range()` - 1-360 validation
- [ ] `test_task_type_enum()` - Enum validation

#### File Validation
- [ ] `test_image_size_limit()` - 20MB limit
- [ ] `test_image_format_validation()` - JPG/PNG/GIF/WebP
- [ ] `test_json_size_limit()` - Import file size
- [ ] `test_json_structure_validation()` - Schema validation

---

### 1.3 Utility Functions (`tests/unit/test_utils.py`)

- [ ] `test_generate_unique_filename()` - Filename generation
- [ ] `test_sanitize_text_input()` - XSS prevention
- [ ] `test_parse_hints_semicolon()` - Hint parsing
- [ ] `test_parse_answers_multiline()` - Answer parsing
- [ ] `test_calculate_distance()` - Location proximity (if implemented)

---

## 2. Integration Tests (Priority: MEDIUM)

**Target Coverage:** 25% of workflows

### 2.1 Workflow Tests (`tests/integration/test_workflows.py`)

#### Event Creation Workflow
- [ ] `test_event_creation_workflow()` - Full 4-step process
- [ ] `test_event_creation_cancellation()` - Abort workflow
- [ ] `test_event_creation_timeout()` - Workflow timeout
- [ ] `test_event_creation_validation_errors()` - Error handling

#### Stage Creation Workflow
- [ ] `test_stage_creation_workflow()` - Full 8-step process
- [ ] `test_stage_creation_with_image()` - Image upload
- [ ] `test_stage_creation_skip_optional()` - Skip hints/timer/image
- [ ] `test_stage_editing_workflow()` - Edit existing stage
- [ ] `test_stage_reordering()` - Move up/down

#### Session Lifecycle
- [ ] `test_session_creation_and_start()` - Create + start
- [ ] `test_session_pause_resume()` - Pause + resume
- [ ] `test_session_force_end()` - Admin force end
- [ ] `test_multiple_sessions_parallel()` - Isolation test

#### Gameplay Flow
- [ ] `test_team_join_and_answer()` - Join + submit answer
- [ ] `test_correct_answer_progression()` - Auto advancement
- [ ] `test_incorrect_answer_retry()` - Retry mechanism
- [ ] `test_hint_request()` - Hint delivery
- [ ] `test_stage_completion()` - Stage finish
- [ ] `test_quest_completion()` - Full quest finish

#### Import/Export Flow
- [ ] `test_export_and_reimport()` - Round-trip
- [ ] `test_import_preview_and_confirm()` - Preview workflow
- [ ] `test_import_cancellation()` - Cancel import

---

### 2.2 Command Handler Tests (`tests/integration/test_commands.py`)

#### Admin Commands
- [ ] `test_start_command_admin()` - Admin menu display
- [ ] `test_create_event_command()` - Event creation trigger
- [ ] `test_list_events_command()` - Event listing
- [ ] `test_publish_event_command()` - Publishing workflow
- [ ] `test_admin_dashboard_command()` - Admin panel

#### Session Commands
- [ ] `test_session_start_command()` - Start in group
- [ ] `test_session_status_command()` - Status display
- [ ] `test_session_end_command()` - End session
- [ ] `test_join_command()` - Team joining

#### Player Commands
- [ ] `test_hint_command()` - Hint request
- [ ] `test_leaderboard_command()` - Rankings display
- [ ] `test_help_command_player()` - Player help
- [ ] `test_help_command_admin()` - Admin help

---

### 2.3 Callback Handler Tests (`tests/integration/test_callbacks.py`)

- [ ] `test_button_callback_routing()` - Main dispatcher
- [ ] `test_pagination_callbacks()` - Page navigation
- [ ] `test_confirmation_callbacks()` - Confirm/cancel actions
- [ ] `test_inline_keyboard_navigation()` - Button flows

---

## 3. End-to-End Tests (Priority: LOW)

**Target Coverage:** 5% of critical paths

### 3.1 Complete Gameplay (`tests/e2e/test_gameplay.py`)

- [ ] `test_complete_quest_flow()` - Create → Publish → Play → Finish
- [ ] `test_multi_team_quest()` - Multiple teams in parallel
- [ ] `test_voting_and_start()` - Voting workflow + start
- [ ] `test_admin_moderation()` - Manual review workflow

### 3.2 Performance Tests (`tests/e2e/test_performance.py`)

- [ ] `test_concurrent_sessions()` - 10+ parallel sessions
- [ ] `test_large_quest()` - 100+ stages
- [ ] `test_database_query_performance()` - Query benchmarks
- [ ] `test_file_upload_performance()` - Image uploads

---

## 4. Test Infrastructure Setup

### 4.1 Testing Framework

**Install Dependencies:**
```bash
pip install pytest pytest-asyncio pytest-cov pytest-mock faker
```

**Update `requirements-dev.txt`:**
```
pytest==7.4.3
pytest-asyncio==0.21.1
pytest-cov==4.1.0
pytest-mock==3.12.0
faker==20.1.0
```

### 4.2 Test Database Configuration

**Create `tests/conftest.py`:**
```python
import pytest
import asyncio
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from bot.database.models import Base

@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="function")
def db_session():
    """Create clean database for each test"""
    # Use in-memory SQLite for speed
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()

    yield session

    session.close()
    Base.metadata.drop_all(engine)

@pytest.fixture
def sample_event(db_session):
    """Create sample event for testing"""
    from bot.database.models import Event
    event = Event(
        title="Test Quest",
        description="Test Description",
        creator_id=123456,
        mode="auto",
        status="draft"
    )
    db_session.add(event)
    db_session.commit()
    return event
```

### 4.3 Mock Telegram Bot

**Create `tests/mocks/telegram_mock.py`:**
```python
from unittest.mock import MagicMock

class MockUpdate:
    def __init__(self, message=None, callback_query=None):
        self.message = message
        self.callback_query = callback_query
        self.effective_user = MagicMock()
        self.effective_chat = MagicMock()

class MockMessage:
    def __init__(self, text="", photo=None):
        self.text = text
        self.photo = photo
        self.reply_text = MagicMock()
        self.reply_photo = MagicMock()

class MockContext:
    def __init__(self):
        self.user_data = {}
        self.bot_data = {}
        self.bot = MagicMock()
```

### 4.4 Test Data Factories

**Create `tests/factories.py`:**
```python
from faker import Faker
from bot.database.models import Event, Stage, Session, Team

fake = Faker()

class EventFactory:
    @staticmethod
    def create(**kwargs):
        defaults = {
            "title": fake.sentence(nb_words=3),
            "description": fake.paragraph(),
            "creator_id": fake.random_int(min=100000, max=999999),
            "mode": "auto",
            "status": "draft"
        }
        defaults.update(kwargs)
        return Event(**defaults)

class StageFactory:
    @staticmethod
    def create(**kwargs):
        defaults = {
            "title": fake.sentence(nb_words=4),
            "narrative": fake.paragraph(),
            "task_type": "auto",
            "correct_answers": [fake.word(), fake.word()],
            "base_points": fake.random_int(min=10, max=100),
            "order_index": 1
        }
        defaults.update(kwargs)
        return Stage(**defaults)
```

---

## 5. Implementation Timeline

### Phase 1: Foundation (Week 1)
**Effort:** 3-5 days

- [x] Document testing plan
- [ ] Set up pytest configuration
- [ ] Create test database fixtures
- [ ] Create mock Telegram objects
- [ ] Create test data factories
- [ ] Configure CI/CD pipeline (GitHub Actions)

### Phase 2: Unit Tests - Database (Week 2)
**Effort:** 5-7 days

- [ ] Test event CRUD operations (15 tests)
- [ ] Test stage CRUD operations (15 tests)
- [ ] Test session lifecycle (10 tests)
- [ ] Test team operations (10 tests)
- [ ] Test scoring operations (8 tests)
- [ ] **Total:** ~60 unit tests

### Phase 3: Unit Tests - Validation (Week 3)
**Effort:** 3-5 days

- [ ] Test answer validation logic (5 tests)
- [ ] Test input validation (8 tests)
- [ ] Test file validation (6 tests)
- [ ] Test utility functions (5 tests)
- [ ] **Total:** ~25 unit tests

### Phase 4: Integration Tests (Week 4)
**Effort:** 5-7 days

- [ ] Test event creation workflow (5 tests)
- [ ] Test stage creation workflow (6 tests)
- [ ] Test session lifecycle (5 tests)
- [ ] Test gameplay flow (8 tests)
- [ ] Test import/export (4 tests)
- [ ] **Total:** ~30 integration tests

### Phase 5: E2E & Performance (Week 5)
**Effort:** 3-5 days

- [ ] Test complete gameplay (2 tests)
- [ ] Test multi-team scenarios (2 tests)
- [ ] Performance benchmarks (4 tests)
- [ ] **Total:** ~10 e2e tests

### Phase 6: CI/CD & Coverage (Week 6)
**Effort:** 2-3 days

- [ ] Set up GitHub Actions workflow
- [ ] Configure coverage reporting
- [ ] Add test badges to README
- [ ] Document testing procedures
- [ ] Achieve 80%+ coverage target

---

## 6. Running Tests

### Basic Commands

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=bot --cov-report=html --cov-report=term

# Run specific test file
pytest tests/unit/test_db_manager.py

# Run specific test
pytest tests/unit/test_db_manager.py::test_create_event_success

# Run with verbose output
pytest -v

# Run only unit tests
pytest tests/unit/

# Run only integration tests
pytest tests/integration/

# Run failed tests from last run
pytest --lf

# Run tests in parallel (faster)
pytest -n auto
```

### Coverage Goals

| Component | Target Coverage |
|-----------|----------------|
| `db_manager.py` | 90%+ |
| `models.py` | 100% |
| `command_handlers.py` | 70%+ |
| `callback_handlers.py` | 60%+ |
| `message_handlers.py` | 75%+ |
| **Overall** | **80%+** |

---

## 7. Continuous Integration

### GitHub Actions Workflow (`.github/workflows/test.yml`)

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: test_password
          POSTGRES_DB: test_db
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install -r requirements-dev.txt

      - name: Run tests
        env:
          DATABASE_URL: postgresql://postgres:test_password@localhost:5432/test_db
        run: |
          pytest --cov=bot --cov-report=xml --cov-report=term

      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          file: ./coverage.xml
```

---

## 8. Test Maintenance

### Best Practices

1. **Write tests first** for new features (TDD)
2. **One assertion per test** when possible
3. **Clear test names** describing what's tested
4. **Use fixtures** for common setup
5. **Mock external dependencies** (Telegram API)
6. **Keep tests fast** (< 1 second each)
7. **Run tests before commits** (pre-commit hook)
8. **Update tests** when changing code

### Coverage Monitoring

```bash
# Generate HTML coverage report
pytest --cov=bot --cov-report=html

# Open in browser
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows
```

---

## 9. Success Metrics

### Target Metrics (6 weeks)

- ✅ **125+ tests** implemented
- ✅ **80%+ coverage** achieved
- ✅ **All critical paths** tested
- ✅ **CI/CD** running on every commit
- ✅ **Documentation** complete
- ✅ **< 5 minutes** full test suite runtime

### Benefits

- 🛡️ **Regression Prevention** - Catch bugs before production
- 🚀 **Confident Refactoring** - Safe code improvements
- 📖 **Living Documentation** - Tests as examples
- ⚡ **Faster Development** - Quick validation
- 🎯 **Higher Quality** - Fewer bugs in production

---

**Next Step:** Begin Phase 1 - Set up testing infrastructure and write first 10 unit tests for event CRUD operations.

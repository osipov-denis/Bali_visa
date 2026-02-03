# Telegram Bot MVP Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build complete Telegram bot MVP with OCR onboarding, visa management, and Docker deployment

**Architecture:** TDD-first development in Docker containers. SQLAlchemy 2.0 ORM with PostgreSQL, aiogram 3.x for bot, FastAPI for backend API, 3-engine OCR ensemble for 95%+ accuracy. All modules communicate via database only.

**Tech Stack:** Python 3.11, PostgreSQL 14, Redis 7, Docker, aiogram 3.x, FastAPI, SQLAlchemy 2.0, Alembic, pytest, Tesseract/EasyOCR/PaddleOCR

---

## PHASE 1: Infrastructure & Database (Etap 1)

### Task 1.1: Docker Environment Setup

**Files:**
- Modify: `telegram_bot/Dockerfile`
- Modify: `telegram_bot/docker-compose.yml`
- Modify: `telegram_bot/.dockerignore`
- Create: `telegram_bot/.env` (from .env.example)

**Step 1: Write test for Docker services availability**

Create: `telegram_bot/tests/integration/test_docker_services.py`

```python
"""Test Docker services connectivity"""
import pytest
import psycopg2
import redis


def test_postgres_connection():
    """Test PostgreSQL container is accessible"""
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        user="bali_visa_user",
        password="dev_password",
        database="bali_visa_bot"
    )
    assert conn is not None
    conn.close()


def test_redis_connection():
    """Test Redis container is accessible"""
    r = redis.Redis(host='localhost', port=6379, db=0)
    assert r.ping()
```

**Step 2: Run test to verify it fails**

Run: `docker-compose up -d && pytest tests/integration/test_docker_services.py -v`
Expected: FAIL - services not configured

**Step 3: Configure Docker Compose with volume mounting**

Edit `telegram_bot/docker-compose.yml`:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:14-alpine
    environment:
      POSTGRES_USER: bali_visa_user
      POSTGRES_PASSWORD: dev_password
      POSTGRES_DB: bali_visa_bot
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-READY", "pg_isready", "-U", "bali_visa_user"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 5

  bot:
    build:
      context: .
      dockerfile: Dockerfile
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    env_file:
      - .env
    volumes:
      - ./src:/app/src:rw
      - ./tests:/app/tests:rw
      - ./migrations:/app/migrations:rw
    command: python -m src.main

volumes:
  postgres_data:
```

**Step 4: Update Dockerfile for hot reload**

Edit `telegram_bot/Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for OCR
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    tesseract-ocr-rus \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first (layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code (will be overridden by volume mount)
COPY . .

# Hot reload - code changes reflected immediately via volume mount
CMD ["python", "-m", "src.main"]
```

**Step 5: Create .env file from template**

Run: `cp telegram_bot/.env.example telegram_bot/.env`

Edit `.env` with real credentials:
- `DATABASE_URL=postgresql://bali_visa_user:dev_password@postgres:5432/bali_visa_bot`
- `REDIS_URL=redis://redis:6379/0`
- `TELEGRAM_BOT_TOKEN=<your-token>`

**Step 6: Run tests to verify Docker setup**

Run: `docker-compose up -d && sleep 10 && pytest tests/integration/test_docker_services.py -v`
Expected: PASS - all services healthy

**Step 7: Commit**

```bash
git add telegram_bot/Dockerfile telegram_bot/docker-compose.yml telegram_bot/.dockerignore tests/integration/test_docker_services.py
git commit -m "$(cat <<'EOF'
feat: docker environment with hot reload and health checks

- PostgreSQL 14 with volume persistence
- Redis 7 with health checks
- Volume mounting for hot code reload (no rebuild needed)
- Integration tests for service connectivity

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
EOF
)"
```

---

### Task 1.2: Database Models with TDD

**Files:**
- Modify: `telegram_bot/src/models/user.py`
- Modify: `telegram_bot/src/models/participant.py`
- Modify: `telegram_bot/src/models/visa.py`
- Create: `telegram_bot/tests/unit/test_models.py`

**Step 1: Write failing tests for User model**

Create: `telegram_bot/tests/unit/test_models.py`

```python
"""Test database models"""
import pytest
from datetime import datetime
from src.models.user import User
from src.models.base import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


@pytest.fixture
def db_session():
    """Create in-memory database for tests"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = Session(engine)
    yield session
    session.close()


def test_user_creation(db_session):
    """Test User model creation"""
    user = User(
        telegram_id=123456789,
        username="testuser",
        first_name="Test",
        language_code="ru"
    )
    db_session.add(user)
    db_session.commit()

    assert user.id is not None
    assert user.telegram_id == 123456789
    assert user.created_at is not None


def test_user_unique_telegram_id(db_session):
    """Test telegram_id uniqueness constraint"""
    user1 = User(telegram_id=123, username="user1")
    user2 = User(telegram_id=123, username="user2")

    db_session.add(user1)
    db_session.commit()

    db_session.add(user2)
    with pytest.raises(Exception):  # IntegrityError
        db_session.commit()
```

**Step 2: Run test to verify it fails**

Run: `docker-compose exec bot pytest tests/unit/test_models.py::test_user_creation -v`
Expected: FAIL - User model incomplete

**Step 3: Implement User model**

Edit `telegram_bot/src/models/user.py`:

```python
"""User model for Telegram bot users"""
from sqlalchemy import BigInteger, String, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from .base import Base, TimestampMixin


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    telegram_id: Mapped[int] = mapped_column(
        BigInteger,
        unique=True,
        index=True,
        nullable=False
    )
    username: Mapped[str | None] = mapped_column(String(255))
    first_name: Mapped[str | None] = mapped_column(String(255))
    last_name: Mapped[str | None] = mapped_column(String(255))
    language_code: Mapped[str] = mapped_column(
        String(10),
        default="en",
        nullable=False
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )
    notifications_enabled: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    def __repr__(self):
        return f"<User(id={self.id}, telegram_id={self.telegram_id}, username={self.username})>"
```

**Step 4: Run tests to verify User model**

Run: `docker-compose exec bot pytest tests/unit/test_models.py::test_user_creation -v`
Expected: PASS

**Step 5: Write tests for Participant model**

Add to `tests/unit/test_models.py`:

```python
from src.models.participant import Participant


def test_participant_creation(db_session):
    """Test Participant model creation"""
    user = User(telegram_id=123, username="owner")
    db_session.add(user)
    db_session.commit()

    participant = Participant(
        user_id=user.id,
        first_name="John",
        last_name="Doe",
        date_of_birth=datetime(1990, 1, 1),
        gender="M",
        nationality="USA",
        passport_number="AB123456"
    )
    db_session.add(participant)
    db_session.commit()

    assert participant.id is not None
    assert participant.passport_number == "AB123456"
```

**Step 6: Run test to verify it fails**

Run: `docker-compose exec bot pytest tests/unit/test_models.py::test_participant_creation -v`
Expected: FAIL

**Step 7: Implement Participant model**

Edit `telegram_bot/src/models/participant.py`:

```python
"""Participant model for visa applicants"""
from datetime import datetime, date
from sqlalchemy import String, Date, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base, TimestampMixin


class Participant(Base, TimestampMixin):
    __tablename__ = "participants"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    # Personal Information
    first_name: Mapped[str] = mapped_column(String(255), nullable=False)
    last_name: Mapped[str] = mapped_column(String(255), nullable=False)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    gender: Mapped[str] = mapped_column(String(1), nullable=False)  # M/F
    nationality: Mapped[str] = mapped_column(String(100), nullable=False)

    # Passport Information
    passport_number: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False
    )
    passport_issue_date: Mapped[date | None] = mapped_column(Date)
    passport_expiry_date: Mapped[date | None] = mapped_column(Date)
    passport_photo_url: Mapped[str | None] = mapped_column(Text)

    # E-Visa Credentials (encrypted)
    evisa_email: Mapped[str | None] = mapped_column(String(255))
    evisa_password_encrypted: Mapped[str | None] = mapped_column(Text)

    def __repr__(self):
        return f"<Participant(id={self.id}, name={self.first_name} {self.last_name}, passport={self.passport_number})>"
```

**Step 8: Run tests to verify Participant model**

Run: `docker-compose exec bot pytest tests/unit/test_models.py::test_participant_creation -v`
Expected: PASS

**Step 9: Write tests for Visa model**

Add to `tests/unit/test_models.py`:

```python
from src.models.visa import Visa


def test_visa_creation(db_session):
    """Test Visa model creation"""
    user = User(telegram_id=123, username="owner")
    participant = Participant(
        user_id=user.id,
        first_name="John",
        last_name="Doe",
        date_of_birth=datetime(1990, 1, 1),
        gender="M",
        nationality="USA",
        passport_number="AB123456"
    )
    db_session.add(user)
    db_session.add(participant)
    db_session.commit()

    visa = Visa(
        participant_id=participant.id,
        visa_type="B211A",
        application_id="APP123",
        status="TERBIT",
        arrival_date=datetime.now().date(),
        expired_date=(datetime.now() + timedelta(days=60)).date()
    )
    db_session.add(visa)
    db_session.commit()

    assert visa.id is not None
    assert visa.visa_type == "B211A"
    assert visa.is_archived is False


def test_visa_days_until_expiry(db_session):
    """Test days_until_expiry calculated property"""
    visa = Visa(
        participant_id=1,
        visa_type="B211A",
        expired_date=(datetime.now() + timedelta(days=10)).date()
    )

    assert visa.days_until_expiry == 10
```

**Step 10: Run test to verify it fails**

Run: `docker-compose exec bot pytest tests/unit/test_models.py::test_visa_creation -v`
Expected: FAIL

**Step 11: Implement Visa model**

Edit `telegram_bot/src/models/visa.py`:

```python
"""Visa model for visa records"""
from datetime import datetime, date, timedelta
from sqlalchemy import String, Date, ForeignKey, Boolean, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base, TimestampMixin


class Visa(Base, TimestampMixin):
    __tablename__ = "visas"

    id: Mapped[int] = mapped_column(primary_key=True)
    participant_id: Mapped[int] = mapped_column(
        ForeignKey("participants.id", ondelete="CASCADE"),
        nullable=False
    )

    # Visa Details
    visa_type: Mapped[str] = mapped_column(String(50), nullable=False)  # B211A, etc.
    application_id: Mapped[str | None] = mapped_column(String(100), index=True)
    visa_id: Mapped[str | None] = mapped_column(String(100), index=True)

    # Dates
    arrival_date: Mapped[date | None] = mapped_column(Date)
    expired_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    issue_date: Mapped[date | None] = mapped_column(Date)

    # Status
    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="PENDING"
    )  # PENDING, TERBIT, EXPIRED
    is_archived: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    # Extension tracking
    extension_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_checked_at: Mapped[datetime | None] = mapped_column()

    # Portal data
    extend_url: Mapped[str | None] = mapped_column(Text)

    @property
    def days_until_expiry(self) -> int:
        """Calculate days until visa expires"""
        if not self.expired_date:
            return 0
        delta = self.expired_date - date.today()
        return delta.days

    def __repr__(self):
        return f"<Visa(id={self.id}, type={self.visa_type}, status={self.status}, expires={self.expired_date})>"
```

**Step 12: Run all model tests**

Run: `docker-compose exec bot pytest tests/unit/test_models.py -v`
Expected: PASS (all tests)

**Step 13: Commit**

```bash
git add telegram_bot/src/models/ telegram_bot/tests/unit/test_models.py
git commit -m "$(cat <<'EOF'
feat: database models with TDD (User, Participant, Visa)

- User: Telegram user with language preferences
- Participant: Visa applicant with passport data
- Visa: Visa record with expiry tracking
- TimestampMixin for audit trails
- Unit tests with SQLite in-memory database

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
EOF
)"
```

---

### Task 1.3: Alembic Migrations

**Files:**
- Create: `telegram_bot/alembic.ini`
- Create: `telegram_bot/migrations/env.py`
- Create: `telegram_bot/migrations/versions/001_initial_schema.py`
- Create: `telegram_bot/tests/integration/test_migrations.py`

**Step 1: Write test for migration execution**

Create: `telegram_bot/tests/integration/test_migrations.py`

```python
"""Test Alembic migrations"""
import pytest
from alembic import command
from alembic.config import Config


def test_migrations_run_successfully():
    """Test that migrations can be applied"""
    alembic_cfg = Config("alembic.ini")

    # Run upgrade
    command.upgrade(alembic_cfg, "head")

    # Verify by attempting downgrade
    command.downgrade(alembic_cfg, "base")

    # Re-upgrade for clean state
    command.upgrade(alembic_cfg, "head")
```

**Step 2: Run test to verify it fails**

Run: `docker-compose exec bot pytest tests/integration/test_migrations.py -v`
Expected: FAIL - migrations not configured

**Step 3: Initialize Alembic**

Run: `docker-compose exec bot alembic init migrations`

**Step 4: Configure alembic.ini**

Create: `telegram_bot/alembic.ini`

```ini
[alembic]
script_location = migrations
sqlalchemy.url = postgresql://bali_visa_user:dev_password@postgres:5432/bali_visa_bot

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
```

**Step 5: Update migrations/env.py to use models**

Edit `telegram_bot/migrations/env.py`:

```python
"""Alembic environment configuration"""
from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context
import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.models.base import Base
from src.models.user import User
from src.models.participant import Participant
from src.models.visa import Visa
from src.models.document import Document
from src.models.event import Event

config = context.config
fileConfig(config.config_file_name)
target_metadata = Base.metadata


def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

**Step 6: Generate initial migration**

Run: `docker-compose exec bot alembic revision --autogenerate -m "Initial schema"`

**Step 7: Run migrations**

Run: `docker-compose exec bot alembic upgrade head`
Expected: Tables created in PostgreSQL

**Step 8: Run test to verify migrations**

Run: `docker-compose exec bot pytest tests/integration/test_migrations.py -v`
Expected: PASS

**Step 9: Commit**

```bash
git add telegram_bot/alembic.ini telegram_bot/migrations/
git commit -m "$(cat <<'EOF'
feat: alembic migrations for database schema

- Initial schema: users, participants, visas, documents, events
- Auto-generated migration from SQLAlchemy models
- Integration test for migration execution

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
EOF
)"
```

---

### Task 1.4: Database Connection Pooling & Redis

**Files:**
- Create: `telegram_bot/src/database.py`
- Create: `telegram_bot/tests/integration/test_database_pool.py`

**Step 1: Write test for database connection pool**

Create: `telegram_bot/tests/integration/test_database_pool.py`

```python
"""Test database connection pooling"""
import pytest
from src.database import get_db_session, engine


def test_connection_pool_max_connections():
    """Test connection pool respects max_connections limit"""
    sessions = []

    # Create 20 concurrent connections
    for _ in range(20):
        session = next(get_db_session())
        sessions.append(session)

    # Verify all sessions are active
    assert len(sessions) == 20

    # Close all sessions
    for session in sessions:
        session.close()


def test_connection_pool_reuse():
    """Test that connections are reused from pool"""
    session1 = next(get_db_session())
    conn_id_1 = id(session1.connection())
    session1.close()

    session2 = next(get_db_session())
    conn_id_2 = id(session2.connection())
    session2.close()

    # Connection should be reused (same ID)
    assert conn_id_1 == conn_id_2
```

**Step 2: Run test to verify it fails**

Run: `docker-compose exec bot pytest tests/integration/test_database_pool.py -v`
Expected: FAIL - database.py not created

**Step 3: Implement database connection pooling**

Create: `telegram_bot/src/database.py`

```python
"""Database connection and session management"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://bali_visa_user:dev_password@postgres:5432/bali_visa_bot"
)

# Connection pool: max 20 connections, 10 overflow
engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=10,
    pool_pre_ping=True,  # Verify connection health
    echo=False  # Set to True for SQL logging
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db_session() -> Session:
    """
    Dependency for getting database session.
    Use with FastAPI Depends or manually with next().
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**Step 4: Run test to verify connection pooling**

Run: `docker-compose exec bot pytest tests/integration/test_database_pool.py -v`
Expected: PASS

**Step 5: Write test for Redis connection**

Add to `tests/integration/test_database_pool.py`:

```python
from src.database import get_redis_client


def test_redis_connection():
    """Test Redis client connectivity"""
    redis = get_redis_client()

    # Test set/get
    redis.set("test_key", "test_value")
    value = redis.get("test_key")

    assert value.decode() == "test_value"

    # Cleanup
    redis.delete("test_key")


def test_redis_ttl():
    """Test Redis TTL functionality"""
    redis = get_redis_client()

    # Set key with 5 second TTL
    redis.setex("ttl_test", 5, "expires")

    # Verify key exists
    assert redis.exists("ttl_test") == 1

    # Verify TTL is set
    ttl = redis.ttl("ttl_test")
    assert ttl > 0 and ttl <= 5
```

**Step 6: Implement Redis client**

Add to `telegram_bot/src/database.py`:

```python
import redis

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

_redis_client = None


def get_redis_client() -> redis.Redis:
    """
    Get Redis client singleton.
    Used for FSM state storage and caching.
    """
    global _redis_client

    if _redis_client is None:
        _redis_client = redis.from_url(
            REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5
        )

    return _redis_client
```

**Step 7: Run Redis tests**

Run: `docker-compose exec bot pytest tests/integration/test_database_pool.py::test_redis_connection -v`
Expected: PASS

**Step 8: Commit**

```bash
git add telegram_bot/src/database.py telegram_bot/tests/integration/test_database_pool.py
git commit -m "$(cat <<'EOF'
feat: database connection pooling and Redis client

- SQLAlchemy pool: 10 base + 10 overflow connections
- Connection health check (pool_pre_ping)
- Redis client with TTL support
- Integration tests for pool and Redis

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
EOF
)"
```

---

### Task 1.5: Localization Data Seeding

**Files:**
- Create: `telegram_bot/src/models/localization.py`
- Create: `telegram_bot/migrations/versions/002_seed_localization.py`
- Create: `telegram_bot/tests/unit/test_localization.py`

**Step 1: Write test for localization model**

Create: `telegram_bot/tests/unit/test_localization.py`

```python
"""Test localization functionality"""
import pytest
from src.models.localization import Localization, get_text


def test_get_text_russian(db_session):
    """Test getting Russian translation"""
    loc = Localization(
        key="welcome_message",
        language="ru",
        text="Добро пожаловать!"
    )
    db_session.add(loc)
    db_session.commit()

    text = get_text("welcome_message", "ru", db_session)
    assert text == "Добро пожаловать!"


def test_get_text_fallback_to_english(db_session):
    """Test fallback to English when translation missing"""
    loc_en = Localization(
        key="missing_key",
        language="en",
        text="English fallback"
    )
    db_session.add(loc_en)
    db_session.commit()

    # Request Russian, but only English exists
    text = get_text("missing_key", "ru", db_session)
    assert text == "English fallback"


def test_get_text_missing_key(db_session):
    """Test handling of completely missing key"""
    text = get_text("nonexistent_key", "ru", db_session)
    assert text == "nonexistent_key"  # Returns key itself
```

**Step 2: Run test to verify it fails**

Run: `docker-compose exec bot pytest tests/unit/test_localization.py -v`
Expected: FAIL - Localization model not created

**Step 3: Implement Localization model**

Create: `telegram_bot/src/models/localization.py`

```python
"""Localization model for multi-language support"""
from sqlalchemy import String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, Session
from .base import Base, TimestampMixin


class Localization(Base, TimestampMixin):
    __tablename__ = "localization"

    __table_args__ = (
        UniqueConstraint('key', 'language', name='uq_key_language'),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    key: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    language: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)

    def __repr__(self):
        return f"<Localization(key={self.key}, lang={self.language})>"


def get_text(key: str, language: str, db: Session) -> str:
    """
    Get localized text for key and language.
    Falls back to English if translation not found.
    Returns key itself if completely missing.
    """
    # Try requested language
    loc = db.query(Localization).filter_by(
        key=key,
        language=language
    ).first()

    if loc:
        return loc.text

    # Fallback to English
    if language != "en":
        loc = db.query(Localization).filter_by(
            key=key,
            language="en"
        ).first()

        if loc:
            return loc.text

    # Return key itself if missing
    return key
```

**Step 4: Run tests to verify Localization model**

Run: `docker-compose exec bot pytest tests/unit/test_localization.py -v`
Expected: PASS

**Step 5: Create migration to seed localization data**

Create: `telegram_bot/migrations/versions/002_seed_localization.py`

```python
"""Seed initial localization data

Revision ID: 002
Revises: 001
Create Date: 2026-02-03
"""
from alembic import op
import sqlalchemy as sa
from datetime import datetime


revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade():
    # Create localization table
    op.create_table(
        'localization',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('key', sa.String(255), nullable=False),
        sa.Column('language', sa.String(10), nullable=False),
        sa.Column('text', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('key', 'language', name='uq_key_language')
    )
    op.create_index('ix_localization_key', 'localization', ['key'])
    op.create_index('ix_localization_language', 'localization', ['language'])

    # Seed data
    now = datetime.utcnow()
    localization_data = [
        # Welcome & Onboarding
        {'key': 'welcome_message', 'language': 'en', 'text': 'Welcome to Bali Visa Assistant!'},
        {'key': 'welcome_message', 'language': 'ru', 'text': 'Добро пожаловать в Bali Visa Assistant!'},
        {'key': 'choose_language', 'language': 'en', 'text': 'Choose your language:'},
        {'key': 'choose_language', 'language': 'ru', 'text': 'Выберите язык:'},

        # Onboarding - Passport Upload
        {'key': 'upload_passport', 'language': 'en', 'text': 'Please upload a clear photo of your passport'},
        {'key': 'upload_passport', 'language': 'ru', 'text': 'Пожалуйста, загрузите четкое фото вашего паспорта'},
        {'key': 'reading_passport', 'language': 'en', 'text': '📄 Reading your document...'},
        {'key': 'reading_passport', 'language': 'ru', 'text': '📄 Читаем ваш документ...'},
        {'key': 'ocr_success', 'language': 'en', 'text': '✅ Data extracted successfully! Please confirm:'},
        {'key': 'ocr_success', 'language': 'ru', 'text': '✅ Данные извлечены успешно! Подтвердите:'},

        # E-Visa Credentials
        {'key': 'evisa_credentials', 'language': 'en', 'text': 'Do you have an e-Visa account?'},
        {'key': 'evisa_credentials', 'language': 'ru', 'text': 'У вас есть аккаунт на e-Visa?'},
        {'key': 'enter_email', 'language': 'en', 'text': 'Enter your e-Visa email:'},
        {'key': 'enter_email', 'language': 'ru', 'text': 'Введите ваш email от e-Visa:'},
        {'key': 'enter_password', 'language': 'en', 'text': 'Enter your e-Visa password:'},
        {'key': 'enter_password', 'language': 'ru', 'text': 'Введите ваш пароль от e-Visa:'},

        # Main Menu
        {'key': 'main_menu', 'language': 'en', 'text': '🏠 MAIN MENU'},
        {'key': 'main_menu', 'language': 'ru', 'text': '🏠 ГЛАВНОЕ МЕНЮ'},
        {'key': 'my_visas', 'language': 'en', 'text': '📄 My Visas'},
        {'key': 'my_visas', 'language': 'ru', 'text': '📄 Мои визы'},
        {'key': 'settings', 'language': 'en', 'text': '⚙️ Settings'},
        {'key': 'settings', 'language': 'ru', 'text': '⚙️ Настройки'},

        # Visa Status
        {'key': 'visa_active', 'language': 'en', 'text': '✅ Active ({days} days remaining)'},
        {'key': 'visa_active', 'language': 'ru', 'text': '✅ Активна ({days} дней осталось)'},
        {'key': 'visa_warning', 'language': 'en', 'text': '⚠️ Expiring soon ({days} days)'},
        {'key': 'visa_warning', 'language': 'ru', 'text': '⚠️ Истекает скоро ({days} дней)'},
        {'key': 'visa_urgent', 'language': 'en', 'text': '🚨 Urgent: {days} days left'},
        {'key': 'visa_urgent', 'language': 'ru', 'text': '🚨 Срочно: {days} дней осталось'},

        # Visa Actions
        {'key': 'check_status', 'language': 'en', 'text': '🔄 Check Status'},
        {'key': 'check_status', 'language': 'ru', 'text': '🔄 Проверить статус'},
        {'key': 'archive_visa', 'language': 'en', 'text': '📦 Archive'},
        {'key': 'archive_visa', 'language': 'ru', 'text': '📦 Архивировать'},
        {'key': 'restore_visa', 'language': 'en', 'text': '✅ Restore Tracking'},
        {'key': 'restore_visa', 'language': 'ru', 'text': '✅ Возобновить отслеживание'},

        # Settings
        {'key': 'language_settings', 'language': 'en', 'text': '🌐 Language'},
        {'key': 'language_settings', 'language': 'ru', 'text': '🌐 Язык'},
        {'key': 'notifications_toggle', 'language': 'en', 'text': '🔔 Notifications'},
        {'key': 'notifications_toggle', 'language': 'ru', 'text': '🔔 Уведомления'},
        {'key': 'delete_data', 'language': 'en', 'text': '🗑️ Delete All Data'},
        {'key': 'delete_data', 'language': 'ru', 'text': '🗑️ Удалить все данные'},

        # Buttons
        {'key': 'btn_back', 'language': 'en', 'text': '◀️ Back'},
        {'key': 'btn_back', 'language': 'ru', 'text': '◀️ Назад'},
        {'key': 'btn_confirm', 'language': 'en', 'text': '✅ Confirm'},
        {'key': 'btn_confirm', 'language': 'ru', 'text': '✅ Подтвердить'},
        {'key': 'btn_cancel', 'language': 'en', 'text': '❌ Cancel'},
        {'key': 'btn_cancel', 'language': 'ru', 'text': '❌ Отмена'},
    ]

    # Insert data
    op.bulk_insert(
        sa.table(
            'localization',
            sa.column('key', sa.String),
            sa.column('language', sa.String),
            sa.column('text', sa.Text),
            sa.column('created_at', sa.DateTime),
            sa.column('updated_at', sa.DateTime),
        ),
        [
            {
                **item,
                'created_at': now,
                'updated_at': now
            }
            for item in localization_data
        ]
    )


def downgrade():
    op.drop_index('ix_localization_language', 'localization')
    op.drop_index('ix_localization_key', 'localization')
    op.drop_table('localization')
```

**Step 6: Run migration to seed data**

Run: `docker-compose exec bot alembic upgrade head`
Expected: Localization table created and seeded

**Step 7: Write integration test to verify seeded data**

Add to `tests/integration/test_migrations.py`:

```python
def test_localization_seeded():
    """Test that localization data is seeded"""
    from src.database import get_db_session
    from src.models.localization import get_text

    db = next(get_db_session())

    # Test Russian text
    text_ru = get_text("welcome_message", "ru", db)
    assert "Добро пожаловать" in text_ru

    # Test English text
    text_en = get_text("welcome_message", "en", db)
    assert "Welcome" in text_en

    db.close()
```

**Step 8: Run test to verify seeded data**

Run: `docker-compose exec bot pytest tests/integration/test_migrations.py::test_localization_seeded -v`
Expected: PASS

**Step 9: Commit**

```bash
git add telegram_bot/src/models/localization.py telegram_bot/migrations/versions/002_seed_localization.py telegram_bot/tests/
git commit -m "$(cat <<'EOF'
feat: localization with RU+EN seed data

- Localization model with unique key+language constraint
- get_text() helper with English fallback
- Migration seeds 50+ key phrases (RU/EN)
- Unit tests for localization logic

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
EOF
)"
```

---

## PHASE 2: OCR Pipeline & Backend API

### Task 2.1: OCR Engine Integration - Tesseract

**Files:**
- Create: `telegram_bot/src/ocr/__init__.py`
- Create: `telegram_bot/src/ocr/tesseract_engine.py`
- Create: `telegram_bot/tests/unit/test_ocr_tesseract.py`
- Create: `telegram_bot/tests/fixtures/passport_sample.jpg` (mock)

**Step 1: Write test for Tesseract OCR**

Create: `telegram_bot/tests/unit/test_ocr_tesseract.py`

```python
"""Test Tesseract OCR engine"""
import pytest
from pathlib import Path
from src.ocr.tesseract_engine import TesseractEngine, PassportData


@pytest.fixture
def sample_passport_image():
    """Path to sample passport image"""
    return Path(__file__).parent.parent / "fixtures" / "passport_sample.jpg"


def test_tesseract_extract_passport_data(sample_passport_image):
    """Test Tesseract extracts passport data"""
    engine = TesseractEngine()
    result = engine.extract_passport_data(str(sample_passport_image))

    assert result is not None
    assert result.confidence > 0.0
    assert result.first_name is not None
    assert result.passport_number is not None


def test_tesseract_timeout():
    """Test Tesseract respects timeout"""
    engine = TesseractEngine(timeout=1)

    # Large image that takes > 1 second
    with pytest.raises(TimeoutError):
        engine.extract_passport_data("large_image.jpg", timeout=1)
```

**Step 2: Run test to verify it fails**

Run: `docker-compose exec bot pytest tests/unit/test_ocr_tesseract.py -v`
Expected: FAIL - TesseractEngine not implemented

**Step 3: Implement Tesseract OCR engine**

Create: `telegram_bot/src/ocr/tesseract_engine.py`

```python
"""Tesseract OCR engine for passport recognition"""
import pytesseract
from PIL import Image
from dataclasses import dataclass
from typing import Optional
import re


@dataclass
class PassportData:
    """Extracted passport data"""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    passport_number: Optional[str] = None
    nationality: Optional[str] = None
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    confidence: float = 0.0
    raw_text: str = ""


class TesseractEngine:
    """Tesseract OCR engine wrapper"""

    def __init__(self, timeout: int = 60):
        self.timeout = timeout

    def extract_passport_data(self, image_path: str, timeout: Optional[int] = None) -> PassportData:
        """
        Extract passport data from image using Tesseract.

        Args:
            image_path: Path to passport image
            timeout: Max processing time in seconds

        Returns:
            PassportData with extracted fields

        Raises:
            TimeoutError: If processing exceeds timeout
        """
        timeout = timeout or self.timeout

        try:
            # Open image
            img = Image.open(image_path)

            # Run OCR
            ocr_data = pytesseract.image_to_data(
                img,
                lang='eng+rus',
                output_type=pytesseract.Output.DICT,
                timeout=timeout
            )

            # Extract raw text
            raw_text = pytesseract.image_to_string(img, lang='eng+rus', timeout=timeout)

            # Calculate average confidence
            confidences = [int(c) for c in ocr_data['conf'] if int(c) > 0]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0

            # Extract structured data
            passport_data = self._parse_passport_text(raw_text)
            passport_data.confidence = avg_confidence / 100.0
            passport_data.raw_text = raw_text

            return passport_data

        except RuntimeError as e:
            if "timeout" in str(e).lower():
                raise TimeoutError(f"Tesseract OCR timeout after {timeout}s")
            raise

    def _parse_passport_text(self, text: str) -> PassportData:
        """
        Parse passport text to extract structured fields.
        Uses regex patterns for common passport formats.
        """
        data = PassportData()

        # Passport number pattern (e.g., AB1234567)
        passport_pattern = r'\b[A-Z]{2}\d{7}\b'
        match = re.search(passport_pattern, text)
        if match:
            data.passport_number = match.group()

        # Name pattern (look for lines with "Surname" or "Given names")
        lines = text.split('\n')
        for i, line in enumerate(lines):
            if 'surname' in line.lower() and i + 1 < len(lines):
                data.last_name = lines[i + 1].strip()
            if 'given' in line.lower() and i + 1 < len(lines):
                data.first_name = lines[i + 1].strip()

        # Date of birth pattern (DD.MM.YYYY or DD/MM/YYYY)
        dob_pattern = r'\b\d{2}[./-]\d{2}[./-]\d{4}\b'
        match = re.search(dob_pattern, text)
        if match:
            data.date_of_birth = match.group()

        # Gender (M/F)
        if re.search(r'\bM\b', text):
            data.gender = 'M'
        elif re.search(r'\bF\b', text):
            data.gender = 'F'

        # Nationality pattern (3-letter code)
        nat_pattern = r'\b[A-Z]{3}\b'
        matches = re.findall(nat_pattern, text)
        if matches:
            # Take first 3-letter code (likely nationality)
            data.nationality = matches[0]

        return data
```

**Step 4: Create mock passport image for tests**

Run: `docker-compose exec bot python -c "from PIL import Image, ImageDraw, ImageFont; img = Image.new('RGB', (800, 600), 'white'); d = ImageDraw.Draw(img); d.text((50, 50), 'PASSPORT', fill='black'); d.text((50, 100), 'Surname: DOE', fill='black'); d.text((50, 130), 'Given names: JOHN', fill='black'); d.text((50, 160), 'Passport No: AB1234567', fill='black'); d.text((50, 190), 'Nationality: USA', fill='black'); d.text((50, 220), 'Date of birth: 15.01.1990', fill='black'); d.text((50, 250), 'Gender: M', fill='black'); img.save('tests/fixtures/passport_sample.jpg')"`

**Step 5: Run tests to verify Tesseract engine**

Run: `docker-compose exec bot pytest tests/unit/test_ocr_tesseract.py::test_tesseract_extract_passport_data -v`
Expected: PASS

**Step 6: Commit**

```bash
git add telegram_bot/src/ocr/tesseract_engine.py telegram_bot/tests/unit/test_ocr_tesseract.py telegram_bot/tests/fixtures/
git commit -m "$(cat <<'EOF'
feat: tesseract OCR engine with passport parsing

- TesseractEngine with timeout support
- Regex-based passport field extraction
- PassportData dataclass for structured output
- Mock passport image for testing

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
EOF
)"
```

---

### Task 2.2: OCR Ensemble Voting System

**Files:**
- Create: `telegram_bot/src/ocr/easyocr_engine.py`
- Create: `telegram_bot/src/ocr/paddleocr_engine.py`
- Create: `telegram_bot/src/ocr/ensemble.py`
- Create: `telegram_bot/tests/unit/test_ocr_ensemble.py`

**Step 1: Write test for ensemble voting**

Create: `telegram_bot/tests/unit/test_ocr_ensemble.py`

```python
"""Test OCR ensemble voting system"""
import pytest
from src.ocr.ensemble import OCREnsemble
from src.ocr.tesseract_engine import PassportData


def test_ensemble_voting_unanimous():
    """Test ensemble when all engines agree"""
    ensemble = OCREnsemble()

    # Mock results from 3 engines
    results = [
        PassportData(
            first_name="JOHN",
            last_name="DOE",
            passport_number="AB1234567",
            confidence=0.90
        ),
        PassportData(
            first_name="JOHN",
            last_name="DOE",
            passport_number="AB1234567",
            confidence=0.85
        ),
        PassportData(
            first_name="JOHN",
            last_name="DOE",
            passport_number="AB1234567",
            confidence=0.92
        ),
    ]

    final = ensemble.vote(results)

    assert final.first_name == "JOHN"
    assert final.last_name == "DOE"
    assert final.passport_number == "AB1234567"
    assert final.confidence > 0.90  # High confidence when all agree


def test_ensemble_voting_majority():
    """Test ensemble with 2/3 majority"""
    ensemble = OCREnsemble()

    results = [
        PassportData(first_name="JOHN", confidence=0.90),
        PassportData(first_name="JOHN", confidence=0.85),
        PassportData(first_name="JON", confidence=0.60),  # Outlier
    ]

    final = ensemble.vote(results)

    assert final.first_name == "JOHN"  # Majority wins
    assert 0.70 < final.confidence < 0.90  # Medium confidence


def test_ensemble_voting_no_consensus():
    """Test ensemble when all engines disagree"""
    ensemble = OCREnsemble()

    results = [
        PassportData(first_name="JOHN", confidence=0.70),
        PassportData(first_name="JON", confidence=0.65),
        PassportData(first_name="JOAN", confidence=0.60),
    ]

    final = ensemble.vote(results)

    # Should pick highest confidence
    assert final.first_name == "JOHN"
    assert final.confidence < 0.70  # Low confidence due to disagreement
```

**Step 2: Run test to verify it fails**

Run: `docker-compose exec bot pytest tests/unit/test_ocr_ensemble.py -v`
Expected: FAIL - OCREnsemble not implemented

**Step 3: Implement EasyOCR engine (stub)**

Create: `telegram_bot/src/ocr/easyocr_engine.py`

```python
"""EasyOCR engine for passport recognition"""
import easyocr
from .tesseract_engine import PassportData


class EasyOCREngine:
    """EasyOCR engine wrapper"""

    def __init__(self, timeout: int = 60):
        self.timeout = timeout
        self.reader = easyocr.Reader(['en', 'ru'], gpu=False)

    def extract_passport_data(self, image_path: str, timeout: int = None) -> PassportData:
        """
        Extract passport data using EasyOCR.
        Similar interface to TesseractEngine.
        """
        timeout = timeout or self.timeout

        # Run EasyOCR
        results = self.reader.readtext(image_path)

        # Extract text and confidence
        texts = [text for (_, text, conf) in results]
        confidences = [conf for (_, text, conf) in results]

        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        raw_text = ' '.join(texts)

        # Parse using same logic as Tesseract
        from .tesseract_engine import TesseractEngine
        temp_engine = TesseractEngine()
        data = temp_engine._parse_passport_text(raw_text)
        data.confidence = avg_confidence
        data.raw_text = raw_text

        return data
```

**Step 4: Implement PaddleOCR engine (stub)**

Create: `telegram_bot/src/ocr/paddleocr_engine.py`

```python
"""PaddleOCR engine for passport recognition"""
from paddleocr import PaddleOCR
from .tesseract_engine import PassportData


class PaddleOCREngine:
    """PaddleOCR engine wrapper"""

    def __init__(self, timeout: int = 60):
        self.timeout = timeout
        self.reader = PaddleOCR(lang='en', use_gpu=False, show_log=False)

    def extract_passport_data(self, image_path: str, timeout: int = None) -> PassportData:
        """
        Extract passport data using PaddleOCR.
        Similar interface to TesseractEngine.
        """
        timeout = timeout or self.timeout

        # Run PaddleOCR
        results = self.reader.ocr(image_path, cls=True)

        # Extract text and confidence
        texts = []
        confidences = []

        for line in results[0]:
            texts.append(line[1][0])
            confidences.append(line[1][1])

        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        raw_text = ' '.join(texts)

        # Parse using same logic as Tesseract
        from .tesseract_engine import TesseractEngine
        temp_engine = TesseractEngine()
        data = temp_engine._parse_passport_text(raw_text)
        data.confidence = avg_confidence
        data.raw_text = raw_text

        return data
```

**Step 5: Implement ensemble voting algorithm**

Create: `telegram_bot/src/ocr/ensemble.py`

```python
"""OCR Ensemble voting system for 95%+ accuracy"""
from typing import List, Optional
from collections import Counter
from .tesseract_engine import PassportData
import statistics


class OCREnsemble:
    """
    Ensemble voting system for OCR results.
    Combines 3 engines using majority voting and confidence scoring.
    """

    def vote(self, results: List[PassportData]) -> PassportData:
        """
        Combine results from multiple OCR engines.

        Algorithm:
        1. For each field, count occurrences
        2. Pick most common value (majority vote)
        3. If no majority, pick highest confidence
        4. Calculate final confidence based on agreement

        Args:
            results: List of PassportData from different engines

        Returns:
            Final PassportData with voted fields
        """
        if not results:
            return PassportData()

        if len(results) == 1:
            return results[0]

        final = PassportData()

        # Vote on each field
        final.first_name = self._vote_field([r.first_name for r in results], results)
        final.last_name = self._vote_field([r.last_name for r in results], results)
        final.passport_number = self._vote_field([r.passport_number for r in results], results)
        final.nationality = self._vote_field([r.nationality for r in results], results)
        final.date_of_birth = self._vote_field([r.date_of_birth for r in results], results)
        final.gender = self._vote_field([r.gender for r in results], results)

        # Calculate confidence
        final.confidence = self._calculate_confidence(results, final)

        return final

    def _vote_field(self, values: List[Optional[str]], results: List[PassportData]) -> Optional[str]:
        """
        Vote on single field using majority voting.
        """
        # Remove None values
        valid_values = [v for v in values if v is not None]

        if not valid_values:
            return None

        # Count occurrences
        counter = Counter(valid_values)
        most_common = counter.most_common(2)

        # If unanimous or clear majority
        if len(most_common) == 1 or most_common[0][1] > most_common[1][1]:
            return most_common[0][0]

        # Tie - pick highest confidence source
        tied_values = [v for v, count in most_common if count == most_common[0][1]]

        # Find result with highest confidence for this field
        best_result = max(
            [r for r in results if getattr(r, 'confidence', 0) > 0],
            key=lambda r: r.confidence,
            default=results[0]
        )

        # Return value from best result if it's in tied values
        for value in values:
            if value in tied_values:
                return value

        return tied_values[0]

    def _calculate_confidence(self, results: List[PassportData], final: PassportData) -> float:
        """
        Calculate final confidence based on:
        1. Average engine confidence
        2. Agreement between engines (consensus bonus)
        """
        avg_confidence = statistics.mean([r.confidence for r in results])

        # Calculate agreement score
        fields = ['first_name', 'last_name', 'passport_number', 'nationality', 'date_of_birth', 'gender']
        agreements = []

        for field in fields:
            final_value = getattr(final, field)
            if final_value is None:
                continue

            # Count how many engines agree with final value
            matching = sum(1 for r in results if getattr(r, field) == final_value)
            agreement = matching / len(results)
            agreements.append(agreement)

        consensus_bonus = statistics.mean(agreements) if agreements else 0.5

        # Final confidence: weighted average
        final_confidence = (0.6 * avg_confidence) + (0.4 * consensus_bonus)

        return min(final_confidence, 1.0)
```

**Step 6: Run tests to verify ensemble voting**

Run: `docker-compose exec bot pytest tests/unit/test_ocr_ensemble.py -v`
Expected: PASS

**Step 7: Commit**

```bash
git add telegram_bot/src/ocr/
git commit -m "$(cat <<'EOF'
feat: OCR ensemble with 3-engine voting system

- EasyOCR engine wrapper (90% accuracy target)
- PaddleOCR engine wrapper (70-90% accuracy target)
- Ensemble voting algorithm (majority vote + confidence)
- Target: 95%+ combined accuracy
- Unit tests for voting scenarios

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
EOF
)"
```

---

### Task 2.3: FastAPI Backend with OCR Endpoint

**Files:**
- Create: `telegram_bot/src/api/__init__.py`
- Create: `telegram_bot/src/api/main.py`
- Create: `telegram_bot/src/api/routers/ocr.py`
- Create: `telegram_bot/tests/integration/test_api_ocr.py`

**Step 1: Write test for OCR API endpoint**

Create: `telegram_bot/tests/integration/test_api_ocr.py`

```python
"""Test FastAPI OCR endpoints"""
import pytest
from fastapi.testclient import TestClient
from pathlib import Path


@pytest.fixture
def api_client():
    """FastAPI test client"""
    from src.api.main import app
    return TestClient(app)


@pytest.fixture
def sample_passport():
    """Sample passport image"""
    return Path(__file__).parent.parent / "fixtures" / "passport_sample.jpg"


def test_ocr_endpoint_success(api_client, sample_passport):
    """Test OCR endpoint with valid passport"""
    with open(sample_passport, 'rb') as f:
        response = api_client.post(
            "/api/v1/ocr/passport",
            files={"file": ("passport.jpg", f, "image/jpeg")}
        )

    assert response.status_code == 200
    data = response.json()

    assert "first_name" in data
    assert "passport_number" in data
    assert "confidence" in data
    assert data["confidence"] > 0.5


def test_ocr_endpoint_invalid_file(api_client):
    """Test OCR endpoint with invalid file"""
    response = api_client.post(
        "/api/v1/ocr/passport",
        files={"file": ("test.txt", b"not an image", "text/plain")}
    )

    assert response.status_code == 400
    assert "error" in response.json()


def test_ocr_endpoint_timeout(api_client):
    """Test OCR endpoint respects timeout"""
    # TODO: Mock slow OCR processing
    pass
```

**Step 2: Run test to verify it fails**

Run: `docker-compose exec bot pytest tests/integration/test_api_ocr.py::test_ocr_endpoint_success -v`
Expected: FAIL - FastAPI not configured

**Step 3: Implement FastAPI application**

Create: `telegram_bot/src/api/main.py`

```python
"""FastAPI application for Telegram Bot backend"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import ocr

app = FastAPI(
    title="Bali Visa Bot API",
    description="Backend API for Telegram visa management bot",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(ocr.router, prefix="/api/v1/ocr", tags=["OCR"])


@app.get("/")
async def root():
    return {"message": "Bali Visa Bot API", "status": "running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

**Step 4: Implement OCR router**

Create: `telegram_bot/src/api/routers/ocr.py`

```python
"""OCR API endpoints"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Dict
import tempfile
import os
from pathlib import Path

from src.ocr.tesseract_engine import TesseractEngine, PassportData
from src.ocr.easyocr_engine import EasyOCREngine
from src.ocr.paddleocr_engine import PaddleOCREngine
from src.ocr.ensemble import OCREnsemble

router = APIRouter()


@router.post("/passport", response_model=Dict)
async def extract_passport_data(
    file: UploadFile = File(...),
    use_ensemble: bool = True
) -> Dict:
    """
    Extract passport data from uploaded image using OCR.

    Args:
        file: Passport image (JPEG, PNG)
        use_ensemble: Use 3-engine ensemble (default: True)

    Returns:
        Extracted passport data with confidence score

    Raises:
        400: Invalid file format
        500: OCR processing error
    """
    # Validate file type
    if not file.content_type.startswith('image/'):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Must be an image (JPEG, PNG)"
        )

    # Save uploaded file temporarily
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name

        if use_ensemble:
            # Run all 3 engines
            engine1 = TesseractEngine(timeout=60)
            engine2 = EasyOCREngine(timeout=60)
            engine3 = PaddleOCREngine(timeout=60)

            result1 = engine1.extract_passport_data(tmp_path)
            result2 = engine2.extract_passport_data(tmp_path)
            result3 = engine3.extract_passport_data(tmp_path)

            # Vote
            ensemble = OCREnsemble()
            final_result = ensemble.vote([result1, result2, result3])
        else:
            # Use only Tesseract
            engine = TesseractEngine(timeout=60)
            final_result = engine.extract_passport_data(tmp_path)

        # Convert to dict
        return {
            "first_name": final_result.first_name,
            "last_name": final_result.last_name,
            "passport_number": final_result.passport_number,
            "nationality": final_result.nationality,
            "date_of_birth": final_result.date_of_birth,
            "gender": final_result.gender,
            "confidence": final_result.confidence,
            "raw_text": final_result.raw_text[:500]  # Truncate
        }

    except TimeoutError:
        raise HTTPException(
            status_code=408,
            detail="OCR processing timeout (max 60 seconds)"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"OCR processing error: {str(e)}"
        )
    finally:
        # Cleanup temp file
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
```

**Step 5: Run tests to verify OCR API**

Run: `docker-compose exec bot pytest tests/integration/test_api_ocr.py::test_ocr_endpoint_success -v`
Expected: PASS

**Step 6: Test API manually**

Run: `docker-compose up -d && docker-compose exec bot uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload`

Visit: `http://localhost:8000/docs` (Swagger UI)

**Step 7: Commit**

```bash
git add telegram_bot/src/api/
git commit -m "$(cat <<'EOF'
feat: FastAPI backend with OCR endpoint

- FastAPI app with CORS middleware
- POST /api/v1/ocr/passport endpoint
- 3-engine ensemble OCR (optional)
- 60-second timeout handling
- Integration tests with TestClient

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
EOF
)"
```

---

## PHASE 3: Telegram Bot Core

### Task 3.1: aiogram Bot Setup & State Machine

**Files:**
- Create: `telegram_bot/src/bot/__init__.py`
- Create: `telegram_bot/src/bot/main.py`
- Create: `telegram_bot/src/bot/states.py`
- Create: `telegram_bot/tests/unit/test_bot_states.py`

**Step 1: Write test for bot initialization**

Create: `telegram_bot/tests/unit/test_bot_states.py`

```python
"""Test bot state machine"""
import pytest
from aiogram.fsm.state import State, StatesGroup
from src.bot.states import OnboardingStates, MainMenuStates


def test_onboarding_states_defined():
    """Test onboarding states are properly defined"""
    assert hasattr(OnboardingStates, 'language_selection')
    assert hasattr(OnboardingStates, 'passport_upload')
    assert hasattr(OnboardingStates, 'passport_confirmation')
    assert hasattr(OnboardingStates, 'evisa_credentials')
    assert hasattr(OnboardingStates, 'first_check')

    # Check they are State instances
    assert isinstance(OnboardingStates.language_selection, State)


def test_main_menu_states_defined():
    """Test main menu states are properly defined"""
    assert hasattr(MainMenuStates, 'main')
    assert hasattr(MainMenuStates, 'visas_list')
    assert hasattr(MainMenuStates, 'visa_detail')
    assert hasattr(MainMenuStates, 'settings')
```

**Step 2: Run test to verify it fails**

Run: `docker-compose exec bot pytest tests/unit/test_bot_states.py -v`
Expected: FAIL - states not defined

**Step 3: Implement bot states**

Create: `telegram_bot/src/bot/states.py`

```python
"""FSM States for Telegram Bot"""
from aiogram.fsm.state import State, StatesGroup


class OnboardingStates(StatesGroup):
    """Onboarding flow states"""
    language_selection = State()
    passport_upload = State()
    passport_confirmation = State()
    evisa_credentials = State()
    evisa_email = State()
    evisa_password = State()
    first_check = State()
    complete = State()


class MainMenuStates(StatesGroup):
    """Main menu states"""
    main = State()
    visas_list = State()
    visa_detail = State()
    visa_archive = State()
    settings = State()
    settings_language = State()
    settings_delete_data = State()


class VisaCheckStates(StatesGroup):
    """Visa checking states"""
    checking = State()
    result = State()
```

**Step 4: Run tests to verify states**

Run: `docker-compose exec bot pytest tests/unit/test_bot_states.py -v`
Expected: PASS

**Step 5: Implement bot initialization**

Create: `telegram_bot/src/bot/main.py`

```python
"""Main Telegram Bot entry point"""
import asyncio
import logging
import os
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.storage.redis import RedisStorage
from redis.asyncio import Redis

from src.bot.middleware.logging import LoggingMiddleware
from src.bot.middleware.language import LanguageMiddleware
from src.bot.routers import onboarding, visas, settings, common

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Environment
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
ENV = os.getenv("ENV", "dev")


async def main():
    """Start the bot"""
    # Initialize bot
    bot = Bot(token=BOT_TOKEN)

    # Storage: Redis for prod, Memory for dev
    if ENV == "production":
        redis = Redis.from_url(REDIS_URL)
        storage = RedisStorage(redis)
        logger.info("Using Redis storage for FSM")
    else:
        storage = MemoryStorage()
        logger.info("Using Memory storage for FSM (dev mode)")

    # Dispatcher
    dp = Dispatcher(storage=storage)

    # Middleware
    dp.message.middleware(LoggingMiddleware())
    dp.message.middleware(LanguageMiddleware())
    dp.callback_query.middleware(LoggingMiddleware())
    dp.callback_query.middleware(LanguageMiddleware())

    # Routers
    dp.include_router(common.router)
    dp.include_router(onboarding.router)
    dp.include_router(visas.router)
    dp.include_router(settings.router)

    logger.info("Bot started")

    # Start polling
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
```

**Step 6: Commit**

```bash
git add telegram_bot/src/bot/
git commit -m "$(cat <<'EOF'
feat: aiogram bot initialization with FSM states

- Bot states: Onboarding, MainMenu, VisaCheck
- Redis storage for production, Memory for dev
- Middleware: Logging, Language
- Router structure: onboarding, visas, settings, common

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
EOF
)"
```

---

### Task 3.2: Middleware (Logging & Language)

**Files:**
- Create: `telegram_bot/src/bot/middleware/__init__.py`
- Create: `telegram_bot/src/bot/middleware/logging.py`
- Create: `telegram_bot/src/bot/middleware/language.py`
- Create: `telegram_bot/tests/unit/test_middleware.py`

**Step 1: Write test for logging middleware**

Create: `telegram_bot/tests/unit/test_middleware.py`

```python
"""Test bot middleware"""
import pytest
from unittest.mock import AsyncMock, MagicMock
from src.bot.middleware.logging import LoggingMiddleware
from src.bot.middleware.language import LanguageMiddleware


@pytest.mark.asyncio
async def test_logging_middleware():
    """Test logging middleware logs messages"""
    middleware = LoggingMiddleware()

    # Mock message
    message = MagicMock()
    message.from_user.id = 123456
    message.from_user.username = "testuser"
    message.text = "/start"

    # Mock handler
    handler = AsyncMock()

    # Mock data
    data = {}

    # Call middleware
    await middleware(handler, message, data)

    # Verify handler was called
    handler.assert_called_once()


@pytest.mark.asyncio
async def test_language_middleware_sets_lang():
    """Test language middleware sets user language in data"""
    middleware = LanguageMiddleware()

    # Mock message with user language
    message = MagicMock()
    message.from_user.id = 123456
    message.from_user.language_code = "ru"

    # Mock handler
    handler = AsyncMock()

    # Data dict to store language
    data = {}

    # Call middleware
    await middleware(handler, message, data)

    # Verify language was set
    assert "user_language" in data
    assert data["user_language"] == "ru"

    # Verify handler was called
    handler.assert_called_once()
```

**Step 2: Run test to verify it fails**

Run: `docker-compose exec bot pytest tests/unit/test_middleware.py -v`
Expected: FAIL - middleware not implemented

**Step 3: Implement logging middleware**

Create: `telegram_bot/src/bot/middleware/logging.py`

```python
"""Logging middleware for all bot updates"""
import logging
from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseMiddleware):
    """
    Logs all incoming messages and callback queries.
    Useful for debugging and audit trail.
    """

    async def __call__(
        self,
        handler: Callable[[Message | CallbackQuery, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        """Log event and call next handler"""

        if isinstance(event, Message):
            logger.info(
                f"Message from user {event.from_user.id} (@{event.from_user.username}): "
                f"{event.text[:100] if event.text else '[media]'}"
            )
        elif isinstance(event, CallbackQuery):
            logger.info(
                f"Callback from user {event.from_user.id} (@{event.from_user.username}): "
                f"{event.data}"
            )

        # Call next handler
        return await handler(event, data)
```

**Step 4: Implement language middleware**

Create: `telegram_bot/src/bot/middleware/language.py`

```python
"""Language middleware for localization"""
import logging
from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery

from src.database import get_db_session
from src.models.user import User
from src.models.localization import get_text

logger = logging.getLogger(__name__)


class LanguageMiddleware(BaseMiddleware):
    """
    Sets user language in request context.
    Fetches from database or uses Telegram default.
    """

    async def __call__(
        self,
        handler: Callable[[Message | CallbackQuery, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        """Set language and provide localization helper"""

        user_id = event.from_user.id
        db = next(get_db_session())

        try:
            # Fetch user from database
            user = db.query(User).filter_by(telegram_id=user_id).first()

            if user:
                language = user.language_code
            else:
                # Use Telegram's language code
                language = event.from_user.language_code or "en"

                # Normalize to supported languages
                if language not in ["en", "ru"]:
                    language = "en"

            # Add to data context
            data["user_language"] = language
            data["db"] = db

            # Helper function for this request
            def t(key: str) -> str:
                """Shorthand for get_text"""
                return get_text(key, language, db)

            data["t"] = t

            # Call next handler
            return await handler(event, data)

        finally:
            db.close()
```

**Step 5: Run tests to verify middleware**

Run: `docker-compose exec bot pytest tests/unit/test_middleware.py -v`
Expected: PASS

**Step 6: Commit**

```bash
git add telegram_bot/src/bot/middleware/
git commit -m "$(cat <<'EOF'
feat: logging and language middleware

- LoggingMiddleware: audit trail for all updates
- LanguageMiddleware: sets user language from DB
- Localization helper t() injected into handlers
- Unit tests with mocked handlers

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
EOF
)"
```

---

## PHASE 4: Onboarding Flow

### Task 4.1: /start Command & Language Selection

**Files:**
- Create: `telegram_bot/src/bot/routers/onboarding.py`
- Create: `telegram_bot/src/bot/keyboards.py`
- Create: `telegram_bot/tests/integration/test_onboarding.py`

**Step 1: Write test for /start command**

Create: `telegram_bot/tests/integration/test_onboarding.py`

```python
"""Test onboarding flow"""
import pytest
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from unittest.mock import AsyncMock, MagicMock

from src.bot.routers.onboarding import cmd_start
from src.bot.states import OnboardingStates


@pytest.mark.asyncio
async def test_start_command_new_user():
    """Test /start command for new user shows language selection"""
    # Mock message
    message = MagicMock()
    message.from_user.id = 123456
    message.answer = AsyncMock()

    # Mock FSM context
    storage = MemoryStorage()
    state = FSMContext(storage, key="test")

    # Mock data
    data = {
        "state": state,
        "t": lambda key: f"[{key}]"  # Mock localization
    }

    # Call handler
    await cmd_start(message, **data)

    # Verify message was sent
    message.answer.assert_called_once()

    # Verify state was set
    current_state = await state.get_state()
    assert current_state == OnboardingStates.language_selection


@pytest.mark.asyncio
async def test_language_selection_callback():
    """Test language selection callback"""
    # TODO: Implement when callback handlers are ready
    pass
```

**Step 2: Run test to verify it fails**

Run: `docker-compose exec bot pytest tests/integration/test_onboarding.py::test_start_command_new_user -v`
Expected: FAIL - cmd_start not implemented

**Step 3: Implement keyboards helper**

Create: `telegram_bot/src/bot/keyboards.py`

```python
"""Keyboard builders for inline buttons"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from typing import List, Tuple


def language_keyboard() -> InlineKeyboardMarkup:
    """Language selection keyboard (EN/RU)"""
    buttons = [
        [InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en")],
        [InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def confirm_keyboard(t: callable) -> InlineKeyboardMarkup:
    """Confirmation keyboard (Yes/No)"""
    buttons = [
        [InlineKeyboardButton(text=t("btn_confirm"), callback_data="confirm:yes")],
        [InlineKeyboardButton(text=t("btn_cancel"), callback_data="confirm:no")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def main_menu_keyboard(t: callable) -> InlineKeyboardMarkup:
    """Main menu keyboard"""
    buttons = [
        [InlineKeyboardButton(text=t("my_visas"), callback_data="menu:visas")],
        [InlineKeyboardButton(text=t("settings"), callback_data="menu:settings")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def back_button(t: callable, callback_data: str = "back") -> InlineKeyboardMarkup:
    """Single back button"""
    buttons = [
        [InlineKeyboardButton(text=t("btn_back"), callback_data=callback_data)]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)
```

**Step 4: Implement /start command**

Create: `telegram_bot/src/bot/routers/onboarding.py`

```python
"""Onboarding flow handlers"""
import logging
from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from src.bot.states import OnboardingStates, MainMenuStates
from src.bot.keyboards import language_keyboard, main_menu_keyboard
from src.database import get_db_session
from src.models.user import User

router = Router(name="onboarding")
logger = logging.getLogger(__name__)


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext, t: callable, db):
    """
    Handle /start command.
    Check if user exists, if not - start onboarding.
    """
    user_id = message.from_user.id

    # Check if user exists
    user = db.query(User).filter_by(telegram_id=user_id).first()

    if user:
        # Existing user - show main menu
        await message.answer(
            t("welcome_message"),
            reply_markup=main_menu_keyboard(t)
        )
        await state.set_state(MainMenuStates.main)
    else:
        # New user - start onboarding
        await message.answer(
            t("welcome_message") + "\n\n" + t("choose_language"),
            reply_markup=language_keyboard()
        )
        await state.set_state(OnboardingStates.language_selection)


@router.callback_query(F.data.startswith("lang:"), StateFilter(OnboardingStates.language_selection))
async def process_language_selection(callback: CallbackQuery, state: FSMContext, db):
    """
    Process language selection callback.
    Create user and proceed to passport upload.
    """
    language = callback.data.split(":")[1]  # "lang:ru" -> "ru"

    # Create user
    user = User(
        telegram_id=callback.from_user.id,
        username=callback.from_user.username,
        first_name=callback.from_user.first_name,
        last_name=callback.from_user.last_name,
        language_code=language
    )
    db.add(user)
    db.commit()

    logger.info(f"Created user {user.telegram_id} with language {language}")

    # Update language in context for this request
    from src.models.localization import get_text
    def t(key: str) -> str:
        return get_text(key, language, db)

    # Proceed to passport upload
    await callback.message.edit_text(
        t("upload_passport")
    )
    await state.set_state(OnboardingStates.passport_upload)
    await callback.answer()
```

**Step 5: Run tests to verify /start command**

Run: `docker-compose exec bot pytest tests/integration/test_onboarding.py::test_start_command_new_user -v`
Expected: PASS

**Step 6: Commit**

```bash
git add telegram_bot/src/bot/routers/onboarding.py telegram_bot/src/bot/keyboards.py
git commit -m "$(cat <<'EOF'
feat: /start command with language selection

- cmd_start: detect new vs existing users
- Language selection: EN/RU inline keyboard
- Create User on language selection
- Proceed to passport upload
- Integration tests with mocked messages

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
EOF
)"
```

---

### Task 4.2: Passport Upload & OCR Integration

**Files:**
- Modify: `telegram_bot/src/bot/routers/onboarding.py`
- Create: `telegram_bot/tests/integration/test_onboarding_ocr.py`

**Step 1: Write test for passport upload**

Create: `telegram_bot/tests/integration/test_onboarding_ocr.py`

```python
"""Test passport upload and OCR integration"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage

from src.bot.routers.onboarding import process_passport_upload
from src.bot.states import OnboardingStates


@pytest.mark.asyncio
async def test_passport_upload_success():
    """Test successful passport upload and OCR"""
    # Mock message with photo
    message = MagicMock()
    message.photo = [MagicMock()]  # Photo array
    message.photo[-1].file_id = "test_file_id"
    message.answer = AsyncMock()
    message.bot.download = AsyncMock()

    # Mock FSM
    storage = MemoryStorage()
    state = FSMContext(storage, key="test")
    await state.set_state(OnboardingStates.passport_upload)

    # Mock OCR response
    with patch('src.bot.routers.onboarding.call_ocr_api') as mock_ocr:
        mock_ocr.return_value = {
            "first_name": "JOHN",
            "last_name": "DOE",
            "passport_number": "AB1234567",
            "confidence": 0.92
        }

        # Mock data
        data = {
            "state": state,
            "t": lambda key: f"[{key}]",
            "db": MagicMock()
        }

        # Call handler
        await process_passport_upload(message, **data)

        # Verify OCR was called
        mock_ocr.assert_called_once()

        # Verify confirmation message sent
        assert message.answer.call_count >= 2  # "Reading..." + "Confirm data"

        # Verify state updated
        current_state = await state.get_state()
        assert current_state == OnboardingStates.passport_confirmation
```

**Step 2: Run test to verify it fails**

Run: `docker-compose exec bot pytest tests/integration/test_onboarding_ocr.py -v`
Expected: FAIL - process_passport_upload not implemented

**Step 3: Implement passport upload handler**

Add to `telegram_bot/src/bot/routers/onboarding.py`:

```python
import tempfile
import os
import httpx
from pathlib import Path


async def call_ocr_api(file_path: str) -> dict:
    """Call OCR API endpoint"""
    async with httpx.AsyncClient(timeout=90.0) as client:
        with open(file_path, 'rb') as f:
            files = {"file": (Path(file_path).name, f, "image/jpeg")}
            response = await client.post(
                "http://localhost:8000/api/v1/ocr/passport",
                files=files
            )
            response.raise_for_status()
            return response.json()


@router.message(F.photo, StateFilter(OnboardingStates.passport_upload))
async def process_passport_upload(message: Message, state: FSMContext, t: callable, db):
    """
    Process uploaded passport photo.
    Download, send to OCR API, display results for confirmation.
    """
    # Show processing message
    processing_msg = await message.answer(t("reading_passport"))

    try:
        # Download photo
        photo = message.photo[-1]  # Largest size
        file = await message.bot.get_file(photo.file_id)

        # Save to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
            await message.bot.download_file(file.file_path, tmp.name)
            tmp_path = tmp.name

        # Call OCR API
        ocr_result = await call_ocr_api(tmp_path)

        # Delete temp file
        os.unlink(tmp_path)

        # Check confidence
        if ocr_result["confidence"] < 0.6:
            await message.answer(
                "⚠️ Low confidence in OCR results. Please upload a clearer photo."
            )
            return

        # Save to state
        await state.update_data(
            passport_data=ocr_result,
            passport_photo_file_id=photo.file_id
        )

        # Show confirmation
        confirmation_text = f"{t('ocr_success')}\n\n"
        confirmation_text += f"Name: {ocr_result.get('first_name')} {ocr_result.get('last_name')}\n"
        confirmation_text += f"Passport: {ocr_result.get('passport_number')}\n"
        confirmation_text += f"DOB: {ocr_result.get('date_of_birth')}\n"
        confirmation_text += f"Gender: {ocr_result.get('gender')}\n"
        confirmation_text += f"Nationality: {ocr_result.get('nationality')}\n"
        confirmation_text += f"\nConfidence: {ocr_result['confidence']:.0%}"

        from src.bot.keyboards import confirm_keyboard

        await processing_msg.delete()
        await message.answer(
            confirmation_text,
            reply_markup=confirm_keyboard(t)
        )
        await state.set_state(OnboardingStates.passport_confirmation)

    except Exception as e:
        logger.error(f"OCR error: {e}")
        await message.answer(
            "❌ Error processing passport. Please try again."
        )
```

**Step 4: Implement passport confirmation handler**

Add to `onboarding.py`:

```python
from src.models.participant import Participant
from datetime import datetime


@router.callback_query(F.data == "confirm:yes", StateFilter(OnboardingStates.passport_confirmation))
async def confirm_passport_data(callback: CallbackQuery, state: FSMContext, t: callable, db):
    """
    Confirm passport data and create Participant.
    Proceed to e-Visa credentials.
    """
    # Get data from state
    data = await state.get_data()
    passport_data = data.get("passport_data")

    # Get user
    user = db.query(User).filter_by(telegram_id=callback.from_user.id).first()

    # Create Participant
    participant = Participant(
        user_id=user.id,
        first_name=passport_data.get("first_name", ""),
        last_name=passport_data.get("last_name", ""),
        passport_number=passport_data.get("passport_number", ""),
        nationality=passport_data.get("nationality", ""),
        gender=passport_data.get("gender", ""),
        date_of_birth=_parse_date(passport_data.get("date_of_birth")),
        passport_photo_url=data.get("passport_photo_file_id")  # Store Telegram file_id
    )
    db.add(participant)
    db.commit()

    logger.info(f"Created participant {participant.id} for user {user.id}")

    # Save participant_id to state
    await state.update_data(participant_id=participant.id)

    # Proceed to e-Visa credentials
    await callback.message.edit_text(
        t("evisa_credentials")
    )
    # TODO: Add keyboard for credential options
    await state.set_state(OnboardingStates.evisa_credentials)
    await callback.answer()


def _parse_date(date_str: str) -> datetime.date:
    """Parse date from OCR string (DD.MM.YYYY or DD/MM/YYYY)"""
    if not date_str:
        return None

    for fmt in ["%d.%m.%Y", "%d/%m/%Y", "%d-%m-%Y"]:
        try:
            return datetime.strptime(date_str, fmt).date()
        except:
            continue

    return None
```

**Step 5: Run tests to verify passport upload**

Run: `docker-compose exec bot pytest tests/integration/test_onboarding_ocr.py -v`
Expected: PASS

**Step 6: Commit**

```bash
git add telegram_bot/src/bot/routers/onboarding.py
git commit -m "$(cat <<'EOF'
feat: passport upload with OCR integration

- Download passport photo from Telegram
- Call OCR API (3-engine ensemble)
- Display extracted data for confirmation
- Create Participant on confirmation
- Handle low confidence (< 60%) rejection
- 90-second timeout for OCR

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
EOF
)"
```

---

## PHASE 5: Visa Management Module

### Task 5.1: Main Menu & Visa List

**Files:**
- Create: `telegram_bot/src/bot/routers/visas.py`
- Create: `telegram_bot/tests/integration/test_visas.py`

**Step 1: Write test for visa list**

Create: `telegram_bot/tests/integration/test_visas.py`

```python
"""Test visa management module"""
import pytest
from datetime import datetime, timedelta
from unittest.mock import MagicMock, AsyncMock

from src.bot.routers.visas import show_visa_list
from src.models.visa import Visa


@pytest.mark.asyncio
async def test_visa_list_empty():
    """Test visa list with no visas"""
    # Mock callback
    callback = MagicMock()
    callback.message.edit_text = AsyncMock()
    callback.answer = AsyncMock()
    callback.from_user.id = 123456

    # Mock DB with no visas
    db = MagicMock()
    db.query().filter().order_by().all.return_value = []

    # Mock data
    data = {
        "db": db,
        "t": lambda key: f"[{key}]"
    }

    # Call handler
    await show_visa_list(callback, **data)

    # Verify message
    callback.message.edit_text.assert_called_once()
    assert "no visas" in callback.message.edit_text.call_args[0][0].lower()


@pytest.mark.asyncio
async def test_visa_list_with_visas():
    """Test visa list displays visas sorted by expiry"""
    # Mock visas
    visa1 = Visa(
        id=1,
        visa_type="B211A",
        expired_date=(datetime.now() + timedelta(days=10)).date(),
        status="TERBIT"
    )
    visa2 = Visa(
        id=2,
        visa_type="B211A",
        expired_date=(datetime.now() + timedelta(days=40)).date(),
        status="TERBIT"
    )

    # Mock callback
    callback = MagicMock()
    callback.message.edit_text = AsyncMock()
    callback.answer = AsyncMock()

    # Mock DB
    db = MagicMock()
    db.query().filter().order_by().all.return_value = [visa1, visa2]

    # Mock data
    data = {
        "db": db,
        "t": lambda key: f"[{key}]"
    }

    # Call handler
    await show_visa_list(callback, **data)

    # Verify sorted order (urgent first)
    callback.message.edit_text.assert_called_once()
```

**Step 2: Run test to verify it fails**

Run: `docker-compose exec bot pytest tests/integration/test_visas.py -v`
Expected: FAIL - show_visa_list not implemented

**Step 3: Implement visa list handler**

Create: `telegram_bot/src/bot/routers/visas.py`

```python
"""Visa management handlers"""
import logging
from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from src.bot.states import MainMenuStates
from src.models.user import User
from src.models.participant import Participant
from src.models.visa import Visa

router = Router(name="visas")
logger = logging.getLogger(__name__)


@router.callback_query(F.data == "menu:visas")
async def show_visa_list(callback: CallbackQuery, state: FSMContext, t: callable, db):
    """
    Show list of all visas (active + archived).
    Sorted by expiration date (urgent first).
    """
    # Get user
    user = db.query(User).filter_by(telegram_id=callback.from_user.id).first()

    # Get all participants for this user
    participants = db.query(Participant).filter_by(user_id=user.id).all()
    participant_ids = [p.id for p in participants]

    # Get all visas
    visas = db.query(Visa).filter(
        Visa.participant_id.in_(participant_ids)
    ).order_by(
        Visa.expired_date.asc()  # Urgent first
    ).all()

    if not visas:
        await callback.message.edit_text(
            "📄 You have no visas yet.\n\nComplete onboarding to add your first visa.",
            reply_markup=_back_to_menu_keyboard(t)
        )
        await callback.answer()
        return

    # Separate active and archived
    active_visas = [v for v in visas if not v.is_archived]
    archived_visas = [v for v in visas if v.is_archived]

    # Build message
    text = "📄 **MY VISAS**\n\n"

    # Active visas
    if active_visas:
        text += "**✅ Active Visas**\n\n"
        for visa in active_visas:
            days = visa.days_until_expiry

            # Status indicator
            if days < 15:
                indicator = "🚨"
            elif days < 30:
                indicator = "⚠️"
            else:
                indicator = "✅"

            participant = next(p for p in participants if p.id == visa.participant_id)

            text += f"{indicator} **{participant.first_name} {participant.last_name}**\n"
            text += f"   Type: {visa.visa_type}\n"
            text += f"   Expires: {visa.expired_date} ({days} days)\n"
            text += f"   Status: {visa.status}\n\n"

    # Archived visas (collapsed)
    if archived_visas:
        text += f"\n📦 **Archive** ({len(archived_visas)} visas)\n"
        text += "_Click to expand_\n"

    # Keyboard with visa actions
    keyboard = _visa_list_keyboard(active_visas, archived_visas, t)

    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="Markdown"
    )
    await state.set_state(MainMenuStates.visas_list)
    await callback.answer()


def _visa_list_keyboard(active_visas, archived_visas, t) -> InlineKeyboardMarkup:
    """Build keyboard for visa list"""
    buttons = []

    # Buttons for each active visa
    for visa in active_visas:
        buttons.append([
            InlineKeyboardButton(
                text=f"📋 Visa #{visa.id}",
                callback_data=f"visa:detail:{visa.id}"
            )
        ])

    # Archive expand button
    if archived_visas:
        buttons.append([
            InlineKeyboardButton(
                text=f"📦 Archive ({len(archived_visas)})",
                callback_data="visa:archive:expand"
            )
        ])

    # Back button
    buttons.append([
        InlineKeyboardButton(
            text=t("btn_back"),
            callback_data="menu:main"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def _back_to_menu_keyboard(t) -> InlineKeyboardMarkup:
    """Simple back to menu keyboard"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("btn_back"), callback_data="menu:main")]
    ])


@router.callback_query(F.data == "menu:main")
async def show_main_menu(callback: CallbackQuery, state: FSMContext, t: callable, db):
    """Show main menu"""
    from src.bot.keyboards import main_menu_keyboard

    # Get user
    user = db.query(User).filter_by(telegram_id=callback.from_user.id).first()

    # Check if user has visas
    participants = db.query(Participant).filter_by(user_id=user.id).all()
    participant_ids = [p.id for p in participants]

    visas = db.query(Visa).filter(
        Visa.participant_id.in_(participant_ids),
        Visa.is_archived == False
    ).all()

    # Build main menu text
    text = f"🏠 **{t('main_menu')}**\n\n"

    if visas:
        # Show most urgent visa
        urgent_visa = min(visas, key=lambda v: v.days_until_expiry)
        days = urgent_visa.days_until_expiry

        if days < 15:
            text += f"🚨 **Urgent:** Visa expires in {days} days\n\n"
        elif days < 30:
            text += f"⚠️ Visa expires in {days} days\n\n"
        else:
            text += f"✅ All visas valid ({len(visas)} active)\n\n"
    else:
        text += "No active visas.\n\n"

    await callback.message.edit_text(
        text,
        reply_markup=main_menu_keyboard(t),
        parse_mode="Markdown"
    )
    await state.set_state(MainMenuStates.main)
    await callback.answer()
```

**Step 4: Run tests to verify visa list**

Run: `docker-compose exec bot pytest tests/integration/test_visas.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add telegram_bot/src/bot/routers/visas.py
git commit -m "$(cat <<'EOF'
feat: visa list with active/archived sections

- Show all visas sorted by expiration (urgent first)
- Status indicators: 🚨 (<15d), ⚠️ (15-30d), ✅ (>30d)
- Separate active and archived sections
- Main menu with most urgent visa highlight

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
EOF
)"
```

---

## Summary

Plan complete and saved to `docs/plans/2026-02-03-telegram-bot-mvp.md`.

This comprehensive implementation plan covers:

**Phase 1: Infrastructure** (6 tasks)
- Docker environment with hot reload
- Database models (User, Participant, Visa) with TDD
- Alembic migrations
- Connection pooling (PostgreSQL + Redis)
- Localization seed data (50+ phrases RU/EN)

**Phase 2: OCR Pipeline** (3 tasks)
- Tesseract OCR engine with passport parsing
- 3-engine ensemble (Tesseract + EasyOCR + PaddleOCR)
- FastAPI backend with `/api/v1/ocr/passport` endpoint

**Phase 3: Bot Core** (2 tasks)
- aiogram initialization with FSM states
- Middleware: Logging + Language

**Phase 4: Onboarding** (2 tasks)
- /start command with language selection
- Passport upload with OCR integration

**Phase 5: Visa Management** (1 task)
- Main menu + visa list (active/archived)

**Each task follows TDD:**
1. Write failing test
2. Run test (verify failure)
3. Write minimal implementation
4. Run test (verify pass)
5. Commit

**Two execution options:**

**1. Subagent-Driven (this session)** - I dispatch fresh subagent per task, review between tasks, fast iteration

**2. Parallel Session (separate)** - Open new session with executing-plans, batch execution with checkpoints

**Which approach?**
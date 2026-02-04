# Database, Docker & Infrastructure Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Set up complete development infrastructure with Docker, PostgreSQL 14+, Redis 7, SQLAlchemy models with Alembic migrations, and comprehensive TDD tests for the Bali Visa Telegram Bot.

**Architecture:**
- Docker Compose for local development (PostgreSQL + Redis + application containers)
- SQLAlchemy ORM with async support for database operations
- Alembic for database migrations with version control
- Connection pooling for efficient database access
- Comprehensive TDD test suite using pytest with fixtures
- Database schema based on TELEGRAM_BOT_REQUIREMENTS.md and TELEGRAM_BOT_DESIGN.md

**Tech Stack:**
- Python 3.11+
- PostgreSQL 14+ (database)
- Redis 7 (caching + session storage)
- SQLAlchemy 2.0+ (async ORM)
- Alembic (migrations)
- pytest + pytest-asyncio (testing)
- docker-compose (orchestration)
- asyncio (async/await)

---

## Prerequisites

**Files to review before starting:**
- `docs/TELEGRAM_BOT_REQUIREMENTS.md` - Database schema requirements (lines 1447-1514)
- `docs/TELEGRAM_BOT_DESIGN.md` - System architecture and API contracts
- Current `requirements.txt` - Existing dependencies

**Database schema requirements (from TELEGRAM_BOT_REQUIREMENTS.md):**
```sql
users (
  id,
  telegram_id UNIQUE,
  language VARCHAR(2) DEFAULT 'en',
  created_at,
  last_active
)

participants (
  id,
  user_id FK,
  name,
  surname,
  dob DATE,
  nationality,
  passport_number,
  passport_photo_url,
  evisa_email,
  evisa_password_encrypted,
  created_at
)

visas (
  id,
  participant_id FK,
  visa_type VARCHAR(20),
  visa_id VARCHAR(50),
  application_id VARCHAR(50),
  arrival_date DATE,
  expiration_date DATE,
  status VARCHAR(20),
  is_archived BOOLEAN DEFAULT FALSE,
  last_checked TIMESTAMP,
  created_at
)

documents (
  id,
  participant_id FK,
  document_type VARCHAR(50),
  file_url,
  file_size_bytes,
  uploaded_at
)

events (
  id,
  user_id FK,
  participant_id FK NULL,
  event_type VARCHAR(50),
  event_data JSONB,
  created_at
)

localization (
  key VARCHAR(100),
  lang VARCHAR(2),
  text TEXT,
  PRIMARY KEY (key, lang)
)
```

---

## Task 1: Update requirements.txt with Dependencies

**Files:**
- Modify: `requirements.txt`

**Step 1: Add required dependencies**

Add these lines to `requirements.txt`:
```
sqlalchemy[asyncio]==2.0.25
asyncpg==0.29.0
alembic==1.13.1
redis==5.0.1
pytest==7.4.4
pytest-asyncio==0.23.3
pytest-mock==3.12.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
```

**Step 2: Verify file content**

Run: `cat requirements.txt`

Expected output should include:
- Existing: playwright, python-dotenv, pyyaml, apscheduler
- New: sqlalchemy, asyncpg, alembic, redis, pytest, etc.

**Step 3: Commit**

```bash
git add requirements.txt
git commit -m "chore: add database and testing dependencies - Bali_visa-m61"
```

---

## Task 2: Create Docker Configuration

**Files:**
- Create: `Dockerfile`
- Create: `docker-compose.yml`
- Create: `.dockerignore`

**Step 1: Write Dockerfile**

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Default command
CMD ["python", "-m", "src.main"]
```

**Step 2: Write docker-compose.yml**

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:14-alpine
    container_name: bali_visa_db
    environment:
      POSTGRES_USER: bali_visa
      POSTGRES_PASSWORD: bali_visa_dev
      POSTGRES_DB: bali_visa_dev
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U bali_visa"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    container_name: bali_visa_redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  app:
    build: .
    container_name: bali_visa_app
    environment:
      DATABASE_URL: postgresql+asyncpg://bali_visa:bali_visa_dev@postgres:5432/bali_visa_dev
      REDIS_URL: redis://redis:6379/0
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    volumes:
      - .:/app
    ports:
      - "8000:8000"

volumes:
  postgres_data:
  redis_data:
```

**Step 3: Write .dockerignore**

Create `.dockerignore`:
```
.git
.gitignore
.beads/
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
*.so
*.egg
*.egg-info/
dist/
build/
.pytest_cache/
.coverage
htmlcov/
.env
.venv
venv/
ENV/
archive/
afk-*.sh
afk-*.bat
*.md
```

**Step 4: Verify Docker configuration**

Run: `docker-compose config`

Expected: No syntax errors, valid YAML output

**Step 5: Commit**

```bash
git add Dockerfile docker-compose.yml .dockerignore
git commit -m "infra: add Docker configuration for local development - Bali_visa-m61"
```

---

## Task 3: Create Database Configuration Module

**Files:**
- Create: `src/database/__init__.py`
- Create: `src/database/config.py`
- Create: `src/database/connection.py`

**Step 1: Write the failing test**

Create `tests/database/test_connection.py`:

```python
import pytest
from src.database.connection import get_engine, get_session
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession


@pytest.mark.asyncio
async def test_get_engine_returns_async_engine():
    """Test that get_engine returns an AsyncEngine instance"""
    engine = get_engine("postgresql+asyncpg://test:test@localhost/test")
    assert isinstance(engine, AsyncEngine)
    await engine.dispose()


@pytest.mark.asyncio
async def test_get_session_returns_async_session():
    """Test that get_session returns an AsyncSession instance"""
    engine = get_engine("postgresql+asyncpg://test:test@localhost/test")

    async with get_session(engine) as session:
        assert isinstance(session, AsyncSession)

    await engine.dispose()


@pytest.mark.asyncio
async def test_database_url_from_env():
    """Test that database URL is loaded from environment"""
    import os
    os.environ["DATABASE_URL"] = "postgresql+asyncpg://user:pass@host/db"

    from src.database.config import get_database_url
    url = get_database_url()

    assert url == "postgresql+asyncpg://user:pass@host/db"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/database/test_connection.py -v`

Expected: `ImportError: No module named 'src.database'`

**Step 3: Create minimal implementation**

Create `src/database/__init__.py`:
```python
"""Database package for SQLAlchemy async operations."""
```

Create `src/database/config.py`:

```python
import os
from typing import Optional


def get_database_url() -> str:
    """Get database URL from environment variable.

    Returns:
        Database URL for SQLAlchemy async connection.

    Raises:
        ValueError: If DATABASE_URL is not set.
    """
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL environment variable is not set")

    return database_url


def get_redis_url() -> str:
    """Get Redis URL from environment variable.

    Returns:
        Redis URL for connection.

    Raises:
        ValueError: If REDIS_URL is not set.
    """
    redis_url = os.getenv("REDIS_URL")

    if not redis_url:
        raise ValueError("REDIS_URL environment variable is not set")

    return redis_url
```

Create `src/database/connection.py`:

```python
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine


def get_engine(database_url: str) -> AsyncEngine:
    """Create async SQLAlchemy engine.

    Args:
        database_url: Database connection URL with asyncpg driver.

    Returns:
        Configured AsyncEngine instance.
    """
    engine = create_async_engine(
        database_url,
        echo=False,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20,
    )
    return engine


def get_session(engine: AsyncEngine) -> AsyncSession:
    """Get async database session.

    Args:
        engine: SQLAlchemy async engine.

    Returns:
        AsyncSession instance for database operations.
    """
    async_session = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    return async_session()
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/database/test_connection.py -v`

Expected: All tests pass (3 passed)

**Step 5: Commit**

```bash
git add src/database/ tests/database/
git commit -m "feat: add database configuration and connection handling - Bali_visa-m61"
```

---

## Task 4: Create SQLAlchemy Base Models

**Files:**
- Create: `src/models/base.py`
- Create: `src/models/__init__.py`

**Step 1: Write the failing test**

Create `tests/models/test_base.py`:

```python
import pytest
from datetime import datetime
from src.models.base import BaseModel
from sqlalchemy import inspect


def test_base_model_has_timestamps():
    """Test that BaseModel has created_at and updated_at columns"""
    mapper = inspect(BaseModel)

    # Check columns exist
    columns = [c.key for c in mapper.columns]
    assert "created_at" in columns
    assert "updated_at" in columns


def test_base_model_columns_are_datetime():
    """Test that timestamp columns are DateTime type"""
    mapper = inspect(BaseModel)

    created_at_col = mapper.columns["created_at"]
    updated_at_col = mapper.columns["updated_at"]

    # Check types (should have DateTime type info)
    assert hasattr(created_at_col.type, "python_type")
    assert hasattr(updated_at_col.type, "python_type")
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/models/test_base.py -v`

Expected: `ImportError: No module named 'src.models'`

**Step 3: Create minimal implementation**

Create `src/models/__init__.py`:
```python
"""SQLAlchemy models package."""
```

Create `src/models/base.py`:

```python
from datetime import datetime
from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
    pass


class BaseModel(Base):
    """Base model with common timestamp columns.

    All models should inherit from this to get automatic timestamp tracking.
    """

    __abstract__ = True

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/models/test_base.py -v`

Expected: All tests pass (2 passed)

**Step 5: Commit**

```bash
git add src/models/ tests/models/
git commit -m "feat: add base model with timestamp tracking - Bali_visa-m61"
```

---

## Task 5: Create User Model

**Files:**
- Create: `src/models/user.py`
- Modify: `src/models/__init__.py`

**Step 1: Write the failing test**

Create `tests/models/test_user.py`:

```python
import pytest
from datetime import datetime
from sqlalchemy import select
from src.models.user import User
from src.models.base import Base


@pytest.mark.asyncio
async def test_user_model_has_all_columns():
    """Test that User model has all required columns"""
    from sqlalchemy import inspect

    mapper = inspect(User)
    columns = [c.key for c in mapper.columns]

    required_columns = [
        "id",
        "telegram_id",
        "language",
        "created_at",
        "last_active",
    ]

    for col in required_columns:
        assert col in columns, f"Missing column: {col}"


@pytest.mark.asyncio
async def test_user_telegram_id_is_unique():
    """Test that telegram_id column has unique constraint"""
    from sqlalchemy import inspect

    mapper = inspect(User)
    telegram_id_col = mapper.columns["telegram_id"]

    # Check for unique constraint
    assert telegram_id_col.unique, "telegram_id should be unique"


@pytest.mark.asyncio
async def test_user_default_language():
    """Test that language defaults to 'en'"""
    user = User(telegram_id=12345)

    assert user.language == "en", "Default language should be 'en'"


@pytest.mark.asyncio
async def test_user_repr():
    """Test User string representation"""
    user = User(id=1, telegram_id=12345, language="en")

    repr_str = repr(user)

    assert "User" in repr_str
    assert "12345" in repr_str
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/models/test_user.py -v`

Expected: `ImportError: cannot import name 'User'`

**Step 3: Create minimal implementation**

Create `src/models/user.py`:

```python
from typing import Optional
from datetime import datetime
from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from src.models.base import BaseModel


class User(BaseModel):
    """User model representing Telegram bot users.

    Attributes:
        id: Primary key.
        telegram_id: Unique Telegram user ID.
        language: User's preferred language code (default: 'en').
        created_at: Account creation timestamp.
        last_active: Last activity timestamp.
    """

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    telegram_id: Mapped[int] = mapped_column(unique=True, index=True, nullable=False)
    language: Mapped[str] = mapped_column(String(2), default="en", nullable=False)
    last_active: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    def __repr__(self) -> str:
        return f"<User(id={self.id}, telegram_id={self.telegram_id}, language='{self.language}')>"
```

Modify `src/models/__init__.py`:
```python
"""SQLAlchemy models package."""

from src.models.base import Base, BaseModel
from src.models.user import User

__all__ = ["Base", "BaseModel", "User"]
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/models/test_user.py -v`

Expected: All tests pass (4 passed)

**Step 5: Commit**

```bash
git add src/models/user.py src/models/__init__.py tests/models/test_user.py
git commit -m "feat: add User model with telegram_id uniqueness - Bali_visa-m61"
```

---

## Task 6: Create Participant Model

**Files:**
- Create: `src/models/participant.py`
- Modify: `src/models/__init__.py`

**Step 1: Write the failing test**

Create `tests/models/test_participant.py`:

```python
import pytest
from datetime import datetime, date
from src.models.participant import Participant


@pytest.mark.asyncio
async def test_participant_model_has_all_columns():
    """Test that Participant model has all required columns"""
    from sqlalchemy import inspect

    mapper = inspect(Participant)
    columns = [c.key for c in mapper.columns]

    required_columns = [
        "id",
        "user_id",
        "name",
        "surname",
        "dob",
        "nationality",
        "passport_number",
        "passport_photo_url",
        "evisa_email",
        "evisa_password_encrypted",
        "created_at",
    ]

    for col in required_columns:
        assert col in columns, f"Missing column: {col}"


@pytest.mark.asyncio
async def test_participant_user_id_foreign_key():
    """Test that user_id is a foreign key to users table"""
    from sqlalchemy import inspect

    mapper = inspect(Participant)
    user_id_col = mapper.columns["user_id"]

    # Check for foreign key constraint
    assert len(user_id_col.foreign_keys) > 0, "user_id should have foreign key"

    # Check it references users.id
    fk = list(user_id_col.foreign_keys)[0]
    assert fk.column.table.name == "users"
    assert fk.column.name == "id"


@pytest.mark.asyncio
async def test_participant_optional_fields():
    """Test that certain fields can be None"""
    participant = Participant(
        user_id=1,
        name="John",
        surname="Doe",
    )

    # These should be None by default
    assert participant.dob is None
    assert participant.evisa_email is None


@pytest.mark.asyncio
async def test_participant_repr():
    """Test Participant string representation"""
    participant = Participant(
        id=1,
        user_id=1,
        name="John",
        surname="Doe",
    )

    repr_str = repr(participant)

    assert "Participant" in repr_str
    assert "John" in repr_str
    assert "Doe" in repr_str
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/models/test_participant.py -v`

Expected: `ImportError: cannot import name 'Participant'`

**Step 3: Create minimal implementation**

Create `src/models/participant.py`:

```python
from typing import Optional
from datetime import date
from sqlalchemy import String, Date, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column
from src.models.base import BaseModel


class Participant(BaseModel):
    """Participant model (group members sharing visa tracking).

    A user can have multiple participants (family, friends, colleagues).
    Maximum 6 participants per user.

    Attributes:
        id: Primary key.
        user_id: Foreign key to users table.
        name: Participant's first name.
        surname: Participant's last name.
        dob: Date of birth.
        nationality: Nationality code (e.g., 'US', 'RU').
        passport_number: Passport number.
        passport_photo_url: URL to stored passport photo.
        evisa_email: Email for e-Visa portal account.
        evisa_password_encrypted: Encrypted password for e-Visa portal.
        created_at: Record creation timestamp.
    """

    __tablename__ = "participants"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    surname: Mapped[str] = mapped_column(String(100), nullable=False)
    dob: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    nationality: Mapped[Optional[str]] = mapped_column(String(3), nullable=True)
    passport_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    passport_photo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    evisa_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    evisa_password_encrypted: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    def __repr__(self) -> str:
        return f"<Participant(id={self.id}, name='{self.name}', surname='{self.surname}')>"
```

Modify `src/models/__init__.py`:
```python
"""SQLAlchemy models package."""

from src.models.base import Base, BaseModel
from src.models.user import User
from src.models.participant import Participant

__all__ = ["Base", "BaseModel", "User", "Participant"]
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/models/test_participant.py -v`

Expected: All tests pass (4 passed)

**Step 5: Commit**

```bash
git add src/models/participant.py src/models/__init__.py tests/models/test_participant.py
git commit -m "feat: add Participant model with user foreign key - Bali_visa-m61"
```

---

## Task 7: Create Visa Model

**Files:**
- Create: `src/models/visa.py`
- Modify: `src/models/__init__.py`

**Step 1: Write the failing test**

Create `tests/models/test_visa.py`:

```python
import pytest
from datetime import datetime, date
from src.models.visa import Visa


@pytest.mark.asyncio
async def test_visa_model_has_all_columns():
    """Test that Visa model has all required columns"""
    from sqlalchemy import inspect

    mapper = inspect(Visa)
    columns = [c.key for c in mapper.columns]

    required_columns = [
        "id",
        "participant_id",
        "visa_type",
        "visa_id",
        "application_id",
        "arrival_date",
        "expiration_date",
        "status",
        "is_archived",
        "last_checked",
        "created_at",
    ]

    for col in required_columns:
        assert col in columns, f"Missing column: {col}"


@pytest.mark.asyncio
async def test_visa_participant_foreign_key():
    """Test that participant_id is a foreign key to participants table"""
    from sqlalchemy import inspect

    mapper = inspect(Visa)
    participant_id_col = mapper.columns["participant_id"]

    # Check for foreign key constraint
    assert len(participant_id_col.foreign_keys) > 0

    # Check it references participants.id
    fk = list(participant_id_col.foreign_keys)[0]
    assert fk.column.table.name == "participants"
    assert fk.column.name == "id"


@pytest.mark.asyncio
async def test_visa_default_is_archived():
    """Test that is_archived defaults to False"""
    visa = Visa(
        participant_id=1,
        visa_type="B211A",
        visa_id="V123456789",
    )

    assert visa.is_archived is False, "is_archived should default to False"


@pytest.mark.asyncio
async def test_visa_repr():
    """Test Visa string representation"""
    visa = Visa(
        id=1,
        participant_id=1,
        visa_type="B211A",
        visa_id="V123456789",
    )

    repr_str = repr(visa)

    assert "Visa" in repr_str
    assert "B211A" in repr_str
    assert "V123456789" in repr_str
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/models/test_visa.py -v`

Expected: `ImportError: cannot import name 'Visa'`

**Step 3: Create minimal implementation**

Create `src/models/visa.py`:

```python
from typing import Optional
from datetime import datetime, date
from sqlalchemy import String, Date, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from src.models.base import BaseModel


class Visa(BaseModel):
    """Visa model for tracking Indonesian e-Visas.

    Each participant can have multiple visas (active and archived).

    Attributes:
        id: Primary key.
        participant_id: Foreign key to participants table.
        visa_type: Type of visa (e.g., 'B211A', 'C321').
        visa_id: Visa ID from e-Visa portal.
        application_id: Application ID from e-Visa portal.
        arrival_date: Date of arrival to Indonesia.
        expiration_date: Visa expiration date.
        status: Visa status (e.g., 'TERBIT', 'DIPROSES').
        is_archived: Whether visa is archived (not tracked).
        last_checked: Timestamp of last status check.
        created_at: Record creation timestamp.
    """

    __tablename__ = "visas"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    participant_id: Mapped[int] = mapped_column(ForeignKey("participants.id"), nullable=False, index=True)
    visa_type: Mapped[str] = mapped_column(String(20), nullable=False)
    visa_id: Mapped[str] = mapped_column(String(50), nullable=False)
    application_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    arrival_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    expiration_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    status: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    last_checked: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    def __repr__(self) -> str:
        return f"<Visa(id={self.id}, type='{self.visa_type}', visa_id='{self.visa_id}')>"
```

Modify `src/models/__init__.py`:
```python
"""SQLAlchemy models package."""

from src.models.base import Base, BaseModel
from src.models.user import User
from src.models.participant import Participant
from src.models.visa import Visa

__all__ = ["Base", "BaseModel", "User", "Participant", "Visa"]
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/models/test_visa.py -v`

Expected: All tests pass (4 passed)

**Step 5: Commit**

```bash
git add src/models/visa.py src/models/__init__.py tests/models/test_visa.py
git commit -m "feat: add Visa model with archive support - Bali_visa-m61"
```

---

## Task 8: Create Document Model

**Files:**
- Create: `src/models/document.py`
- Modify: `src/models/__init__.py`

**Step 1: Write the failing test**

Create `tests/models/test_document.py`:

```python
import pytest
from src.models.document import Document


@pytest.mark.asyncio
async def test_document_model_has_all_columns():
    """Test that Document model has all required columns"""
    from sqlalchemy import inspect

    mapper = inspect(Document)
    columns = [c.key for c in mapper.columns]

    required_columns = [
        "id",
        "participant_id",
        "document_type",
        "file_url",
        "file_size_bytes",
        "uploaded_at",
        "created_at",
    ]

    for col in required_columns:
        assert col in columns, f"Missing column: {col}"


@pytest.mark.asyncio
async def test_document_participant_foreign_key():
    """Test that participant_id is a foreign key to participants table"""
    from sqlalchemy import inspect

    mapper = inspect(Document)
    participant_id_col = mapper.columns["participant_id"]

    # Check for foreign key constraint
    assert len(participant_id_col.foreign_keys) > 0

    # Check it references participants.id
    fk = list(participant_id_col.foreign_keys)[0]
    assert fk.column.table.name == "participants"
    assert fk.column.name == "id"


@pytest.mark.asyncio
async def test_document_repr():
    """Test Document string representation"""
    doc = Document(
        id=1,
        participant_id=1,
        document_type="passport",
        file_url="https://example.com/file.pdf",
    )

    repr_str = repr(doc)

    assert "Document" in repr_str
    assert "passport" in repr_str
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/models/test_document.py -v`

Expected: `ImportError: cannot import name 'Document'`

**Step 3: Create minimal implementation**

Create `src/models/document.py`:

```python
from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from src.models.base import BaseModel


class Document(BaseModel):
    """Document model for storing participant documents.

    Documents include passport photos, 3x4 photos, proof of accommodation, etc.

    Attributes:
        id: Primary key.
        participant_id: Foreign key to participants table.
        document_type: Type of document (e.g., 'passport', 'photo_3x4', 'accommodation').
        file_url: URL to stored file.
        file_size_bytes: File size in bytes.
        uploaded_at: Timestamp of file upload.
        created_at: Record creation timestamp.
    """

    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    participant_id: Mapped[int] = mapped_column(ForeignKey("participants.id"), nullable=False, index=True)
    document_type: Mapped[str] = mapped_column(String(50), nullable=False)
    file_url: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default="now()", nullable=False)

    def __repr__(self) -> str:
        return f"<Document(id={self.id}, type='{self.document_type}')>"
```

Modify `src/models/__init__.py`:
```python
"""SQLAlchemy models package."""

from src.models.base import Base, BaseModel
from src.models.user import User
from src.models.participant import Participant
from src.models.visa import Visa
from src.models.document import Document

__all__ = ["Base", "BaseModel", "User", "Participant", "Visa", "Document"]
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/models/test_document.py -v`

Expected: All tests pass (3 passed)

**Step 5: Commit**

```bash
git add src/models/document.py src/models/__init__.py tests/models/test_document.py
git commit -m "feat: add Document model for file storage - Bali_visa-m61"
```

---

## Task 9: Create Event Model

**Files:**
- Create: `src/models/event.py`
- Modify: `src/models/__init__.py`

**Step 1: Write the failing test**

Create `tests/models/test_event.py`:

```python
import pytest
import json
from src.models.event import Event


@pytest.mark.asyncio
async def test_event_model_has_all_columns():
    """Test that Event model has all required columns"""
    from sqlalchemy import inspect

    mapper = inspect(Event)
    columns = [c.key for c in mapper.columns]

    required_columns = [
        "id",
        "user_id",
        "participant_id",
        "event_type",
        "event_data",
        "created_at",
    ]

    for col in required_columns:
        assert col in columns, f"Missing column: {col}"


@pytest.mark.asyncio
async def test_event_user_foreign_key():
    """Test that user_id is a foreign key to users table"""
    from sqlalchemy import inspect

    mapper = inspect(Event)
    user_id_col = mapper.columns["user_id"]

    # Check for foreign key constraint
    assert len(user_id_col.foreign_keys) > 0

    # Check it references users.id
    fk = list(user_id_col.foreign_keys)[0]
    assert fk.column.table.name == "users"
    assert fk.column.name == "id"


@pytest.mark.asyncio
async def test_event_participant_foreign_key_is_nullable():
    """Test that participant_id foreign key is nullable"""
    from sqlalchemy import inspect

    mapper = inspect(Event)
    participant_id_col = mapper.columns["participant_id"]

    # Should be nullable (events can be without participant)
    assert participant_id_col.nullable, "participant_id should be nullable"


@pytest.mark.asyncio
async def test_event_stores_json_data():
    """Test that event_data can store JSON"""
    event = Event(
        user_id=1,
        event_type="visa_checked",
        event_data={"visa_id": 123, "status": "active"},
    )

    # Should be dict or JSON string
    assert event.event_data is not None


@pytest.mark.asyncio
async def test_event_repr():
    """Test Event string representation"""
    event = Event(
        id=1,
        user_id=1,
        event_type="visa_checked",
    )

    repr_str = repr(event)

    assert "Event" in repr_str
    assert "visa_checked" in repr_str
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/models/test_event.py -v`

Expected: `ImportError: cannot import name 'Event'`

**Step 3: Create minimal implementation**

Create `src/models/event.py`:

```python
from typing import Optional, Any
from sqlalchemy import String, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column
from src.models.base import BaseModel


class Event(BaseModel):
    """Event model for logging user and system actions.

    Stores history of all actions: visa checks, extensions, document uploads, etc.

    Attributes:
        id: Primary key.
        user_id: Foreign key to users table.
        participant_id: Optional foreign key to participants (for participant-specific events).
        event_type: Type of event (e.g., 'visa_checked', 'document_uploaded').
        event_data: JSON data with event details.
        created_at: Event timestamp.
    """

    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    participant_id: Mapped[Optional[int]] = mapped_column(ForeignKey("participants.id"), nullable=True, index=True)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    event_data: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)

    def __repr__(self) -> str:
        return f"<Event(id={self.id}, type='{self.event_type}')>"
```

Modify `src/models/__init__.py`:
```python
"""SQLAlchemy models package."""

from src.models.base import Base, BaseModel
from src.models.user import User
from src.models.participant import Participant
from src.models.visa import Visa
from src.models.document import Document
from src.models.event import Event

__all__ = ["Base", "BaseModel", "User", "Participant", "Visa", "Document", "Event"]
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/models/test_event.py -v`

Expected: All tests pass (5 passed)

**Step 5: Commit**

```bash
git add src/models/event.py src/models/__init__.py tests/models/test_event.py
git commit -m "feat: add Event model for action logging - Bali_visa-m61"
```

---

## Task 10: Create Localization Model

**Files:**
- Create: `src/models/localization.py`
- Modify: `src/models/__init__.py`

**Step 1: Write the failing test**

Create `tests/models/test_localization.py`:

```python
import pytest
from src.models.localization import Localization


@pytest.mark.asyncio
async def test_localization_model_has_all_columns():
    """Test that Localization model has all required columns"""
    from sqlalchemy import inspect

    mapper = inspect(Localization)
    columns = [c.key for c in mapper.columns]

    required_columns = [
        "key",
        "lang",
        "text",
    ]

    for col in required_columns:
        assert col in columns, f"Missing column: {col}"


@pytest.mark.asyncio
async def test_localization_composite_primary_key():
    """Test that (key, lang) forms composite primary key"""
    from sqlalchemy import inspect

    mapper = inspect(Localization)
    primary_key = mapper.primary_key

    # Should have 2 columns in primary key
    assert len(primary_key) == 2, "Should have composite primary key"

    pk_columns = [c.key for c in primary_key]
    assert "key" in pk_columns
    assert "lang" in pk_columns


@pytest.mark.asyncio
async def test_localization_repr():
    """Test Localization string representation"""
    loc = Localization(
        key="main_menu.title",
        lang="en",
        text="Main Menu",
    )

    repr_str = repr(loc)

    assert "Localization" in repr_str
    assert "main_menu.title" in repr_str
    assert "en" in repr_str
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/models/test_localization.py -v`

Expected: `ImportError: cannot import name 'Localization'`

**Step 3: Create minimal implementation**

Create `src/models/localization.py`:

```python
from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column
from src.models.base import BaseModel


class Localization(BaseModel):
    """Localization model for storing UI text translations.

    Stores all user-facing text in multiple languages.
    Composite primary key on (key, lang).

    Attributes:
        key: Translation key (e.g., 'main_menu.title').
        lang: Language code (e.g., 'en', 'ru').
        text: Translated text content.
        created_at: Record creation timestamp.
        updated_at: Record update timestamp.
    """

    __tablename__ = "localization"

    key: Mapped[str] = mapped_column(String(100), primary_key=True, nullable=False)
    lang: Mapped[str] = mapped_column(String(2), primary_key=True, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)

    def __repr__(self) -> str:
        return f"<Localization(key='{self.key}', lang='{self.lang}')>"
```

Modify `src/models/__init__.py`:
```python
"""SQLAlchemy models package."""

from src.models.base import Base, BaseModel
from src.models.user import User
from src.models.participant import Participant
from src.models.visa import Visa
from src.models.document import Document
from src.models.event import Event
from src.models.localization import Localization

__all__ = ["Base", "BaseModel", "User", "Participant", "Visa", "Document", "Event", "Localization"]
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/models/test_localization.py -v`

Expected: All tests pass (3 passed)

**Step 5: Commit**

```bash
git add src/models/localization.py src/models/__init__.py tests/models/test_localization.py
git commit -m "feat: add Localization model with composite primary key - Bali_visa-m61"
```

---

## Task 11: Setup Alembic for Database Migrations

**Files:**
- Create: `alembic.ini`
- Create: `alembic/env.py`
- Create: `alembic/script.py.mako`

**Step 1: Write the failing test**

Create `tests/alembic/test_alembic_setup.py`:

```python
import pytest
from pathlib import Path


def test_alembic_ini_exists():
    """Test that alembic.ini configuration file exists"""
    alembic_ini = Path("alembic.ini")

    assert alembic_ini.exists(), "alembic.ini should exist"


def test_alembic_env_py_exists():
    """Test that alembic/env.py exists"""
    env_py = Path("alembic/env.py")

    assert env_py.exists(), "alembic/env.py should exist"


def test_alembic_script_mako_exists():
    """Test that alembic/script.py.mako template exists"""
    script_mako = Path("alembic/script.py.mako")

    assert script_mako.exists(), "alembic/script.py.mako should exist"


def test_alembic_versions_directory_exists():
    """Test that alembic/versions directory exists"""
    versions_dir = Path("alembic/versions")

    assert versions_dir.exists(), "alembic/versions directory should exist"
    assert versions_dir.is_dir(), "alembic/versions should be a directory"
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/alembic/test_alembic_setup.py -v`

Expected: All tests fail (files don't exist)

**Step 3: Create minimal implementation**

Create `alembic.ini`:

```ini
# Alembic Configuration File

[alembic]
# Path to migration scripts
script_location = alembic

# Template used to generate migration files
file_template = %%(year)d%%(month).2d%%(day).2d_%%(hour).2d%%(minute).2d_%%(rev)s_%%(slug)s

# Timezone for migration timestamps
timezone = UTC

# Logging configuration
[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console
qualname =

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
datefmt = %H:%M:%S
```

Create `alembic/env.py`:

```python
import asyncio
from logging.config import fileConfig
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config
from alembic import context

# Import models for autogenerate support
from src.models.base import Base
from src.models import User, Participant, Visa, Document, Event, Localization

# Alembic Config object
config = context.config

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Set target metadata for autogenerate support
target_metadata = Base.metadata

# Database URL from environment
import os
database_url = os.getenv("DATABASE_URL", "postgresql+asyncpg://bali_visa:bali_visa_dev@localhost:5432/bali_visa_dev")
config.set_main_option("sqlalchemy.url", database_url)


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL and not an Engine,
    though an Engine is acceptable here as well. By skipping the Engine
    creation we don't even need a DBAPI to be available.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    """Run migrations with given connection."""
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Run migrations in async mode."""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine and associate a connection
    with the context.
    """
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

Create `alembic/script.py.mako`:

```python
"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

# revision identifiers, used by Alembic.
revision: str = ${repr(up_revision)}
down_revision: Union[str, None] = ${repr(down_revision)}
branch_labels: Union[str, Sequence[str], None] = ${repr(branch_labels)}
depends_on: Union[str, Sequence[str], None] = ${repr(depends_on)}


def upgrade() -> None:
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    ${downgrades if downgrades else "pass"}
```

Create `alembic/versions/.gitkeep`:
```python
# Directory for migration version files
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/alembic/test_alembic_setup.py -v`

Expected: All tests pass (4 passed)

**Step 5: Commit**

```bash
git add alembic.ini alembic/ tests/alembic/
git commit -m "feat: setup Alembic for database migrations - Bali_visa-m61"
```

---

## Task 12: Create Initial Database Migration

**Files:**
- Create: `alembic/versions/YYYYMMDD_HHMM_initial_schema.py` (generated)

**Step 1: Generate migration**

Run: `alembic revision --autogenerate -m "Initial schema with users, participants, visas, documents, events, localization"`

Expected: New migration file created in `alembic/versions/`

**Step 2: Verify migration file content**

Run: `ls -la alembic/versions/ | tail -1`

Expected: New migration file with timestamp

**Step 3: Review migration file**

Read the generated migration file and verify it contains:
- `users` table creation
- `participants` table creation
- `visas` table creation
- `documents` table creation
- `events` table creation
- `localization` table creation
- All foreign key constraints
- All indexes

**Step 4: Write test for migration**

Create `tests/alembic/test_migration.py`:

```python
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect, text
from src.database.connection import get_engine
import os


@pytest.mark.asyncio
async def test_upgrade_migration_creates_all_tables():
    """Test that migration creates all required tables"""
    # Get test database URL
    database_url = os.getenv("TEST_DATABASE_URL", "postgresql+asyncpg://bali_visa:bali_visa_dev@localhost:5432/bali_visa_dev")

    engine = get_engine(database_url)

    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Check tables exist
    async with engine.connect() as conn:
        result = await conn.execute(text("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """))

        tables = [row[0] for row in result.fetchall()]

        required_tables = [
            "users",
            "participants",
            "visas",
            "documents",
            "events",
            "localization",
        ]

        for table in required_tables:
            assert table in tables, f"Table {table} should exist"

    await engine.dispose()


@pytest.mark.asyncio
async def test_users_table_has_correct_columns():
    """Test that users table has all required columns"""
    database_url = os.getenv("TEST_DATABASE_URL", "postgresql+asyncpg://bali_visa:bali_visa_dev@localhost:5432/bali_visa_dev")

    engine = get_engine(database_url)

    async with engine.connect() as conn:
        inspector = inspect(conn)
        columns = [c["name"] for c in inspector.get_columns("users")]

        required_columns = [
            "id",
            "telegram_id",
            "language",
            "created_at",
            "last_active",
        ]

        for col in required_columns:
            assert col in columns, f"Column {col} should exist in users table"

    await engine.dispose()
```

**Step 5: Run test to verify migration works**

Run: `pytest tests/alembic/test_migration.py -v`

Expected: Tests pass (tables created successfully)

**Step 6: Commit**

```bash
git add alembic/versions/ tests/alembic/test_migration.py
git commit -m "feat: create initial database schema migration - Bali_visa-m61"
```

---

## Task 13: Create Database Session Manager

**Files:**
- Create: `src/database/session.py`

**Step 1: Write the failing test**

Create `tests/database/test_session_manager.py`:

```python
import pytest
from src.database.session import SessionManager
from src.database.config import get_database_url


@pytest.mark.asyncio
async def test_session_manager_initialization():
    """Test that SessionManager initializes correctly"""
    db_url = get_database_url()
    manager = SessionManager(db_url)

    assert manager.engine is not None
    assert manager.session_factory is not None


@pytest.mark.asyncio
async def test_session_manager_gets_session():
    """Test that SessionManager can create a session"""
    db_url = get_database_url()
    manager = SessionManager(db_url)

    async with manager.get_session() as session:
        assert session is not None


@pytest.mark.asyncio
async def test_session_manager_closes_connections():
    """Test that SessionManager properly closes connections"""
    db_url = get_database_url()
    manager = SessionManager(db_url)

    # Create and close session
    async with manager.get_session() as session:
        pass

    # Dispose engine
    await manager.close()

    # Should not raise errors
    await manager.close()
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/database/test_session_manager.py -v`

Expected: `ImportError: No module named 'src.database.session'`

**Step 3: Create minimal implementation**

Create `src/database/session.py`:

```python
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker
from src.database.connection import get_engine


class SessionManager:
    """Database session manager.

    Manages database engine and provides session creation.
    Implements singleton pattern for application-wide usage.

    Attributes:
        database_url: Database connection URL.
        engine: SQLAlchemy async engine.
        session_factory: Async session factory.
    """

    def __init__(self, database_url: str) -> None:
        """Initialize session manager.

        Args:
            database_url: Database connection URL.
        """
        self.database_url = database_url
        self.engine: AsyncEngine = get_engine(database_url)
        self.session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    @asynccontextmanager
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get database session context manager.

        Yields:
            AsyncSession for database operations.

        Example:
            async with session_manager.get_session() as session:
                result = await session.execute(select(User))
        """
        async with self.session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    async def close(self) -> None:
        """Close database engine and dispose connections."""
        if self.engine:
            await self.engine.dispose()
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/database/test_session_manager.py -v`

Expected: All tests pass (3 passed)

**Step 5: Commit**

```bash
git add src/database/session.py tests/database/test_session_manager.py
git commit -m "feat: add SessionManager for database connection handling - Bali_visa-m61"
```

---

## Task 14: Create Database Connection Pool Tests

**Files:**
- Create: `tests/database/test_connection_pool.py`

**Step 1: Write the failing test**

Create `tests/database/test_connection_pool.py`:

```python
import pytest
import asyncio
from src.database.connection import get_engine


@pytest.mark.asyncio
async def test_connection_pool_size():
    """Test that connection pool is configured with correct size"""
    engine = get_engine("postgresql+asyncpg://test:test@localhost/test")

    # Check pool size (default from connection.py)
    assert engine.pool.size() == 10, "Pool size should be 10"

    await engine.dispose()


@pytest.mark.asyncio
async def test_connection_pool_max_overflow():
    """Test that connection pool has max_overflow configured"""
    engine = get_engine("postgresql+asyncpg://test:test@localhost/test")

    # Check max_overflow
    assert engine.pool._max_overflow == 20, "Max overflow should be 20"

    await engine.dispose()


@pytest.mark.asyncio
async def test_multiple_connections_from_pool():
    """Test that multiple connections can be created from pool"""
    engine = get_engine("postgresql+asyncpg://test:test@localhost/test")

    # Create multiple connections
    async with engine.connect() as conn1:
        async with engine.connect() as conn2:
            async with engine.connect() as conn3:
                # All connections should be active
                assert conn1 is not None
                assert conn2 is not None
                assert conn3 is not None

    await engine.dispose()


@pytest.mark.asyncio
async def test_connection_pool_pre_ping():
    """Test that pool has pre_ping enabled for connection health checks"""
    engine = get_engine("postgresql+asyncpg://test:test@localhost/test")

    # Check pool configuration
    assert engine.pool._pre_ping is True, "Pre-ping should be enabled"

    await engine.dispose()
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/database/test_connection_pool.py -v`

Expected: Tests may fail or pass depending on pool implementation details

**Step 3: Update implementation if needed**

Update `src/database/connection.py` to ensure pool configuration is accessible:

```python
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine


def get_engine(database_url: str, pool_size: int = 10, max_overflow: int = 20) -> AsyncEngine:
    """Create async SQLAlchemy engine.

    Args:
        database_url: Database connection URL with asyncpg driver.
        pool_size: Number of connections to maintain in pool.
        max_overflow: Maximum overflow size of the pool.

    Returns:
        Configured AsyncEngine instance.
    """
    engine = create_async_engine(
        database_url,
        echo=False,
        pool_pre_ping=True,
        pool_size=pool_size,
        max_overflow=max_overflow,
    )
    return engine


def get_session(engine: AsyncEngine) -> AsyncSession:
    """Get async database session.

    Args:
        engine: SQLAlchemy async engine.

    Returns:
        AsyncSession instance for database operations.
    """
    async_session = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    return async_session()
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/database/test_connection_pool.py -v`

Expected: All tests pass (4 passed)

**Step 5: Commit**

```bash
git add src/database/connection.py tests/database/test_connection_pool.py
git commit -m "feat: add connection pool configuration and tests - Bali_visa-m61"
```

---

## Task 15: Create Integration Tests for Database Operations

**Files:**
- Create: `tests/integration/test_database_operations.py`

**Step 1: Write the failing test**

Create `tests/integration/test_database_operations.py`:

```python
import pytest
from datetime import datetime, date
from sqlalchemy import select
from src.models import User, Participant, Visa, Document, Event, Localization
from src.database.session import SessionManager
from src.database.config import get_database_url


@pytest.mark.asyncio
async def test_create_and_retrieve_user():
    """Test creating a user and retrieving it from database"""
    db_url = get_database_url()
    manager = SessionManager(db_url)

    async with manager.get_session() as session:
        # Create user
        user = User(telegram_id=12345, language="en")
        session.add(user)
        await session.commit()
        await session.refresh(user)

        # Retrieve user
        result = await session.execute(select(User).where(User.telegram_id == 12345))
        retrieved_user = result.scalar_one()

        assert retrieved_user.id == user.id
        assert retrieved_user.telegram_id == 12345
        assert retrieved_user.language == "en"

    await manager.close()


@pytest.mark.asyncio
async def test_user_with_participants_relationship():
    """Test creating a user with multiple participants"""
    db_url = get_database_url()
    manager = SessionManager(db_url)

    async with manager.get_session() as session:
        # Create user
        user = User(telegram_id=54321, language="ru")
        session.add(user)
        await session.flush()

        # Create participants
        participant1 = Participant(
            user_id=user.id,
            name="Ivan",
            surname="Petrov",
        )
        participant2 = Participant(
            user_id=user.id,
            name="Maria",
            surname="Ivanova",
        )

        session.add_all([participant1, participant2])
        await session.commit()

        # Query participants
        result = await session.execute(
            select(Participant).where(Participant.user_id == user.id)
        )
        participants = result.scalars().all()

        assert len(participants) == 2

    await manager.close()


@pytest.mark.asyncio
async def test_participant_with_visa():
    """Test creating a participant with visa"""
    db_url = get_database_url()
    manager = SessionManager(db_url)

    async with manager.get_session() as session:
        # Create user and participant
        user = User(telegram_id=99999, language="en")
        session.add(user)
        await session.flush()

        participant = Participant(
            user_id=user.id,
            name="John",
            surname="Doe",
        )
        session.add(participant)
        await session.flush()

        # Create visa
        visa = Visa(
            participant_id=participant.id,
            visa_type="B211A",
            visa_id="V123456789",
            expiration_date=date(2026, 12, 31),
            status="TERBIT",
        )
        session.add(visa)
        await session.commit()

        # Query visa
        result = await session.execute(
            select(Visa).where(Visa.participant_id == participant.id)
        )
        retrieved_visa = result.scalar_one()

        assert retrieved_visa.visa_type == "B211A"
        assert retrieved_visa.is_archived is False

    await manager.close()


@pytest.mark.asyncio
async def test_event_logging():
    """Test logging events to database"""
    db_url = get_database_url()
    manager = SessionManager(db_url)

    async with manager.get_session() as session:
        # Create user
        user = User(telegram_id=11111, language="en")
        session.add(user)
        await session.flush()

        # Log event
        event = Event(
            user_id=user.id,
            event_type="visa_checked",
            event_data={"visa_id": "V123", "status": "active"},
        )
        session.add(event)
        await session.commit()

        # Query events
        result = await session.execute(
            select(Event).where(Event.user_id == user.id)
        )
        events = result.scalars().all()

        assert len(events) == 1
        assert events[0].event_type == "visa_checked"

    await manager.close()


@pytest.mark.asyncio
async def test_localization_storage():
    """Test storing and retrieving localized strings"""
    db_url = get_database_url()
    manager = SessionManager(db_url)

    async with manager.get_session() as session:
        # Add localizations
        loc_en = Localization(
            key="main_menu.title",
            lang="en",
            text="Main Menu",
        )
        loc_ru = Localization(
            key="main_menu.title",
            lang="ru",
            text="Главное меню",
        )

        session.add_all([loc_en, loc_ru])
        await session.commit()

        # Query English localization
        result = await session.execute(
            select(Localization).where(
                Localization.key == "main_menu.title",
                Localization.lang == "en"
            )
        )
        loc = result.scalar_one()

        assert loc.text == "Main Menu"

        # Query Russian localization
        result = await session.execute(
            select(Localization).where(
                Localization.key == "main_menu.title",
                Localization.lang == "ru"
            )
        )
        loc = result.scalar_one()

        assert loc.text == "Главное меню"

    await manager.close()
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/integration/test_database_operations.py -v`

Expected: Tests may fail if database is not running

**Step 3: Setup test database and run tests**

First, start Docker containers:
```bash
docker-compose up -d postgres redis
```

Wait for database to be ready, then run tests:
```bash
pytest tests/integration/test_database_operations.py -v
```

Expected: All tests pass (6 passed)

**Step 4: Commit**

```bash
git add tests/integration/
git commit -m "test: add integration tests for database operations - Bali_visa-m61"
```

---

## Task 16: Create Pytest Configuration and Fixtures

**Files:**
- Create: `pytest.ini`
- Create: `tests/conftest.py`

**Step 1: Write pytest configuration**

Create `pytest.ini`:

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts =
    -v
    --strict-markers
    --tb=short
    --disable-warnings
asyncio_mode = auto
markers =
    asyncio: mark test as async
    integration: mark test as integration test
    slow: mark test as slow running
```

**Step 2: Create test fixtures**

Create `tests/conftest.py`:

```python
import pytest
import asyncio
from typing import AsyncGenerator, Generator
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from src.models.base import Base
from src.models import User, Participant, Visa, Document, Event, Localization
import os


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def test_engine() -> AsyncGenerator[AsyncEngine, None]:
    """Create test database engine."""
    test_db_url = os.getenv(
        "TEST_DATABASE_URL",
        "postgresql+asyncpg://bali_visa:bali_visa_dev@localhost:5432/bali_visa_dev"
    )

    engine = create_async_engine(
        test_db_url,
        echo=False,
        poolclass=NullPool,
    )

    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    # Drop tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest.fixture(scope="function")
async def db_session(test_engine: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    """Create test database session."""
    async_session_maker = async_sessionmaker(
        bind=test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with async_session_maker() as session:
        yield session

    await session.rollback()


@pytest.fixture
def sample_user_data():
    """Sample user data for testing."""
    return {
        "telegram_id": 12345,
        "language": "en",
    }


@pytest.fixture
def sample_participant_data():
    """Sample participant data for testing."""
    return {
        "name": "John",
        "surname": "Doe",
        "dob": None,
        "nationality": "US",
        "passport_number": "P123456789",
    }


@pytest.fixture
def sample_visa_data():
    """Sample visa data for testing."""
    return {
        "visa_type": "B211A",
        "visa_id": "V123456789",
        "application_id": "A987654321",
        "expiration_date": "2026-12-31",
        "status": "TERBIT",
        "is_archived": False,
    }
```

**Step 3: Run tests to verify fixtures work**

Run: `pytest tests/ -v --co` (collect tests)

Expected: All tests collected successfully

Run: `pytest tests/models/test_user.py -v`

Expected: Tests use fixtures and pass

**Step 4: Commit**

```bash
git add pytest.ini tests/conftest.py
git commit -m "test: add pytest configuration and test fixtures - Bali_visa-m61"
```

---

## Task 17: Create .env.example for Environment Variables

**Files:**
- Modify: `config/.env.example`

**Step 1: Update .env.example with database variables**

Update `config/.env.example`:

```bash
# Database Configuration
DATABASE_URL=postgresql+asyncpg://bali_visa:bali_visa_dev@localhost:5432/bali_visa_dev
TEST_DATABASE_URL=postgresql+asyncpg://bali_visa:bali_visa_dev@localhost:5432/bali_visa_dev

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# E-Visa Portal Credentials
EVISA_EMAIL=your_email@example.com
EVISA_PASSWORD=your_password

# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN=your_telegram_bot_token

# Application Configuration
LOG_LEVEL=INFO
```

**Step 2: Verify file exists and is complete**

Run: `cat config/.env.example`

Expected: All environment variables documented

**Step 3: Commit**

```bash
git add config/.env.example
git commit -m "docs: update .env.example with database and Redis variables - Bali_visa-m61"
```

---

## Task 18: Create README for Database Setup

**Files:**
- Create: `docs/DATABASE_SETUP.md`

**Step 1: Create database setup documentation**

Create `docs/DATABASE_SETUP.md`:

```markdown
# Database Setup Guide

This guide covers setting up the development database for the Bali Visa Telegram Bot.

## Prerequisites

- Docker and Docker Compose installed
- Python 3.11+
- PostgreSQL client tools (optional)

## Quick Start

### 1. Start Database Services

```bash
docker-compose up -d postgres redis
```

This starts:
- PostgreSQL 14 on port 5432
- Redis 7 on port 6379

### 2. Run Database Migrations

```bash
alembic upgrade head
```

This creates all tables: `users`, `participants`, `visas`, `documents`, `events`, `localization`.

### 3. Verify Database Connection

```bash
python -c "from src.database.config import get_database_url; print(get_database_url())"
```

Expected output: `postgresql+asyncpg://bali_visa:bali_visa_dev@localhost:5432/bali_visa_dev`

## Database Schema

### Users Table
- `id`: Primary key
- `telegram_id`: Unique Telegram user ID
- `language`: User language preference (default: 'en')
- `created_at`: Account creation timestamp
- `last_active`: Last activity timestamp

### Participants Table
- Links to users table (foreign key)
- Stores personal data: name, surname, DOB, nationality
- Passport information: number, photo URL
- e-Visa credentials (encrypted): email, password

### Visas Table
- Links to participants table (foreign key)
- Visa details: type, visa_id, application_id
- Dates: arrival, expiration
- Status and archive flag

### Documents Table
- Links to participants table (foreign key)
- Document type, file URL, size

### Events Table
- Links to users and participants tables
- Event type and JSON data
- Action logging and audit trail

### Localization Table
- Composite primary key: (key, lang)
- Translation key and text

## Running Tests

### Unit Tests (Models)

```bash
pytest tests/models/ -v
```

### Integration Tests (Database Operations)

```bash
# Ensure database is running
docker-compose up -d postgres

# Run tests
pytest tests/integration/ -v
```

### All Tests

```bash
pytest tests/ -v
```

## Database Migrations

### Create New Migration

```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply Migrations

```bash
alembic upgrade head
```

### Rollback Migration

```bash
alembic downgrade -1
```

### View Migration History

```bash
alembic history
```

## Connection Pooling

The application uses SQLAlchemy async connection pooling:

- **Pool size**: 10 connections
- **Max overflow**: 20 additional connections
- **Pre-ping**: Enabled (validates connections before use)

Configuration in `src/database/connection.py`:

```python
engine = create_async_engine(
    database_url,
    echo=False,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)
```

## Redis Usage

Redis is used for:

- Session storage
- Caching
- Bot state management

Connection URL: `redis://localhost:6379/0`

## Troubleshooting

### Database Connection Errors

**Problem**: `connection refused` or `database does not exist`

**Solution**:
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Restart if needed
docker-compose restart postgres
```

### Migration Conflicts

**Problem**: `alembic.util.exc.CommandError: Target database is not up to date`

**Solution**:
```bash
# Check current version
alembic current

# Upgrade to latest
alembic upgrade head
```

### Test Failures

**Problem**: Tests fail with database errors

**Solution**:
```bash
# Ensure test database exists
docker-compose up -d postgres

# Set TEST_DATABASE_URL if different
export TEST_DATABASE_URL="postgresql+asyncpg://..."

# Run tests again
pytest tests/ -v
```

## Production Considerations

For production deployment:

1. **Use strong passwords** in environment variables
2. **Enable SSL** for database connections
3. **Configure backup strategy** for PostgreSQL
4. **Adjust pool sizes** based on load
5. **Monitor connection usage** with tools like pgAdmin
6. **Use Redis persistence** for data durability

## Next Steps

- [ ] Setup Redis for session management
- [ ] Create database indexes for performance
- [ ] Add database backup scripts
- [ ] Configure monitoring and logging
- [ ] Setup production database (AWS RDS, etc.)
```

**Step 2: Verify documentation is complete**

Run: `cat docs/DATABASE_SETUP.md | head -50`

Expected: Documentation displays correctly

**Step 3: Commit**

```bash
git add docs/DATABASE_SETUP.md
git commit -m "docs: add database setup guide - Bali_visa-m61"
```

---

## Task 19: Final Verification and Cleanup

**Files:**
- All project files

**Step 1: Run all tests**

Run: `pytest tests/ -v`

Expected: All tests pass (20+ tests)

**Step 2: Verify Docker configuration**

Run: `docker-compose config`

Expected: Valid YAML, no errors

**Step 3: Test database migrations**

Run: `alembic upgrade head`

Expected: Migrations apply successfully

**Step 4: Check all files are created**

Run: `git status`

Expected: All new files tracked

**Step 5: Verify project structure**

Run: `tree -L 3 -I '__pycache__|*.pyc|.pytest_cache'`

Expected structure:
```
.
├── alembic/
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
├── src/
│   ├── database/
│   │   ├── config.py
│   │   ├── connection.py
│   │   └── session.py
│   └── models/
│       ├── base.py
│       ├── user.py
│       ├── participant.py
│       ├── visa.py
│       ├── document.py
│       ├── event.py
│       └── localization.py
├── tests/
│   ├── database/
│   ├── models/
│   ├── integration/
│   ├── alembic/
│   └── conftest.py
├── Dockerfile
├── docker-compose.yml
└── alembic.ini
```

**Step 6: Final commit**

```bash
git add .
git commit -m "feat: complete database and Docker infrastructure setup - Bali_visa-m61

- Docker setup with PostgreSQL 14 and Redis 7
- SQLAlchemy models with async support
- Alembic migrations for schema management
- Connection pooling configured
- Comprehensive TDD test suite (20+ tests)
- Database documentation and setup guide

Closes Bali_visa-m61"
```

---

## Summary

This implementation plan sets up the complete infrastructure for the Bali Visa Telegram Bot:

✅ **Docker Environment**: PostgreSQL 14 + Redis 7 with docker-compose
✅ **Database Models**: Users, Participants, Visas, Documents, Events, Localization
✅ **Async SQLAlchemy**: Full async support with connection pooling
✅ **Alembic Migrations**: Database version control and schema management
✅ **TDD Test Suite**: 20+ tests covering models, database operations, and integration
✅ **Documentation**: Complete setup guide and environment configuration

**Total Tasks**: 19
**Estimated Time**: 4-6 hours
**Test Coverage**: Models, database operations, migrations, connection pooling

---

**Next Steps After This Plan:**

1. Start Docker services: `docker-compose up -d`
2. Run migrations: `alembic upgrade head`
3. Run tests: `pytest tests/ -v`
4. Begin next phase: Backend API + OCR Pipeline (Bali_visa-nhg)

---

**Created:** 2026-02-03
**Author:** Implementation Plan for Bali Visa Bot Infrastructure
**Issue Reference:** Bali_visa-m61

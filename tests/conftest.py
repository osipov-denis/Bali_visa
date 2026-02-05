"""Pytest configuration and shared fixtures."""
import asyncio
import os
import pytest
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine, async_sessionmaker

# Add project root to Python path
import sys
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    # Windows ProactorEventLoop is incompatible with asyncpg
    # Use SelectorEventLoop on Windows for PostgreSQL tests
    if os.name == 'nt':  # Windows
        loop = asyncio.SelectorEventLoop()
    else:
        loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_engine():
    """Create a test database engine.

    Uses TEST_DATABASE_URL if set, otherwise uses a default SQLite URL for testing.
    """
    test_db_url = os.getenv("TEST_DATABASE_URL", "sqlite+aiosqlite:///:memory:")
    engine = create_async_engine(
        test_db_url,
        echo=False,
        pool_pre_ping=True,
    )

    yield engine

    await engine.dispose()


@pytest.fixture(scope="function")
async def db_session(test_engine):
    """Create a test database session.

    Creates a new session for each test function.
    """
    async_session = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with async_session() as session:
        yield session

    # Cleanup is handled by the context manager


@pytest.fixture
def sample_user_data():
    """Provide sample user data for testing."""
    return {
        "telegram_id": "123456789",
        "language": "en",
        "last_active": None,
    }


@pytest.fixture
def sample_participant_data():
    """Provide sample participant data for testing."""
    return {
        "user_id": 1,
        "name": "John",
        "surname": "Doe",
        "dob": None,
        "nationality": "American",
        "passport_number": "US12345678",
        "passport_photo_url": None,
        "evisa_email": None,
        "evisa_password_encrypted": None,
    }


@pytest.fixture
def sample_visa_data():
    """Provide sample visa data for testing."""
    return {
        "participant_id": 1,
        "visa_type": "B211A",
        "visa_id": "ABC123XYZ",
        "application_id": "APP789",
        "arrival_date": None,
        "expiration_date": None,
        "status": "active",
        "is_archived": False,
        "last_checked": None,
    }


@pytest.fixture
def sample_document_data():
    """Provide sample document data for testing."""
    return {
        "participant_id": 1,
        "document_type": "passport",
        "file_url": "https://example.com/passport.jpg",
        "file_size_bytes": 1024000,
        "uploaded_at": None,
    }


@pytest.fixture
def sample_event_data():
    """Provide sample event data for testing."""
    return {
        "user_id": 1,
        "participant_id": None,
        "event_type": "visa_check",
        "event_data": {"visa_id": "ABC123", "status": "valid"},
    }


@pytest.fixture
def sample_localization_data():
    """Provide sample localization data for testing."""
    return {
        "key": "welcome_message",
        "lang": "en",
        "text": "Welcome to Bali Visa Bot!",
    }


@pytest.fixture(scope="session")
def database_url():
    """Get database URL from environment.

    Returns None if not set, allowing tests to skip gracefully.
    """
    try:
        return os.getenv("DATABASE_URL")
    except Exception:
        return None

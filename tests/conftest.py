"""
Pytest configuration and shared fixtures for all tests.
"""
import os
import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add project root to Python path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from db.models import Base


@pytest.fixture(scope="session")
def test_database_url():
    """Test database URL (in-memory SQLite for tests)."""
    return "sqlite:///:memory:"


@pytest.fixture(scope="function")
def db_engine(test_database_url):
    """Create a fresh database engine for each test."""
    engine = create_engine(test_database_url, echo=False)
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture(scope="function")
def db_session(db_engine):
    """Create a fresh database session for each test."""
    Session = sessionmaker(bind=db_engine)
    session = Session()
    yield session
    session.rollback()
    session.close()


@pytest.fixture
def sample_passport_data():
    """Sample passport data for testing."""
    return {
        "passport_number": "123456789",
        "full_name": "IVANOV IVAN IVANOVICH",
        "surname": "IVANOV",
        "given_names": "IVAN IVANOVICH",
        "nationality": "RUS",
        "date_of_birth": "1990-01-15",
        "place_of_birth": "MOSCOW",
        "date_of_issue": "2020-01-01",
        "date_of_expiry": "2030-01-01",
        "sex": "M",
        "mrz_line1": "P<RUSIVANOV<<IVAN<IVANOVICH<<<<<<<<<<<<<<",
        "mrz_line2": "1234567890RUS9001159M3001015<<<<<<<<<<<<02",
    }


@pytest.fixture
def sample_user_data():
    """Sample user data for testing."""
    return {
        "telegram_id": 123456789,
        "username": "test_user",
        "language": "en",
    }


@pytest.fixture
def temp_test_dir(tmp_path):
    """Create a temporary directory for test files."""
    test_dir = tmp_path / "test_files"
    test_dir.mkdir()
    return test_dir


@pytest.fixture
def mock_telegram_file():
    """Mock Telegram file object."""
    class MockFile:
        def __init__(self):
            self.file_id = "test_file_id_123"
            self.file_unique_id = "test_unique_id_123"
            self.file_size = 1024

        async def download_to_drive(self, custom_path):
            """Mock download method."""
            # Create a dummy file
            Path(custom_path).write_bytes(b"fake image data")

    return MockFile()


@pytest.fixture(autouse=True)
def reset_env():
    """Reset environment variables before each test."""
    # Store original env vars
    original_env = dict(os.environ)

    # Set test environment variables
    os.environ["DATABASE_URL"] = "sqlite:///:memory:"
    os.environ["REDIS_URL"] = "redis://localhost:6379/15"  # Use test DB 15
    os.environ["TELEGRAM_BOT_TOKEN"] = "test_token"
    os.environ["ENCRYPTION_KEY"] = "test_encryption_key_32_bytes_long!!"
    os.environ["CAPTCHA_KEY"] = "test_captcha_key"
    os.environ["EVISA_API_URL"] = "http://localhost:8000"

    yield

    # Restore original env vars
    os.environ.clear()
    os.environ.update(original_env)

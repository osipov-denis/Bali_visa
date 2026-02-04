"""Test database connection pool configuration."""
import pytest
from src.database.connection import get_engine
from src.database.session import SessionManager


def test_connection_pool_default_size():
    """Test that connection pool has default size of 10."""
    db_url = "postgresql+asyncpg://user:pass@localhost/test_db"

    engine = get_engine(db_url)

    assert engine.pool.size() == 10
    assert engine.pool._max_overflow == 20


def test_connection_pool_custom_size():
    """Test that connection pool can be configured with custom size."""
    db_url = "postgresql+asyncpg://user:pass@localhost/test_db"

    manager = SessionManager(db_url, pool_size=5, max_overflow=10)

    assert manager.engine.pool.size() == 5
    assert manager.engine.pool._max_overflow == 10


def test_connection_pool_pre_ping_enabled():
    """Test that pool pre_ping is enabled to detect stale connections."""
    db_url = "postgresql+asyncpg://user:pass@localhost/test_db"

    engine = get_engine(db_url)

    # Check that pre_ping is enabled
    assert engine.pool._pre_ping is True


@pytest.mark.asyncio
async def test_multiple_concurrent_sessions():
    """Test that multiple sessions can be created concurrently."""
    db_url = "postgresql+asyncpg://user:pass@localhost/test_db"

    manager = SessionManager(db_url, pool_size=5, max_overflow=10)

    # Create multiple sessions
    sessions = []
    for _ in range(3):
        session = manager.session_factory()
        sessions.append(session)

    # All sessions should be different instances
    assert len(set(sessions)) == 3

    # Clean up
    for session in sessions:
        await session.close()

    await manager.close()


def test_connection_pool_configuration():
    """Test that connection pool is properly configured."""
    db_url = "postgresql+asyncpg://user:pass@localhost/test_db"

    manager = SessionManager(db_url)

    engine = manager.engine

    # Check pool configuration
    assert engine.pool.size() == 10
    assert engine.pool._max_overflow == 20

    # Check that echo is disabled
    assert engine.echo is False

    # Check pre_ping is enabled
    assert engine.pool._pre_ping is True

    # Clean up
    import asyncio
    asyncio.run(manager.close())


@pytest.mark.asyncio
async def test_session_manager_pool_configuration():
    """Test SessionManager with custom pool configuration."""
    db_url = "postgresql+asyncpg://user:pass@localhost/test_db"

    # Create manager with custom pool settings
    manager = SessionManager(
        db_url,
        pool_size=15,
        max_overflow=25
    )

    assert manager.engine.pool.size() == 15
    assert manager.engine.pool._max_overflow == 25

    await manager.close()


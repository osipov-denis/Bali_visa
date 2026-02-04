"""Test SessionManager for database connection handling."""
import pytest
from src.database.session import SessionManager


def test_session_manager_init():
    """Test SessionManager initialization."""
    db_url = "postgresql+asyncpg://user:pass@localhost/test_db"

    manager = SessionManager(db_url)

    assert manager.database_url == db_url
    assert manager.engine is not None
    assert manager.session_factory is not None


@pytest.mark.asyncio
async def test_session_manager_get_session():
    """Test that get_session returns a valid session."""
    db_url = "postgresql+asyncpg://user:pass@localhost/test_db"

    manager = SessionManager(db_url)

    # get_session should be an async context manager
    async with manager.get_session() as session:
        assert session is not None
        # Session should have necessary attributes
        assert hasattr(session, 'execute')
        assert hasattr(session, 'commit')
        assert hasattr(session, 'rollback')
        assert hasattr(session, 'close')

    # Clean up
    await manager.close()


@pytest.mark.asyncio
async def test_session_manager_close():
    """Test that close properly disposes of the engine."""
    db_url = "postgresql+asyncpg://user:pass@localhost/test_db"

    manager = SessionManager(db_url)

    # Engine should exist before close
    assert manager.engine is not None

    # Close the manager
    await manager.close()


def test_session_manager_context_manager():
    """Test that SessionManager can be used as a context manager."""
    db_url = "postgresql+asyncpg://user:pass@localhost/test_db"

    # Should support async context manager protocol
    assert hasattr(SessionManager, '__aenter__')
    assert hasattr(SessionManager, '__aexit__')


@pytest.mark.asyncio
async def test_session_manager_multiple_sessions():
    """Test that multiple sessions can be created."""
    db_url = "postgresql+asyncpg://user:pass@localhost/test_db"

    manager = SessionManager(db_url)

    async with manager.get_session() as session1:
        async with manager.get_session() as session2:
            # Should be different session instances
            assert session1 is not session2

    # Clean up
    await manager.close()

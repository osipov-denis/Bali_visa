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

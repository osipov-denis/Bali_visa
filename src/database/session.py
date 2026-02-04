"""Database session manager for connection handling."""
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine


class SessionManager:
    """Manages database connections and sessions.

    Provides a clean interface for creating database sessions
    with proper connection pooling and resource management.
    """

    def __init__(self, database_url: str, pool_size: int = 10, max_overflow: int = 20):
        """Initialize the session manager.

        Args:
            database_url: Database connection URL with asyncpg driver.
            pool_size: Number of connections to maintain in the pool.
            max_overflow: Maximum overflow connections beyond pool_size.
        """
        self.database_url = database_url
        self.engine: AsyncEngine = create_async_engine(
            database_url,
            echo=False,
            pool_pre_ping=True,
            pool_size=pool_size,
            max_overflow=max_overflow,
        )
        self.session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
            self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    @asynccontextmanager
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get a database session context manager.

        Yields:
            AsyncSession: Database session for operations.

        Example:
            async with session_manager.get_session() as session:
                await session.execute(query)
                await session.commit()
        """
        async with self.session_factory() as session:
            yield session

    async def close(self) -> None:
        """Dispose of the database engine and close all connections.

        Call this when shutting down the application.
        """
        if self.engine:
            await self.engine.dispose()

    async def __aenter__(self):
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()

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

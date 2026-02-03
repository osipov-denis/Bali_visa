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

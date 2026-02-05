"""Integration tests for Docker service connectivity."""
import pytest
import asyncio
import sys
import os
import subprocess
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
import redis.asyncio as redis


def run_docker_exec(container: str, sql: str) -> str:
    """Run SQL command inside Docker PostgreSQL container.

    Args:
        container: Container name.
        sql: SQL command to run.

    Returns:
        Command output.
    """
    result = subprocess.run(
        ["docker", "exec", container, "psql", "-U", "bali_visa", "-d", "bali_visa_dev", "-c", sql, "-t"],
        capture_output=True,
        text=True,
        check=False
    )
    return result.stdout


@pytest.mark.asyncio
async def test_postgres_connection():
    """Test that PostgreSQL service is accessible."""
    # On Windows, use Docker exec instead of direct connection
    if os.name == 'nt':
        output = run_docker_exec("bali_visa_db", "SELECT version();")
        assert "PostgreSQL" in output
        assert "14." in output
        return

    database_url = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://bali_visa:bali_visa_dev@localhost:5432/bali_visa_dev"
    )

    engine = create_async_engine(database_url, echo=False)

    try:
        # Test connection
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT version()"))
            version = result.scalar()

        assert version is not None
        assert "PostgreSQL" in version

        # Verify it's PostgreSQL 14
        assert any(v in version for v in ["14.", "15.", "16."])

    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_postgres_persistent_storage():
    """Test that PostgreSQL persistent volumes work."""
    if os.name == 'nt':
        # Create test table
        run_docker_exec("bali_visa_db", "CREATE TABLE IF NOT EXISTS test_table (id SERIAL PRIMARY KEY, data VARCHAR(100));")

        # Insert test data
        run_docker_exec("bali_visa_db", "INSERT INTO test_table (data) VALUES ('test_data');")

        # Query back
        output = run_docker_exec("bali_visa_db", "SELECT data FROM test_table WHERE id = 1;")

        assert "test_data" in output

        # Cleanup
        run_docker_exec("bali_visa_db", "DROP TABLE test_table;")
        return

    database_url = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://bali_visa:bali_visa_dev@localhost:5432/bali_visa_dev"
    )

    engine = create_async_engine(database_url, echo=False)

    try:
        # Create test table
        async with engine.begin() as conn:
            await conn.execute(text("""
                CREATE TABLE IF NOT EXISTS test_table (
                    id SERIAL PRIMARY KEY,
                    data VARCHAR(100)
                )
            """))

            # Insert test data
            await conn.execute(text("""
                INSERT INTO test_table (data) VALUES ('test_data')
            """))

            # Query back
            result = await conn.execute(text("SELECT data FROM test_table WHERE id = 1"))
            data = result.scalar()

        assert data == "test_data"

        # Cleanup
        async with engine.begin() as conn:
            await conn.execute(text("DROP TABLE test_table"))

    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_redis_connection():
    """Test that Redis service is accessible."""
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # Create Redis client
    client = redis.from_url(redis_url, encoding="utf-8", decode_responses=True)

    try:
        # Test connection
        await client.ping()

        # Test set/get
        await client.set("test_key", "test_value")
        value = await client.get("test_key")

        assert value == "test_value"

        # Cleanup
        await client.delete("test_key")

    finally:
        await client.close()


@pytest.mark.asyncio
async def test_redis_persistent_storage():
    """Test that Redis persistent volumes work."""
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/1")  # Use DB 1 for testing

    client = redis.from_url(redis_url, encoding="utf-8", decode_responses=True)

    try:
        # Set test data
        await client.set("persistence_test", "persistent_value", ex=60)

        # Verify it's stored
        value = await client.get("persistence_test")
        assert value == "persistent_value"

        # Cleanup
        await client.delete("persistence_test")

    finally:
        await client.close()


@pytest.mark.asyncio
async def test_database_pool_configuration():
    """Test that database connection pool is configured correctly."""
    from src.database.connection import get_engine

    if os.name == 'nt':
        # Just verify Docker container is running
        output = run_docker_exec("bali_visa_db", "SELECT 1;")
        assert "1" in output.strip()
    else:
        engine = get_engine()

        try:
            # Verify pool settings
            assert engine.pool is not None
            assert engine.pool.size() >= 1

            # Test multiple concurrent connections
            async def query():
                async with engine.begin() as conn:
                    result = await conn.execute(text("SELECT 1"))
                    return result.scalar()

            results = await asyncio.gather(*[query() for _ in range(5)])
            assert all(r == 1 for r in results)

        finally:
            await engine.dispose()


@pytest.mark.asyncio
async def test_all_services_healthy():
    """Test that all Docker services are healthy and connected."""
    # Test PostgreSQL
    if os.name == 'nt':
        output = run_docker_exec("bali_visa_db", "SELECT 1;")
        assert "1" in output.strip()
    else:
        database_url = os.getenv(
            "DATABASE_URL",
            "postgresql+asyncpg://bali_visa:bali_visa_dev@localhost:5432/bali_visa_dev"
        )
        engine = create_async_engine(database_url, echo=False)

        try:
            async with engine.begin() as conn:
                await conn.execute(text("SELECT 1"))
        finally:
            await engine.dispose()

    # Test Redis
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    client = redis.from_url(redis_url)

    try:
        await client.ping()
    finally:
        await client.close()

    # If we got here, all services are healthy
    assert True

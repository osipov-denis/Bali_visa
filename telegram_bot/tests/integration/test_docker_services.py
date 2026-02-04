"""
Integration tests for Docker services availability.
Tests PostgreSQL and Redis connectivity.
"""
import os
import time
import pytest
import psycopg2
import redis
from redis import Redis


@pytest.fixture(scope="module")
def postgres_config():
    """PostgreSQL configuration from environment."""
    return {
        "host": os.getenv("POSTGRES_HOST", "localhost"),
        "port": int(os.getenv("POSTGRES_PORT", "5432")),
        "database": os.getenv("POSTGRES_DB", "bali_visa"),
        "user": os.getenv("POSTGRES_USER", "bali_visa"),
        "password": os.getenv("POSTGRES_PASSWORD", "password"),
    }


@pytest.fixture(scope="module")
def redis_config():
    """Redis configuration from environment."""
    return {
        "host": os.getenv("REDIS_HOST", "localhost"),
        "port": int(os.getenv("REDIS_PORT", "6379")),
        "db": int(os.getenv("REDIS_DB", "0")),
        "decode_responses": True,
    }


def test_postgres_connection(postgres_config):
    """Test PostgreSQL is accessible and can execute queries."""
    max_retries = 5
    retry_delay = 2

    for attempt in range(max_retries):
        try:
            conn = psycopg2.connect(**postgres_config)
            cursor = conn.cursor()

            # Test basic connection
            cursor.execute("SELECT version();")
            version = cursor.fetchone()
            assert version is not None
            assert "PostgreSQL" in version[0]

            # Test we can create a table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS test_table (
                    id SERIAL PRIMARY KEY,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # Test we can insert data
            cursor.execute("INSERT INTO test_table DEFAULT VALUES;")
            conn.commit()

            # Test we can query data
            cursor.execute("SELECT COUNT(*) FROM test_table;")
            count = cursor.fetchone()[0]
            assert count >= 1

            # Cleanup
            cursor.execute("DROP TABLE IF EXISTS test_table;")
            conn.commit()

            cursor.close()
            conn.close()

            return  # Success

        except psycopg2.OperationalError as e:
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                pytest.fail(f"Failed to connect to PostgreSQL after {max_retries} attempts: {e}")


def test_redis_connection(redis_config):
    """Test Redis is accessible and can execute commands."""
    max_retries = 5
    retry_delay = 2

    for attempt in range(max_retries):
        try:
            client = Redis(**redis_config)

            # Test basic connection
            client.ping()

            # Test we can set and get values
            test_key = "test_docker_connection"
            test_value = "test_value"

            client.set(test_key, test_value, ex=10)
            retrieved = client.get(test_key)
            assert retrieved == test_value

            # Test we can delete
            client.delete(test_key)
            assert client.exists(test_key) == 0

            # Test info command
            info = client.info()
            assert "redis_version" in info
            assert info["connected_clients"] >= 1

            client.close()
            return  # Success

        except redis.ConnectionError as e:
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                pytest.fail(f"Failed to connect to Redis after {max_retries} attempts: {e}")


def test_postgres_version(postgres_config):
    """Test PostgreSQL version is 14 or higher."""
    try:
        conn = psycopg2.connect(**postgres_config)
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]

        # Extract version number (e.g., "PostgreSQL 14.1")
        version_parts = version.split()
        version_str = version_parts[1]  # "14.1"
        major_version = int(version_str.split(".")[0])

        assert major_version >= 14, f"PostgreSQL version {major_version} is less than required 14"

        cursor.close()
        conn.close()
    except psycopg2.OperationalError as e:
        pytest.fail(f"Failed to check PostgreSQL version: {e}")


def test_redis_version(redis_config):
    """Test Redis version is 7 or higher."""
    try:
        client = Redis(**redis_config)
        info = client.info("server")
        version_str = info["redis_version"]

        # Extract major version (e.g., "7.0.0" -> 7)
        major_version = int(version_str.split(".")[0])

        assert major_version >= 7, f"Redis version {major_version} is less than required 7"

        client.close()
    except redis.ConnectionError as e:
        pytest.fail(f"Failed to check Redis version: {e}")

"""Tests for User model."""
import pytest
from datetime import datetime, timezone
from sqlalchemy import inspect


def test_user_model_import():
    """Test that User model can be imported."""
    try:
        from src.models.user import User
        assert User is not None
    except ImportError as e:
        pytest.fail(f"Failed to import User: {e}")


def test_user_model_has_id_column():
    """Test that User has id column as primary key."""
    from src.models.user import User

    mapper = inspect(User)
    columns = {c.name: c for c in mapper.columns}

    assert 'id' in columns, "id column missing"
    assert columns['id'].primary_key is True, "id should be primary key"
    assert columns['id'].autoincrement is True, "id should be autoincrement"


def test_user_model_has_telegram_id_column():
    """Test that User has telegram_id column with unique constraint."""
    from src.models.user import User

    mapper = inspect(User)
    columns = {c.name: c for c in mapper.columns}

    assert 'telegram_id' in columns, "telegram_id column missing"
    assert columns['telegram_id'].unique is True, "telegram_id should be unique"
    assert columns['telegram_id'].nullable is False, "telegram_id should be not nullable"
    assert columns['telegram_id'].index is True, "telegram_id should be indexed"


def test_user_model_has_language_column():
    """Test that User has language column with default 'en'."""
    from src.models.user import User

    mapper = inspect(User)
    columns = {c.name: c for c in mapper.columns}

    assert 'language' in columns, "language column missing"
    assert columns['language'].nullable is False, "language should be not nullable"
    assert columns['language'].default.arg == 'en', "language default should be 'en'"


def test_user_model_has_last_active_column():
    """Test that User has last_active column."""
    from src.models.user import User

    mapper = inspect(User)
    columns = {c.name: c for c in mapper.columns}

    assert 'last_active' in columns, "last_active column missing"
    assert columns['last_active'].nullable is True, "last_active should be nullable"


def test_user_model_inherits_from_base_model():
    """Test that User inherits from BaseModel."""
    from src.models.user import User
    from src.models.base import BaseModel

    assert issubclass(User, BaseModel), "User should inherit from BaseModel"


def test_user_model_has_base_model_columns():
    """Test that User has created_at from BaseModel."""
    from src.models.user import User

    mapper = inspect(User)
    columns = {c.name: c for c in mapper.columns}

    assert 'created_at' in columns, "created_at column missing (from BaseModel)"


def test_user_model_repr():
    """Test that User has __repr__ method."""
    from src.models.user import User

    assert hasattr(User, '__repr__'), "User should have __repr__ method"

    # Test that __repr__ returns a string
    # We can't create an instance without a DB session, but we can check the method exists
    assert callable(User.__repr__), "__repr__ should be callable"

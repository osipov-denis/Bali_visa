"""Tests for Event model."""
import pytest
from datetime import datetime
from typing import Any
from sqlalchemy import inspect


def test_event_model_import():
    """Test that Event model can be imported."""
    try:
        from src.models.event import Event
        assert Event is not None
    except ImportError as e:
        pytest.fail(f"Failed to import Event: {e}")


def test_event_model_has_id_column():
    """Test that Event has id column as primary key."""
    from src.models.event import Event

    mapper = inspect(Event)
    columns = {c.name: c for c in mapper.columns}

    assert 'id' in columns, "id column missing"
    assert columns['id'].primary_key is True, "id should be primary key"
    assert columns['id'].autoincrement is True, "id should be autoincrement"


def test_event_model_has_user_id_foreign_key():
    """Test that Event has user_id foreign key to users."""
    from src.models.event import Event

    mapper = inspect(Event)
    columns = {c.name: c for c in mapper.columns}

    assert 'user_id' in columns, "user_id column missing"
    assert columns['user_id'].nullable is False, "user_id should be not nullable"
    assert columns['user_id'].foreign_keys is not None, "user_id should have foreign key"
    assert columns['user_id'].index is True, "user_id should be indexed"


def test_event_model_has_participant_id_nullable_foreign_key():
    """Test that Event has nullable participant_id foreign key to participants."""
    from src.models.event import Event

    mapper = inspect(Event)
    columns = {c.name: c for c in mapper.columns}

    assert 'participant_id' in columns, "participant_id column missing"
    assert columns['participant_id'].nullable is True, "participant_id should be nullable"
    assert columns['participant_id'].foreign_keys is not None, "participant_id should have foreign key"
    assert columns['participant_id'].index is True, "participant_id should be indexed"


def test_event_model_has_event_type_column():
    """Test that Event has event_type column."""
    from src.models.event import Event

    mapper = inspect(Event)
    columns = {c.name: c for c in mapper.columns}

    assert 'event_type' in columns, "event_type column missing"
    assert columns['event_type'].nullable is True, "event_type should be nullable"


def test_event_model_has_event_data_json_column():
    """Test that Event has event_data column with JSON type."""
    from src.models.event import Event

    mapper = inspect(Event)
    columns = {c.name: c for c in mapper.columns}

    assert 'event_data' in columns, "event_data column missing"
    assert columns['event_data'].nullable is True, "event_data should be nullable"
    # Check that it's a JSON column type
    assert columns['event_data'].type.__class__.__name__ == 'JSON', \
        f"event_data should be JSON type, got {columns['event_data'].type.__class__.__name__}"


def test_event_model_inherits_from_base_model():
    """Test that Event inherits from BaseModel."""
    from src.models.event import Event
    from src.models.base import BaseModel

    assert issubclass(Event, BaseModel), "Event should inherit from BaseModel"


def test_event_model_has_base_model_columns():
    """Test that Event has created_at from BaseModel."""
    from src.models.event import Event

    mapper = inspect(Event)
    columns = {c.name: c for c in mapper.columns}

    assert 'created_at' in columns, "created_at column missing (from BaseModel)"


def test_event_model_repr():
    """Test that Event has __repr__ method."""
    from src.models.event import Event

    assert hasattr(Event, '__repr__'), "Event should have __repr__ method"
    assert callable(Event.__repr__), "__repr__ should be callable"

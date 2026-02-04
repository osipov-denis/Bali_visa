"""Tests for Visa model."""
import pytest
from datetime import date, datetime
from sqlalchemy import inspect


def test_visa_model_import():
    """Test that Visa model can be imported."""
    try:
        from src.models.visa import Visa
        assert Visa is not None
    except ImportError as e:
        pytest.fail(f"Failed to import Visa: {e}")


def test_visa_model_has_id_column():
    """Test that Visa has id column as primary key."""
    from src.models.visa import Visa

    mapper = inspect(Visa)
    columns = {c.name: c for c in mapper.columns}

    assert 'id' in columns, "id column missing"
    assert columns['id'].primary_key is True, "id should be primary key"
    assert columns['id'].autoincrement is True, "id should be autoincrement"


def test_visa_model_has_participant_id_foreign_key():
    """Test that Visa has participant_id foreign key to participants."""
    from src.models.visa import Visa

    mapper = inspect(Visa)
    columns = {c.name: c for c in mapper.columns}

    assert 'participant_id' in columns, "participant_id column missing"
    assert columns['participant_id'].nullable is False, "participant_id should be not nullable"
    assert columns['participant_id'].foreign_keys is not None, "participant_id should have foreign key"
    assert columns['participant_id'].index is True, "participant_id should be indexed"


def test_visa_model_has_visa_type_column():
    """Test that Visa has visa_type column."""
    from src.models.visa import Visa

    mapper = inspect(Visa)
    columns = {c.name: c for c in mapper.columns}

    assert 'visa_type' in columns, "visa_type column missing"
    assert columns['visa_type'].nullable is True, "visa_type should be nullable"


def test_visa_model_has_visa_id_column():
    """Test that Visa has visa_id column."""
    from src.models.visa import Visa

    mapper = inspect(Visa)
    columns = {c.name: c for c in mapper.columns}

    assert 'visa_id' in columns, "visa_id column missing"
    assert columns['visa_id'].nullable is True, "visa_id should be nullable"


def test_visa_model_has_application_id_column():
    """Test that Visa has application_id column."""
    from src.models.visa import Visa

    mapper = inspect(Visa)
    columns = {c.name: c for c in mapper.columns}

    assert 'application_id' in columns, "application_id column missing"
    assert columns['application_id'].nullable is True, "application_id should be nullable"


def test_visa_model_has_arrival_date_column():
    """Test that Visa has arrival_date column."""
    from src.models.visa import Visa

    mapper = inspect(Visa)
    columns = {c.name: c for c in mapper.columns}

    assert 'arrival_date' in columns, "arrival_date column missing"
    assert columns['arrival_date'].nullable is True, "arrival_date should be nullable"
    assert columns['arrival_date'].type.__class__.__name__ == 'Date', "arrival_date should be Date type"


def test_visa_model_has_expiration_date_column():
    """Test that Visa has expiration_date column."""
    from src.models.visa import Visa

    mapper = inspect(Visa)
    columns = {c.name: c for c in mapper.columns}

    assert 'expiration_date' in columns, "expiration_date column missing"
    assert columns['expiration_date'].nullable is True, "expiration_date should be nullable"
    assert columns['expiration_date'].type.__class__.__name__ == 'Date', "expiration_date should be Date type"


def test_visa_model_has_status_column():
    """Test that Visa has status column."""
    from src.models.visa import Visa

    mapper = inspect(Visa)
    columns = {c.name: c for c in mapper.columns}

    assert 'status' in columns, "status column missing"
    assert columns['status'].nullable is True, "status should be nullable"


def test_visa_model_has_is_archived_column():
    """Test that Visa has is_archived column with default False."""
    from src.models.visa import Visa

    mapper = inspect(Visa)
    columns = {c.name: c for c in mapper.columns}

    assert 'is_archived' in columns, "is_archived column missing"
    assert columns['is_archived'].nullable is False, "is_archived should be not nullable"
    # Check that default is False
    assert columns['is_archived'].default.arg is False, "is_archived default should be False"


def test_visa_model_has_last_checked_column():
    """Test that Visa has last_checked column."""
    from src.models.visa import Visa

    mapper = inspect(Visa)
    columns = {c.name: c for c in mapper.columns}

    assert 'last_checked' in columns, "last_checked column missing"
    assert columns['last_checked'].nullable is True, "last_checked should be nullable"


def test_visa_model_inherits_from_base_model():
    """Test that Visa inherits from BaseModel."""
    from src.models.visa import Visa
    from src.models.base import BaseModel

    assert issubclass(Visa, BaseModel), "Visa should inherit from BaseModel"


def test_visa_model_has_base_model_columns():
    """Test that Visa has created_at from BaseModel."""
    from src.models.visa import Visa

    mapper = inspect(Visa)
    columns = {c.name: c for c in mapper.columns}

    assert 'created_at' in columns, "created_at column missing (from BaseModel)"


def test_visa_model_repr():
    """Test that Visa has __repr__ method."""
    from src.models.visa import Visa

    assert hasattr(Visa, '__repr__'), "Visa should have __repr__ method"
    assert callable(Visa.__repr__), "__repr__ should be callable"

"""Tests for Participant model."""
import pytest
from datetime import date, datetime
from sqlalchemy import inspect


def test_participant_model_import():
    """Test that Participant model can be imported."""
    try:
        from src.models.participant import Participant
        assert Participant is not None
    except ImportError as e:
        pytest.fail(f"Failed to import Participant: {e}")


def test_participant_model_has_id_column():
    """Test that Participant has id column as primary key."""
    from src.models.participant import Participant

    mapper = inspect(Participant)
    columns = {c.name: c for c in mapper.columns}

    assert 'id' in columns, "id column missing"
    assert columns['id'].primary_key is True, "id should be primary key"
    assert columns['id'].autoincrement is True, "id should be autoincrement"


def test_participant_model_has_user_id_foreign_key():
    """Test that Participant has user_id foreign key to users."""
    from src.models.participant import Participant

    mapper = inspect(Participant)
    columns = {c.name: c for c in mapper.columns}

    assert 'user_id' in columns, "user_id column missing"
    assert columns['user_id'].nullable is False, "user_id should be not nullable"
    assert columns['user_id'].foreign_keys is not None, "user_id should have foreign key"
    assert columns['user_id'].index is True, "user_id should be indexed"


def test_participant_model_has_name_column():
    """Test that Participant has name column."""
    from src.models.participant import Participant

    mapper = inspect(Participant)
    columns = {c.name: c for c in mapper.columns}

    assert 'name' in columns, "name column missing"
    assert columns['name'].nullable is True, "name should be nullable"


def test_participant_model_has_surname_column():
    """Test that Participant has surname column."""
    from src.models.participant import Participant

    mapper = inspect(Participant)
    columns = {c.name: c for c in mapper.columns}

    assert 'surname' in columns, "surname column missing"
    assert columns['surname'].nullable is True, "surname should be nullable"


def test_participant_model_has_dob_column():
    """Test that Participant has dob (date of birth) column."""
    from src.models.participant import Participant

    mapper = inspect(Participant)
    columns = {c.name: c for c in mapper.columns}

    assert 'dob' in columns, "dob column missing"
    assert columns['dob'].nullable is True, "dob should be nullable"
    assert columns['dob'].type.__class__.__name__ == 'Date', "dob should be Date type"


def test_participant_model_has_nationality_column():
    """Test that Participant has nationality column."""
    from src.models.participant import Participant

    mapper = inspect(Participant)
    columns = {c.name: c for c in mapper.columns}

    assert 'nationality' in columns, "nationality column missing"
    assert columns['nationality'].nullable is True, "nationality should be nullable"


def test_participant_model_has_passport_number_column():
    """Test that Participant has passport_number column."""
    from src.models.participant import Participant

    mapper = inspect(Participant)
    columns = {c.name: c for c in mapper.columns}

    assert 'passport_number' in columns, "passport_number column missing"
    assert columns['passport_number'].nullable is True, "passport_number should be nullable"


def test_participant_model_has_passport_photo_url_column():
    """Test that Participant has passport_photo_url column."""
    from src.models.participant import Participant

    mapper = inspect(Participant)
    columns = {c.name: c for c in mapper.columns}

    assert 'passport_photo_url' in columns, "passport_photo_url column missing"
    assert columns['passport_photo_url'].nullable is True, "passport_photo_url should be nullable"


def test_participant_model_has_evisa_email_column():
    """Test that Participant has evisa_email column."""
    from src.models.participant import Participant

    mapper = inspect(Participant)
    columns = {c.name: c for c in mapper.columns}

    assert 'evisa_email' in columns, "evisa_email column missing"
    assert columns['evisa_email'].nullable is True, "evisa_email should be nullable"


def test_participant_model_has_evisa_password_encrypted_column():
    """Test that Participant has evisa_password_encrypted column."""
    from src.models.participant import Participant

    mapper = inspect(Participant)
    columns = {c.name: c for c in mapper.columns}

    assert 'evisa_password_encrypted' in columns, "evisa_password_encrypted column missing"
    assert columns['evisa_password_encrypted'].nullable is True, "evisa_password_encrypted should be nullable"


def test_participant_model_inherits_from_base_model():
    """Test that Participant inherits from BaseModel."""
    from src.models.participant import Participant
    from src.models.base import BaseModel

    assert issubclass(Participant, BaseModel), "Participant should inherit from BaseModel"


def test_participant_model_has_base_model_columns():
    """Test that Participant has created_at from BaseModel."""
    from src.models.participant import Participant

    mapper = inspect(Participant)
    columns = {c.name: c for c in mapper.columns}

    assert 'created_at' in columns, "created_at column missing (from BaseModel)"


def test_participant_model_repr():
    """Test that Participant has __repr__ method."""
    from src.models.participant import Participant

    assert hasattr(Participant, '__repr__'), "Participant should have __repr__ method"
    assert callable(Participant.__repr__), "__repr__ should be callable"

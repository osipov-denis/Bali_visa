"""Tests for Localization model."""
import pytest
from sqlalchemy import inspect


def test_localization_model_import():
    """Test that Localization model can be imported."""
    try:
        from src.models.localization import Localization
        assert Localization is not None
    except ImportError as e:
        pytest.fail(f"Failed to import Localization: {e}")


def test_localization_model_has_key_primary_key():
    """Test that Localization has key column as part of composite primary key."""
    from src.models.localization import Localization

    mapper = inspect(Localization)
    columns = {c.name: c for c in mapper.columns}

    assert 'key' in columns, "key column missing"
    assert columns['key'].primary_key is True, "key should be part of primary key"
    assert columns['key'].nullable is False, "key should be not nullable"


def test_localization_model_has_lang_primary_key():
    """Test that Localization has lang column as part of composite primary key."""
    from src.models.localization import Localization

    mapper = inspect(Localization)
    columns = {c.name: c for c in mapper.columns}

    assert 'lang' in columns, "lang column missing"
    assert columns['lang'].primary_key is True, "lang should be part of primary key"
    assert columns['lang'].nullable is False, "lang should be not nullable"


def test_localization_model_has_composite_primary_key():
    """Test that Localization has composite primary key on (key, lang)."""
    from src.models.localization import Localization

    mapper = inspect(Localization)

    # Check that both key and lang are primary keys
    pk_columns = [c.name for c in mapper.primary_key]
    assert 'key' in pk_columns, "key should be in primary key"
    assert 'lang' in pk_columns, "lang should be in primary key"
    assert len(pk_columns) == 2, "Localization should have composite primary key with 2 columns"


def test_localization_model_has_text_column():
    """Test that Localization has text column."""
    from src.models.localization import Localization

    mapper = inspect(Localization)
    columns = {c.name: c for c in mapper.columns}

    assert 'text' in columns, "text column missing"
    assert columns['text'].nullable is False, "text should be not nullable"
    # Check that it's a Text type
    assert columns['text'].type.__class__.__name__ == 'Text', \
        f"text should be Text type, got {columns['text'].type.__class__.__name__}"


def test_localization_model_inherits_from_base_model():
    """Test that Localization inherits from BaseModel."""
    from src.models.localization import Localization
    from src.models.base import BaseModel

    assert issubclass(Localization, BaseModel), "Localization should inherit from BaseModel"


def test_localization_model_has_base_model_columns():
    """Test that Localization has created_at and updated_at from BaseModel."""
    from src.models.localization import Localization

    mapper = inspect(Localization)
    columns = {c.name: c for c in mapper.columns}

    assert 'created_at' in columns, "created_at column missing (from BaseModel)"
    assert 'updated_at' in columns, "updated_at column missing (from BaseModel)"


def test_localization_model_repr():
    """Test that Localization has __repr__ method."""
    from src.models.localization import Localization

    assert hasattr(Localization, '__repr__'), "Localization should have __repr__ method"
    assert callable(Localization.__repr__), "__repr__ should be callable"

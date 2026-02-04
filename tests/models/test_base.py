"""Tests for Base model."""
import pytest
from datetime import datetime, timezone
from sqlalchemy import inspect
from sqlalchemy.orm import Mapped, mapped_column


def test_base_model_import():
    """Test that Base and BaseModel can be imported."""
    try:
        from src.models.base import Base, BaseModel
        assert Base is not None
        assert BaseModel is not None
    except ImportError as e:
        pytest.fail(f"Failed to import Base or BaseModel: {e}")


def test_base_model_has_created_at():
    """Test that BaseModel has created_at column."""
    from src.models.base import Base, BaseModel

    # Create a concrete model to test
    class ConcreteModel(BaseModel):
        __tablename__ = "test_concrete"
        id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    mapper = inspect(ConcreteModel)
    columns = {c.name: c for c in mapper.columns}

    assert 'created_at' in columns, "created_at column missing"
    assert columns['created_at'].type.__class__.__name__ == 'DateTime', \
        f"created_at should be DateTime, got {columns['created_at'].type.__class__.__name__}"


def test_base_model_has_updated_at():
    """Test that BaseModel has updated_at column."""
    from src.models.base import Base, BaseModel

    # Create a concrete model to test
    class ConcreteModel(BaseModel):
        __tablename__ = "test_concrete2"
        id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    mapper = inspect(ConcreteModel)
    columns = {c.name: c for c in mapper.columns}

    assert 'updated_at' in columns, "updated_at column missing"
    assert columns['updated_at'].type.__class__.__name__ == 'DateTime', \
        f"updated_at should be DateTime, got {columns['updated_at'].type.__class__.__name__}"


def test_base_model_columns_are_nullable():
    """Test that created_at and updated_at are nullable."""
    from src.models.base import Base, BaseModel

    # Create a concrete model to test
    class ConcreteModel(BaseModel):
        __tablename__ = "test_concrete3"
        id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    mapper = inspect(ConcreteModel)
    columns = {c.name: c for c in mapper.columns}

    assert columns['created_at'].nullable is True, "created_at should be nullable"
    assert columns['updated_at'].nullable is True, "updated_at should be nullable"

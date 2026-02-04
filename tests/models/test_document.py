"""Tests for Document model."""
import pytest
from datetime import datetime
from sqlalchemy import inspect


def test_document_model_import():
    """Test that Document model can be imported."""
    try:
        from src.models.document import Document
        assert Document is not None
    except ImportError as e:
        pytest.fail(f"Failed to import Document: {e}")


def test_document_model_has_id_column():
    """Test that Document has id column as primary key."""
    from src.models.document import Document

    mapper = inspect(Document)
    columns = {c.name: c for c in mapper.columns}

    assert 'id' in columns, "id column missing"
    assert columns['id'].primary_key is True, "id should be primary key"
    assert columns['id'].autoincrement is True, "id should be autoincrement"


def test_document_model_has_participant_id_foreign_key():
    """Test that Document has participant_id foreign key to participants."""
    from src.models.document import Document

    mapper = inspect(Document)
    columns = {c.name: c for c in mapper.columns}

    assert 'participant_id' in columns, "participant_id column missing"
    assert columns['participant_id'].nullable is False, "participant_id should be not nullable"
    assert columns['participant_id'].foreign_keys is not None, "participant_id should have foreign key"
    assert columns['participant_id'].index is True, "participant_id should be indexed"


def test_document_model_has_document_type_column():
    """Test that Document has document_type column."""
    from src.models.document import Document

    mapper = inspect(Document)
    columns = {c.name: c for c in mapper.columns}

    assert 'document_type' in columns, "document_type column missing"
    assert columns['document_type'].nullable is True, "document_type should be nullable"


def test_document_model_has_file_url_column():
    """Test that Document has file_url column."""
    from src.models.document import Document

    mapper = inspect(Document)
    columns = {c.name: c for c in mapper.columns}

    assert 'file_url' in columns, "file_url column missing"
    assert columns['file_url'].nullable is True, "file_url should be nullable"


def test_document_model_has_file_size_bytes_column():
    """Test that Document has file_size_bytes column."""
    from src.models.document import Document

    mapper = inspect(Document)
    columns = {c.name: c for c in mapper.columns}

    assert 'file_size_bytes' in columns, "file_size_bytes column missing"
    assert columns['file_size_bytes'].nullable is True, "file_size_bytes should be nullable"


def test_document_model_has_uploaded_at_column():
    """Test that Document has uploaded_at column with server_default."""
    from src.models.document import Document

    mapper = inspect(Document)
    columns = {c.name: c for c in mapper.columns}

    assert 'uploaded_at' in columns, "uploaded_at column missing"
    assert columns['uploaded_at'].type.__class__.__name__ == 'DateTime', \
        f"uploaded_at should be DateTime, got {columns['uploaded_at'].type.__class__.__name__}"
    # Check that it has a server_default (the text should contain 'now()')
    assert columns['uploaded_at'].server_default is not None, "uploaded_at should have server_default"


def test_document_model_inherits_from_base_model():
    """Test that Document inherits from BaseModel."""
    from src.models.document import Document
    from src.models.base import BaseModel

    assert issubclass(Document, BaseModel), "Document should inherit from BaseModel"


def test_document_model_has_base_model_columns():
    """Test that Document has created_at from BaseModel."""
    from src.models.document import Document

    mapper = inspect(Document)
    columns = {c.name: c for c in mapper.columns}

    assert 'created_at' in columns, "created_at column missing (from BaseModel)"


def test_document_model_repr():
    """Test that Document has __repr__ method."""
    from src.models.document import Document

    assert hasattr(Document, '__repr__'), "Document should have __repr__ method"
    assert callable(Document.__repr__), "__repr__ should be callable"

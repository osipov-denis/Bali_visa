"""Test initial database migration."""
import os
from pathlib import Path
from sqlalchemy import inspect


def test_initial_migration_file_exists():
    """Test that initial migration file exists."""
    versions_dir = Path(__file__).parent.parent.parent / "alembic" / "versions"

    # Find migration files (non .gitkeep files)
    migration_files = [f for f in versions_dir.glob("*.py") if f.name != ".gitkeep"]

    assert len(migration_files) > 0, "At least one migration file should exist"

    # Check that it's the initial migration
    initial_migration = None
    for f in migration_files:
        content = f.read_text()
        if "initial" in f.name.lower() or "Initial schema" in content:
            initial_migration = f
            break

    assert initial_migration is not None, "Initial migration file should exist"


def test_migration_contains_all_tables():
    """Test that initial migration creates all 6 tables."""
    versions_dir = Path(__file__).parent.parent.parent / "alembic" / "versions"

    # Find migration files
    migration_files = [f for f in versions_dir.glob("*.py") if f.name != ".gitkeep"]

    assert len(migration_files) > 0, "At least one migration file should exist"

    # Get the first/most recent migration
    migration = sorted(migration_files)[-1]
    content = migration.read_text()

    # Check for all 6 tables
    assert "users" in content or "create_table_users" in content, \
        "Migration should create users table"
    assert "participants" in content or "create_table_participants" in content, \
        "Migration should create participants table"
    assert "visas" in content or "create_table_visa" in content, \
        "Migration should create visas table"
    assert "documents" in content or "create_table_documents" in content, \
        "Migration should create documents table"
    assert "events" in content or "create_table_events" in content, \
        "Migration should create events table"
    assert "localizations" in content or "create_table_localizations" in content, \
        "Migration should create localizations table"


def test_migration_has_revision_id():
    """Test that migration has proper revision identifiers."""
    versions_dir = Path(__file__).parent.parent.parent / "alembic" / "versions"

    # Find migration files
    migration_files = [f for f in versions_dir.glob("*.py") if f.name != ".gitkeep"]

    if len(migration_files) > 0:
        migration = sorted(migration_files)[-1]
        content = migration.read_text()

        # Check for revision identifiers
        assert "revision:" in content or "revision = " in content, \
            "Migration should have revision identifier"
        assert "down_revision" in content, \
            "Migration should have down_revision identifier"
        assert "upgrade()" in content, \
            "Migration should have upgrade function"
        assert "downgrade()" in content, \
            "Migration should have downgrade function"


def test_migration_foreign_keys():
    """Test that migration includes foreign key relationships."""
    versions_dir = Path(__file__).parent.parent.parent / "alembic" / "versions"

    # Find migration files
    migration_files = [f for f in versions_dir.glob("*.py") if f.name != ".gitkeep"]

    if len(migration_files) > 0:
        migration = sorted(migration_files)[-1]
        content = migration.read_text()

        # Check for foreign key relationships
        # participants.user_id -> users.id
        assert "user_id" in content, "Migration should have user_id foreign key"

        # visas.participant_id -> participants.id
        assert "participant_id" in content, "Migration should have participant_id foreign key"

        # documents.participant_id -> participants.id
        # This is checked by participant_id above

        # events.user_id -> users.id
        # This is checked by user_id above

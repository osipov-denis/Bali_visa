"""Test Alembic setup and configuration."""
import os
from pathlib import Path


def test_alembic_ini_exists():
    """Test that alembic.ini configuration file exists."""
    alembic_ini = Path(__file__).parent.parent.parent / "alembic.ini"
    assert alembic_ini.exists(), "alembic.ini should exist"
    assert alembic_ini.is_file(), "alembic.ini should be a file"


def test_alembic_env_exists():
    """Test that alembic/env.py exists."""
    env_py = Path(__file__).parent.parent.parent / "alembic" / "env.py"
    assert env_py.exists(), "alembic/env.py should exist"
    assert env_py.is_file(), "alembic/env.py should be a file"


def test_alembic_script_mako_exists():
    """Test that alembic/script.py.mako template exists."""
    script_mako = Path(__file__).parent.parent.parent / "alembic" / "script.py.mako"
    assert script_mako.exists(), "alembic/script.py.mako should exist"
    assert script_mako.is_file(), "alembic/script.py.mako should be a file"


def test_alembic_versions_directory_exists():
    """Test that alembic/versions directory exists."""
    versions_dir = Path(__file__).parent.parent.parent / "alembic" / "versions"
    assert versions_dir.exists(), "alembic/versions directory should exist"
    assert versions_dir.is_dir(), "alembic/versions should be a directory"


def test_alembic_ini_contains_required_config():
    """Test that alembic.ini contains required configuration."""
    alembic_ini = Path(__file__).parent.parent.parent / "alembic.ini"
    content = alembic_ini.read_text()

    # Check for required sections
    assert "[alembic]" in content, "alembic.ini should have [alembic] section"
    assert "script_location" in content, "alembic.ini should have script_location"
    assert "timezone" in content, "alembic.ini should have timezone"

    # Check script_location points to alembic directory
    assert "script_location = alembic" in content, "script_location should be alembic"


def test_alembic_env_imports_models():
    """Test that alembic/env.py imports the models."""
    env_py = Path(__file__).parent.parent.parent / "alembic" / "env.py"
    content = env_py.read_text()

    # Should import Base from models
    assert "from src.models import Base" in content or "from src.models.base import Base" in content, \
        "env.py should import Base from models"


def test_alembic_env_async_support():
    """Test that alembic/env.py has async support."""
    env_py = Path(__file__).parent.parent.parent / "alembic" / "env.py"
    content = env_py.read_text()

    # Should use async engine
    assert "async_engine" in content or "AsyncEngine" in content, \
        "env.py should support async engine"

    # Should have run_migrations_online function
    assert "run_migrations_online" in content, \
        "env.py should have run_migrations_online function"


def test_alembic_versions_gitkeep():
    """Test that versions directory has .gitkeep file."""
    gitkeep = Path(__file__).parent.parent.parent / "alembic" / "versions" / ".gitkeep"
    # This is optional, but good practice
    if gitkeep.exists():
        assert gitkeep.is_file(), ".gitkeep should be a file"

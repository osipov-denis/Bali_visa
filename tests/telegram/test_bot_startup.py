"""Tests for bot startup configuration."""
import pytest
import inspect


def test_router_exports_main_menu_handler():
    """Test router includes main menu handlers."""
    from src.telegram import handlers_new

    # Check module has the handler functions
    assert hasattr(handlers_new, 'cmd_start_menu')
    assert hasattr(handlers_new, 'handle_main_menu_callback')
    assert hasattr(handlers_new, 'handle_back_to_main')

    # Verify router is exported
    from src.telegram import router
    assert router is not None


def test_handlers_new_module_has_menu_handlers():
    """Test handlers_new module has menu handlers (not old onboarding)."""
    import inspect
    from src.telegram import handlers_new

    # Get all function names
    functions = [name for name, obj in inspect.getmembers(handlers_new)
                 if inspect.isfunction(obj) and not name.startswith('_')]

    # New handlers should exist
    assert 'cmd_start_menu' in functions
    assert 'handle_main_menu_callback' in functions
    assert 'handle_back_to_main' in functions
    assert 'handle_my_visas_menu' in functions
    assert 'handle_documents_menu' in functions
    assert 'handle_group_menu' in functions
    assert 'handle_settings_menu' in functions

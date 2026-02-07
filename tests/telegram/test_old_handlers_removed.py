"""Tests to verify old onboarding handlers are removed."""
import pytest
import inspect


def test_old_onboarding_handlers_removed():
    """Test old linear onboarding handlers are removed."""
    from src.telegram import handlers_new

    # Get all function names
    functions = [name for name, obj in inspect.getmembers(handlers_new)
                 if inspect.isfunction(obj)]

    # Old handlers should NOT exist
    assert 'callback_language' not in functions, "Old callback_language handler should be removed"
    assert 'handle_passport_document' not in functions, "Old handle_passport_document handler should be removed"
    assert 'handle_passport_photo' not in functions, "Old handle_passport_photo handler should be removed"
    assert 'handle_passport_invalid' not in functions, "Old handle_passport_invalid handler should be removed"
    assert 'handle_evisa_email' not in functions, "Old handle_evisa_email handler should be removed"
    assert 'handle_evisa_password' not in functions, "Old handle_evisa_password handler should be removed"

    # Old OnboardingStates class should NOT exist
    classes = [name for name, obj in inspect.getmembers(handlers_new)
               if inspect.isclass(obj)]
    assert 'OnboardingStates' not in classes, "Old OnboardingStates class should be removed"

    # New handlers should exist
    assert 'cmd_start_menu' in functions, "New cmd_start_menu handler should exist"
    assert 'handle_main_menu_callback' in functions, "New handle_main_menu_callback handler should exist"
    assert 'handle_my_visas_menu' in functions, "New handle_my_visas_menu handler should exist"

"""Tests for menu navigation."""
import pytest
from aiogram import types
from aiogram.fsm.context import FSMContext
from unittest.mock import AsyncMock, MagicMock


@pytest.mark.asyncio
async def test_back_button_returns_to_main_menu():
    """Test back button returns to main menu."""
    callback = MagicMock()
    callback.data = "menu_back_main"
    callback.message = MagicMock()
    callback.message.edit_text = AsyncMock()
    callback.answer = AsyncMock()

    state = MagicMock()
    state.get_data = AsyncMock(return_value={'language': 'en'})

    from src.telegram.handlers_new import handle_back_to_main
    await handle_back_to_main(callback, state)

    # Verify main menu shown again
    assert callback.message.edit_text.called
    call_text = callback.message.edit_text.call_args[0][0]
    assert 'Main Menu' in call_text or 'Главное меню' in call_text

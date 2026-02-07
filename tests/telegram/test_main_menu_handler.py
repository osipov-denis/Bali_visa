"""Tests for main menu handler."""

import pytest
from aiogram import types
from aiogram.fsm.context import FSMContext
from unittest.mock import AsyncMock, MagicMock, Mock
from aiogram.types import Message, User


@pytest.fixture
def mock_message():
    """Create mock Message object."""
    message = Mock(spec=Message)
    message.from_user = Mock(spec=User)
    message.from_user.id = 12345
    message.from_user.username = "testuser"
    message.answer = AsyncMock()
    return message


@pytest.fixture
def mock_state():
    """Create mock FSMContext object."""
    state = MagicMock(spec=FSMContext)
    state.get_state = AsyncMock(return_value=None)
    state.clear = AsyncMock()
    state.get_data = AsyncMock(return_value={'language': 'en'})
    state.update_data = AsyncMock()
    state.set_state = AsyncMock()
    return state


@pytest.mark.asyncio
async def test_start_command_shows_main_menu(mock_message, mock_state):
    """Test /start shows main menu with inline keyboard."""

    # Call handler
    from src.telegram.handlers_new import cmd_start_menu
    await cmd_start_menu(mock_message, mock_state)

    # Verify state was cleared
    assert mock_state.clear.called

    # Verify user language was retrieved
    assert mock_state.get_data.called

    # Verify main menu shown
    assert mock_message.answer.called
    call_args = mock_message.answer.call_args
    assert 'reply_markup' in call_args[1]

    # Verify keyboard is InlineKeyboardMarkup
    from aiogram.types import InlineKeyboardMarkup
    keyboard = call_args[1]['reply_markup']
    assert isinstance(keyboard, InlineKeyboardMarkup)

    # Verify text contains main menu content
    text = call_args[0][0]
    assert 'Main Menu' in text or 'Главное меню' in text or 'Menu Utama' in text


@pytest.mark.asyncio
async def test_start_command_defaults_to_english(mock_message, mock_state):
    """Test /start defaults to English when no language set."""
    # Override state to return no language
    mock_state.get_data = AsyncMock(return_value={})  # No language

    # Call handler
    from src.telegram.handlers_new import cmd_start_menu
    await cmd_start_menu(mock_message, mock_state)

    # Verify main menu shown in English
    call_args = mock_message.answer.call_args
    text = call_args[0][0]
    assert 'Main Menu' in text


@pytest.mark.asyncio
async def test_start_command_clears_existing_state(mock_message, mock_state):
    """Test /start clears any existing FSM state."""
    # Override state to have existing state
    mock_state.get_state = AsyncMock(return_value='OnboardingStates:language')

    # Call handler
    from src.telegram.handlers_new import cmd_start_menu
    await cmd_start_menu(mock_message, mock_state)

    # Verify state was cleared
    assert mock_state.clear.called
    assert mock_state.clear.call_count == 1

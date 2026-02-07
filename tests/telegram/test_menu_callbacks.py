"""Tests for menu callback handlers."""

import pytest
from aiogram import types
from aiogram.fsm.context import FSMContext
from unittest.mock import AsyncMock, MagicMock, Mock
from aiogram.types import CallbackQuery, User, Message


@pytest.fixture
def mock_callback():
    """Create mock CallbackQuery object."""
    callback = Mock(spec=CallbackQuery)
    callback.from_user = Mock(spec=User)
    callback.from_user.id = 12345
    callback.message = Mock(spec=Message)
    callback.message.edit_text = AsyncMock()
    callback.answer = AsyncMock()
    return callback


@pytest.fixture
def mock_state():
    """Create mock FSMContext object."""
    state = MagicMock(spec=FSMContext)
    state.get_data = AsyncMock(return_value={'language': 'en'})
    return state


@pytest.mark.asyncio
async def test_my_visa_menu_callback(mock_callback, mock_state):
    """Test clicking My Visas button shows visa list."""
    mock_callback.data = "menu_my_visas"

    # Call handler
    from src.telegram.handlers_new import handle_main_menu_callback
    await handle_main_menu_callback(mock_callback, mock_state)

    # Verify message was edited
    assert mock_callback.message.edit_text.called

    # Verify callback was answered
    assert mock_callback.answer.called

    # Verify text contains My Visas
    call_args = mock_callback.message.edit_text.call_args
    text = call_args[0][0]
    assert 'My Visas' in text or 'Мои визы' in text or 'Visa Saya' in text

    # Verify back button is present
    keyboard = call_args[1]['reply_markup']
    assert keyboard is not None
    assert len(keyboard.inline_keyboard) == 1
    assert keyboard.inline_keyboard[0][0].callback_data == "menu_back_main"


@pytest.mark.asyncio
async def test_documents_menu_callback(mock_callback, mock_state):
    """Test clicking Documents button shows coming soon message."""
    mock_callback.data = "menu_documents"

    # Call handler
    from src.telegram.handlers_new import handle_main_menu_callback
    await handle_main_menu_callback(mock_callback, mock_state)

    # Verify message was edited
    assert mock_callback.message.edit_text.called

    # Verify text mentions v1.2
    call_args = mock_callback.message.edit_text.call_args
    text = call_args[0][0]
    assert 'v1.2' in text

    # Verify back button is present
    keyboard = call_args[1]['reply_markup']
    assert keyboard is not None
    assert len(keyboard.inline_keyboard) == 1
    assert keyboard.inline_keyboard[0][0].callback_data == "menu_back_main"


@pytest.mark.asyncio
async def test_group_menu_callback(mock_callback, mock_state):
    """Test clicking Group button shows coming soon message."""
    mock_callback.data = "menu_group"

    # Call handler
    from src.telegram.handlers_new import handle_main_menu_callback
    await handle_main_menu_callback(mock_callback, mock_state)

    # Verify message was edited
    assert mock_callback.message.edit_text.called

    # Verify text mentions v2.0
    call_args = mock_callback.message.edit_text.call_args
    text = call_args[0][0]
    assert 'v2.0' in text

    # Verify back button is present
    keyboard = call_args[1]['reply_markup']
    assert keyboard is not None
    assert len(keyboard.inline_keyboard) == 1
    assert keyboard.inline_keyboard[0][0].callback_data == "menu_back_main"


@pytest.mark.asyncio
async def test_settings_menu_callback(mock_callback, mock_state):
    """Test clicking Settings button shows settings menu."""
    mock_callback.data = "menu_settings"

    # Call handler
    from src.telegram.handlers_new import handle_main_menu_callback
    await handle_main_menu_callback(mock_callback, mock_state)

    # Verify message was edited
    assert mock_callback.message.edit_text.called

    # Verify text contains Settings
    call_args = mock_callback.message.edit_text.call_args
    text = call_args[0][0]
    assert 'Settings' in text or 'Настройки' in text or 'Pengaturan' in text

    # Verify back button is present
    keyboard = call_args[1]['reply_markup']
    assert keyboard is not None
    assert len(keyboard.inline_keyboard) == 1
    assert keyboard.inline_keyboard[0][0].callback_data == "menu_back_main"


@pytest.mark.asyncio
async def test_menu_callback_russian_language(mock_callback, mock_state):
    """Test menu callbacks work with Russian language."""
    mock_callback.data = "menu_my_visas"
    mock_state.get_data = AsyncMock(return_value={'language': 'ru'})

    # Call handler
    from src.telegram.handlers_new import handle_main_menu_callback
    await handle_main_menu_callback(mock_callback, mock_state)

    # Verify Russian text is shown
    call_args = mock_callback.message.edit_text.call_args
    text = call_args[0][0]
    assert 'Мои визы' in text


@pytest.mark.asyncio
async def test_menu_callback_indonesian_language(mock_callback, mock_state):
    """Test menu callbacks work with Indonesian language."""
    mock_callback.data = "menu_settings"
    mock_state.get_data = AsyncMock(return_value={'language': 'id'})

    # Call handler
    from src.telegram.handlers_new import handle_main_menu_callback
    await handle_main_menu_callback(mock_callback, mock_state)

    # Verify Indonesian text is shown
    call_args = mock_callback.message.edit_text.call_args
    text = call_args[0][0]
    assert 'Pengaturan' in text

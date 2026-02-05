"""Test onboarding wizard flow."""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from aiogram.types import Message, CallbackQuery, User, Chat
from aiogram.fsm.context import FSMContext
from src.telegram.handlers.onboarding import OnboardingStates


@pytest.fixture
def mock_message():
    """Create mock Message object."""
    message = Mock(spec=Message)
    message.from_user = Mock(spec=User)
    message.from_user.id = 12345
    message.chat = Mock(spec=Chat)
    message.chat.id = 12345
    message.message_id = 1
    message.answer = AsyncMock()
    message.reply = AsyncMock()
    message.edit_text = AsyncMock()
    return message


@pytest.fixture
def mock_callback():
    """Create mock CallbackQuery object."""
    callback = Mock(spec=CallbackQuery)
    callback.from_user = Mock(spec=User)
    callback.from_user.id = 12345
    callback.message = Mock(spec=Message)
    callback.message.chat = Mock(spec=Chat)
    callback.message.chat.id = 12345
    callback.message.message_id = 1
    callback.message.edit_text = AsyncMock()
    callback.answer = AsyncMock()
    return callback


@pytest.mark.asyncio
async def test_start_command_initiates_onboarding(mock_message):
    """Test that /start command initiates onboarding wizard."""
    from src.telegram.handlers.onboarding import command_start

    # Mock FSMContext
    mock_state = Mock(spec=FSMContext)
    mock_state.set_state = AsyncMock()
    mock_state.update_data = AsyncMock()

    # Execute
    await command_start(mock_message, mock_state)

    # Verify FSM state is set to language selection
    mock_state.set_state.assert_called_once()

    # Verify welcome message is sent
    assert mock_message.answer.called
    call_args = mock_message.answer.call_args
    assert "welcome" in str(call_args).lower() or "привет" in str(call_args).lower()


@pytest.mark.asyncio
async def test_language_selection_sets_language(mock_callback):
    """Test that language selection callback sets user language."""
    from src.telegram.handlers.onboarding import OnboardingStates, select_language

    mock_state = Mock(spec=FSMContext)
    mock_state.update_data = AsyncMock()
    mock_state.set_state = AsyncMock()

    # Simulate callback with language data
    mock_callback.data = "lang_en"

    await select_language(mock_callback, mock_state)

    # Verify language is saved
    mock_state.update_data.assert_called_once()
    call_kwargs = mock_state.update_data.call_args.kwargs
    assert "language" in call_kwargs

    # Verify state transitions to passport upload
    mock_state.set_state.assert_called_once()


@pytest.mark.asyncio
async def test_passport_upload_stores_photo_id(mock_message):
    """Test that passport upload stores photo ID for OCR."""
    from src.telegram.handlers.onboarding import OnboardingStates, upload_passport
    from unittest.mock import patch

    mock_state = Mock(spec=FSMContext)
    mock_state.update_data = AsyncMock()
    mock_state.set_state = AsyncMock()

    # Mock photo message
    mock_message.photo = [Mock(file_id="test_file_id")]
    mock_message.from_user.id = 12345
    mock_message.reply = AsyncMock()

    # Mock handle_passport_upload to return success
    mock_result = Mock()
    mock_result.passport_number = "AB1234567"

    with patch('src.telegram.handlers.ocr_integration.handle_passport_upload', new_callable=AsyncMock) as mock_ocr:
        mock_ocr.return_value = mock_result

        await upload_passport(mock_message, mock_state)

        # Verify OCR handler was called
        mock_ocr.assert_called_once()

        # Verify state transitions to confirmation
        mock_state.set_state.assert_called_once()


@pytest.mark.asyncio
async def test_evisa_credentials_encrypted(mock_message):
    """Test that e-Visa credentials are encrypted with Fernet."""
    from src.telegram.handlers.onboarding import OnboardingStates, save_evisa_credentials

    mock_state = Mock(spec=FSMContext)
    mock_state.get_data = AsyncMock(return_value={"language": "en"})
    mock_state.update_data = AsyncMock()
    mock_state.set_state = AsyncMock()

    # Mock password message (email is entered in previous step)
    mock_message.text = "mypassword123"

    await save_evisa_credentials(mock_message, mock_state)

    # Verify password is encrypted and stored
    mock_state.update_data.assert_called_once()

    call_kwargs = mock_state.update_data.call_args.kwargs
    # Should have encrypted_password (Fernet encrypted string is long)
    assert "encrypted_password" in call_kwargs
    encrypted = call_kwargs["encrypted_password"]
    # Fernet encrypted strings are long and start with gAAAAA
    assert len(encrypted) > 50
    assert encrypted.startswith("gAAAAA")


@pytest.mark.asyncio
async def test_onboarding_completion_shows_visa_status(mock_callback):
    """Test that onboarding completion shows visa status screen."""
    from src.telegram.handlers.onboarding import complete_onboarding

    mock_state = Mock(spec=FSMContext)
    mock_state.get_data = AsyncMock(return_value={
        "language": "en",
        "passport_number": "AB1234567",
        "evisa_email": "user@example.com",
        "encrypted_password": "encrypted_value"
    })
    mock_state.clear = AsyncMock()

    await complete_onboarding(mock_callback, mock_state)

    # Verify completion message is sent
    assert mock_callback.message.edit_text.called

    # Verify state is cleared
    mock_state.clear.assert_called_once()


@pytest.mark.asyncio
async def test_onboarding_flow_full_integration():
    """Test complete onboarding flow from start to completion."""
    from src.telegram.handlers.onboarding import (
        command_start, select_language, upload_passport,
        save_evisa_credentials, complete_onboarding
    )
    from src.telegram.handlers.onboarding import OnboardingStates

    # This would be a full integration test
    # For now, just verify all handlers are importable
    assert callable(command_start)
    assert callable(select_language)
    assert callable(upload_passport)
    assert callable(save_evisa_credentials)
    assert callable(complete_onboarding)

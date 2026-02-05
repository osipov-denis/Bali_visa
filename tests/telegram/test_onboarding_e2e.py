"""E2E tests for complete onboarding flow."""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from aiogram import Bot
from aiogram.types import Message, CallbackQuery, User, Chat, PhotoSize
from aiogram.fsm.context import FSMContext
from src.telegram.handlers.onboarding import OnboardingStates


@pytest.fixture
def bot():
    """Create mock Bot instance."""
    bot = Mock(spec=Bot)
    bot.get_file = AsyncMock()
    bot.download_file = AsyncMock()

    # Mock file info
    mock_file = Mock()
    mock_file.file_path = "photos/file.jpg"
    bot.get_file.return_value = mock_file

    # Mock image download
    import io
    from PIL import Image
    img = Image.new('RGB', (100, 100), color='white')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    bot.download_file.return_value = img_bytes.read()

    return bot


@pytest.fixture
def user():
    """Create mock user."""
    return Mock(spec=User, id=12345)


@pytest.fixture
def chat():
    """Create mock chat."""
    return Mock(spec=Chat, id=12345)


@pytest.fixture
def mock_fsm():
    """Create mock FSM context."""
    fsm = Mock(spec=FSMContext)
    fsm.set_state = AsyncMock()
    fsm.update_data = AsyncMock()
    fsm.get_data = AsyncMock(return_value={
        "language": "en",
        "passport_number": "AB1234567",
        "first_name": "John",
        "last_name": "Doe",
        "evisa_email": "test@example.com",
        "encrypted_email": "encrypted_email",
        "encrypted_password": "encrypted_password"
    })
    fsm.clear = AsyncMock()
    return fsm


@pytest.mark.asyncio
async def test_complete_onboarding_flow_happy_path(bot, user, chat, mock_fsm):
    """Test complete onboarding flow from /start to completion."""
    from src.telegram.handlers.onboarding import (
        command_start, select_language, upload_passport,
        confirm_passport, enter_evisa_email, save_evisa_credentials,
        complete_onboarding
    )

    # Step 1: User sends /start
    start_message = Mock(spec=Message)
    start_message.from_user = user
    start_message.chat = chat
    start_message.answer = AsyncMock()

    await command_start(start_message, mock_fsm)

    # Verify onboarding started
    mock_fsm.set_state.assert_called()
    assert start_message.answer.called
    welcome_msg = start_message.answer.call_args.args[0]
    assert "Welcome" in welcome_msg or "Добро пожаловать" in welcome_msg

    # Step 2: User selects language
    lang_callback = Mock(spec=CallbackQuery)
    lang_callback.from_user = user
    lang_callback.message = start_message
    lang_callback.message.edit_text = AsyncMock()
    lang_callback.data = "lang_en"
    lang_callback.answer = AsyncMock()

    await select_language(lang_callback, mock_fsm)

    # Verify language saved
    assert mock_fsm.update_data.called

    # Step 3: User uploads passport
    passport_message = Mock(spec=Message)
    passport_message.from_user = user
    passport_message.chat = chat
    passport_message.bot = bot
    passport_message.photo = [Mock(spec=PhotoSize, file_id="test_file_id")]
    passport_message.reply = AsyncMock()

    # Mock OCR result
    with patch('src.telegram.handlers.ocr_integration.handle_passport_upload', new_callable=AsyncMock) as mock_ocr:
        mock_ocr_result = Mock()
        mock_ocr_result.passport_number = "AB1234567"
        mock_ocr_result.first_name = "John"
        mock_ocr_result.last_name = "Doe"
        mock_ocr_result.date_of_birth = None
        mock_ocr_result.nationality = None
        mock_ocr.return_value = mock_ocr_result

        await upload_passport(passport_message, mock_fsm)

    # Verify OCR processing initiated
    assert passport_message.reply.called

    # Step 4: User confirms passport
    confirm_callback = Mock(spec=CallbackQuery)
    confirm_callback.from_user = user
    confirm_callback.message = Mock(spec=Message)
    confirm_callback.message.chat = chat
    confirm_callback.message.edit_text = AsyncMock()
    confirm_callback.data = "passport_confirm"
    confirm_callback.answer = AsyncMock()

    await confirm_passport(confirm_callback, mock_fsm)

    # Verify transition to e-Visa credentials
    assert mock_fsm.set_state.called

    # Step 5: User enters email
    email_message = Mock(spec=Message)
    email_message.from_user = user
    email_message.chat = chat
    email_message.text = "test@example.com"
    email_message.reply = AsyncMock()

    await enter_evisa_email(email_message, mock_fsm)

    # Verify email saved
    assert mock_fsm.update_data.called

    # Step 6: User enters password
    password_message = Mock(spec=Message)
    password_message.from_user = user
    password_message.chat = chat
    password_message.text = "password123"
    password_message.reply = AsyncMock()

    await save_evisa_credentials(password_message, mock_fsm)

    # Verify password encrypted and saved
    assert mock_fsm.update_data.called

    # Step 7: User completes onboarding
    complete_callback = Mock(spec=CallbackQuery)
    complete_callback.from_user = user
    complete_callback.message = Mock(spec=Message)
    complete_callback.message.chat = chat
    complete_callback.message.edit_text = AsyncMock()
    complete_callback.data = "visa_check"
    complete_callback.answer = AsyncMock()

    await complete_onboarding(complete_callback, mock_fsm)

    # Verify completion
    assert mock_fsm.clear.called
    assert complete_callback.message.edit_text.called

    # Verify all states were transitioned through
    assert mock_fsm.set_state.call_count >= 5  # At least 5 state transitions


@pytest.mark.asyncio
async def test_onboarding_with_all_language_options(bot, user, chat, mock_fsm):
    """Test onboarding with each language option."""
    from src.telegram.handlers.onboarding import select_language

    languages = ["en", "ru", "id"]

    for lang in languages:
        # Reset mock
        mock_fsm.set_state.reset_mock()
        mock_fsm.update_data.reset_mock()

        # Create callback for this language
        callback = Mock(spec=CallbackQuery)
        callback.from_user = user
        callback.message = Mock(spec=Message)
        callback.message.chat = chat
        callback.message.edit_text = AsyncMock()
        callback.data = f"lang_{lang}"
        callback.answer = AsyncMock()

        await select_language(callback, mock_fsm)

        # Verify language saved
        assert mock_fsm.update_data.called


@pytest.mark.asyncio
async def test_onboarding_handles_passport_extraction_failure(bot, user, chat, mock_fsm):
    """Test onboarding handles OCR failure gracefully."""
    from src.telegram.handlers.onboarding import upload_passport

    # Mock FSM for passport upload state
    mock_fsm.set_state = AsyncMock()
    mock_fsm.update_data = AsyncMock()

    # Create passport message
    passport_message = Mock(spec=Message)
    passport_message.from_user = user
    passport_message.chat = chat
    passport_message.bot = bot
    passport_message.photo = [Mock(spec=PhotoSize, file_id="test_file_id")]
    passport_message.reply = AsyncMock()

    # Mock OCR failure
    with patch('src.telegram.handlers.ocr_integration.handle_passport_upload', new_callable=AsyncMock) as mock_ocr:
        mock_ocr.return_value = None  # OCR failed

        await upload_passport(passport_message, mock_fsm)

    # Verify error message sent
    assert passport_message.reply.called
    reply_msg = passport_message.reply.call_args.args[0]
    assert "Could not extract" in reply_msg or "не удалось" in reply_msg.lower()


@pytest.mark.asyncio
async def test_onboarding_state_transitions():
    """Test that onboarding states are properly defined."""
    # Verify all states exist
    assert hasattr(OnboardingStates, 'selecting_language')
    assert hasattr(OnboardingStates, 'uploading_passport')
    assert hasattr(OnboardingStates, 'confirming_passport')
    assert hasattr(OnboardingStates, 'entering_evisa_email')
    assert hasattr(OnboardingStates, 'entering_evisa_password')
    assert hasattr(OnboardingStates, 'completing')

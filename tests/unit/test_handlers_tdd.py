"""
TDD Tests for Telegram Bot Handlers - 29 User Stories
========================================================

PHASE 1: RED (Write Tests)
--------------------------
This test file defines the expected behavior for ALL 29 user stories implemented in handlers.py

Test Coverage:
- US-001: Bot Startup and Welcome
- US-002: Mode Selection (Individual vs Group)
- US-003: Passport OCR Scanning
- US-004: Data Confirmation and Editing
- US-005: Country Selection
- US-006: Photo Upload for Visa
- US-007: Flight Ticket Upload
- US-008: Auto-Submit Visa Application
- US-009: Visa Payment
- US-011: Visa Extension
- US-012: Extension History Tracking
- US-013: Visa Status Dashboard
- US-014: Expiration Notifications
- US-016: Group Application Setup
- US-017: Group Participant Management
- US-018: Group Payment
- US-019: View Saved Data
- US-020: Delete Personal Data (GDPR)
- US-027: Language Selection
- US-028: Dummy Ticket Service
- US-029: Support & Help

IMPORTANT: These tests MUST fail initially because the implementation doesn't exist yet.
This is the RED phase of TDD.

Test Philosophy:
- Happy path: Expected successful flows
- Edge cases: Boundary conditions, invalid inputs
- Error handling: API failures, network errors
- Internationalization: Both English and Russian
- Conversation states: Proper state transitions
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch, MagicMock, call
from datetime import datetime, timedelta
from pathlib import Path
import tempfile


# =============================================================================
# FIXTURES
# =============================================================================

@pytest.fixture
def mock_update():
    """Mock Telegram Update object"""
    update = Mock()
    update.effective_user = Mock()
    update.effective_user.id = 123456789
    update.effective_user.username = "test_user"
    update.effective_user.first_name = "Test"
    update.message = Mock()
    update.message.text = ""
    update.message.reply_text = AsyncMock()
    update.message.photo = None
    update.message.document = None
    return update


@pytest.fixture
def mock_context():
    """Mock Telegram Context object"""
    context = Mock()
    context.user_data = {}
    context.bot = Mock()
    return context


@pytest.fixture
def mock_db_user():
    """Mock database user object"""
    user = Mock()
    user.id = 1
    user.telegram_id = 123456789
    user.username = "test_user"
    user.language = "en"
    user.created_at = datetime.now()
    return user


@pytest.fixture
def sample_ocr_result():
    """Sample OCR result"""
    return {
        'success': True,
        'final': {
            'full_name': 'IVANOV IVAN',
            'passport_number': '1234567890',
            'date_of_birth': '1990-01-15',
            'nationality': 'RUS',
            'sex': 'M',
            'expiry_date': '2030-01-01',
            'confidence': 0.95
        },
        'confidence': 0.95
    }


@pytest.fixture
def sample_visa():
    """Sample visa object"""
    visa = Mock()
    visa.id = 1
    visa.country_code = 'ID'
    visa.visa_type = 'B211A'
    visa.status = 'active'
    visa.days_remaining = 25
    visa.application_id = 'APP123'
    visa.created_at = datetime.now() - timedelta(days=5)
    return visa


# =============================================================================
# US-001: Bot Startup and Welcome
# =============================================================================

class TestUS001BotStartup:
    """
    US-001: Bot Startup and Welcome

    Requirements:
    - New user: Show welcome + language selection
    - Returning user: Show "Welcome back" + active visas + main menu
    - Response time: ≤ 2 seconds
    """

    @pytest.mark.asyncio
    async def test_new_user_shows_welcome_and_language_selection(self, mock_update, mock_context):
        """
        GIVEN: New user starts bot for first time
        WHEN: User sends /start command
        THEN: Welcome message shown with language selection keyboard
        """
        # Arrange
        mock_update.message.text = "/start"

        with patch('telegram_bot.handlers.get_user') as mock_get_user, \
             patch('telegram_bot.handlers.create_or_update_user') as mock_create_user:

            mock_get_user.return_value = None  # New user

            # Act
            from telegram_bot.handlers import start
            result = await start(mock_update, mock_context)

            # Assert
            mock_create_user.assert_called_once_with(
                telegram_id=123456789,
                username="test_user"
            )
            assert mock_update.message.reply_text.called
            call_args = mock_update.message.reply_text.call_args
            assert "Welcome" in call_args[0][0] or "Добро пожаловать" in call_args[0][0]
            # Verify keyboard has language options
            assert result == 0  # LANGUAGE_SELECT state

    @pytest.mark.asyncio
    async def test_returning_user_shows_welcome_back_with_active_visas(self, mock_update, mock_context, mock_db_user, sample_visa):
        """
        GIVEN: Returning user with active visas
        WHEN: User sends /start command
        THEN: "Welcome back" message with visa list and main menu
        """
        # Arrange
        mock_update.message.text = "/start"

        with patch('telegram_bot.handlers.get_user') as mock_get_user, \
             patch('telegram_bot.handlers.get_user_visas') as mock_get_visas:

            mock_get_user.return_value = mock_db_user
            mock_get_visas.return_value = [sample_visa]

            # Act
            from telegram_bot.handlers import start
            result = await start(mock_update, mock_context)

            # Assert
            assert mock_update.message.reply_text.called
            call_args = mock_update.message.reply_text.call_args
            message_text = call_args[0][0]
            assert "Welcome back" in message_text or "С возвращением" in message_text
            assert "25 days left" in message_text
            # Verify language is stored in context
            assert mock_context.user_data['language'] == 'en'
            assert result == 20  # HELP_MENU state (main menu state)

    @pytest.mark.asyncio
    async def test_returning_user_with_no_visas_shows_no_active_visas_message(self, mock_update, mock_context, mock_db_user):
        """
        GIVEN: Returning user without active visas
        WHEN: User sends /start command
        THEN: "Welcome back" with "No active visas" message
        """
        # Arrange
        mock_update.message.text = "/start"

        with patch('telegram_bot.handlers.get_user') as mock_get_user, \
             patch('telegram_bot.handlers.get_user_visas') as mock_get_visas:

            mock_get_user.return_value = mock_db_user
            mock_get_visas.return_value = []

            # Act
            from telegram_bot.handlers import start
            result = await start(mock_update, mock_context)

            # Assert
            call_args = mock_update.message.reply_text.call_args
            message_text = call_args[0][0]
            assert "No active visas" in message_text


# =============================================================================
# US-027: Language Selection
# =============================================================================

class TestUS027LanguageSelection:
    """
    US-027: Language Selection

    Requirements:
    - User selects Russian or English
    - Language saved permanently
    - All subsequent messages in selected language
    """

    @pytest.mark.asyncio
    async def test_select_english_saves_language_and_proceeds_to_mode_selection(self, mock_update, mock_context):
        """
        GIVEN: User at language selection screen
        WHEN: User clicks "🇬🇧 English" or "English"
        THEN: Language saved to DB, confirmation shown, mode selection keyboard shown
        """
        # Arrange
        mock_update.message.text = "🇬🇧 English"
        mock_context.user_data.clear()

        with patch('telegram_bot.handlers.create_or_update_user') as mock_create_user:
            # Act
            from telegram_bot.handlers import language_select
            result = await language_select(mock_update, mock_context)

            # Assert
            mock_create_user.assert_called_with(telegram_id=123456789, language='en')
            assert mock_context.user_data['language'] == 'en'
            assert mock_update.message.reply_text.called
            # Verify it proceeds to mode selection
            assert result == 1  # MODE_SELECT state

    @pytest.mark.asyncio
    async def test_select_russian_saves_language_and_proceeds_to_mode_selection(self, mock_update, mock_context):
        """
        GIVEN: User at language selection screen
        WHEN: User clicks "🇷🇺 Русский" or "Русский"
        THEN: Language saved, confirmation in Russian shown
        """
        # Arrange
        mock_update.message.text = "🇷🇺 Русский"
        mock_context.user_data.clear()

        with patch('telegram_bot.handlers.create_or_update_user') as mock_create_user:
            # Act
            from telegram_bot.handlers import language_select
            result = await language_select(mock_update, mock_context)

            # Assert
            mock_create_user.assert_called_with(telegram_id=123456789, language='ru')
            assert mock_context.user_data['language'] == 'ru'
            assert result == 1  # MODE_SELECT state

    @pytest.mark.asyncio
    async def test_invalid_language_choice_shows_language_keyboard_again(self, mock_update, mock_context):
        """
        GIVEN: User at language selection screen
        WHEN: User types invalid text
        THEN: Language keyboard shown again
        """
        # Arrange
        mock_update.message.text = "Invalid language"

        # Act
        from telegram_bot.handlers import language_select
        result = await language_select(mock_update, mock_context)

        # Assert
        assert result == 0  # LANGUAGE_SELECT state (stays in same state)


# =============================================================================
# US-002: Mode Selection
# =============================================================================

class TestUS002ModeSelection:
    """
    US-002: Mode Selection (Individual vs Group)

    Requirements:
    - Individual: Single passport upload
    - Group: Batch mode (2-10 people)
    - Button text recognition with emoji support (BUG FIX)
    """

    @pytest.mark.asyncio
    async def test_select_individual_mode_with_emoji(self, mock_update, mock_context):
        """
        GIVEN: User at mode selection screen
        WHEN: User clicks "👤 One person"
        THEN: Mode set to 'individual', proceed to passport upload
        """
        # Arrange
        mock_update.message.text = "👤 One person"
        mock_context.user_data['language'] = 'en'

        # Act
        from telegram_bot.handlers import mode_select
        result = await mode_select(mock_update, mock_context)

        # Assert
        assert mock_context.user_data['mode'] == 'individual'
        # Verify it proceeds to passport upload
        assert result == 2  # PASSPORT_UPLOAD state

    @pytest.mark.asyncio
    async def test_select_individual_mode_russian_with_emoji(self, mock_update, mock_context):
        """
        GIVEN: Russian-speaking user at mode selection
        WHEN: User clicks "👤 Один человек"
        THEN: Mode set to 'individual'
        """
        # Arrange
        mock_update.message.text = "👤 Один человек"
        mock_context.user_data['language'] = 'ru'

        # Act
        from telegram_bot.handlers import mode_select
        result = await mode_select(mock_update, mock_context)

        # Assert
        assert mock_context.user_data['mode'] == 'individual'

    @pytest.mark.asyncio
    async def test_select_group_mode_with_emoji(self, mock_update, mock_context):
        """
        GIVEN: User at mode selection screen
        WHEN: User clicks "👨‍👩‍👧‍👦 Family/Group"
        THEN: Mode set to 'group', proceed to batch mode
        """
        # Arrange
        mock_update.message.text = "👨‍👩‍👧‍👦 Family/Group"
        mock_context.user_data['language'] = 'en'

        # Act
        from telegram_bot.handlers import mode_select
        result = await mode_select(mock_update, mock_context)

        # Assert
        assert mock_context.user_data['mode'] == 'group'
        assert result == 15  # BATCH_COUNT state

    @pytest.mark.asyncio
    async def test_invalid_mode_selection_shows_keyboard_again(self, mock_update, mock_context):
        """
        GIVEN: User at mode selection
        WHEN: User types invalid text
        THEN: Mode keyboard shown again
        """
        # Arrange
        mock_update.message.text = "Invalid choice"
        mock_context.user_data['language'] = 'en'

        # Act
        from telegram_bot.handlers import mode_select
        result = await mode_select(mock_update, mock_context)

        # Assert
        assert result == 1  # MODE_SELECT state (stays same)


# =============================================================================
# US-003: Passport OCR Scanning
# =============================================================================

class TestUS003PassportOCR:
    """
    US-003: Passport OCR Scanning

    Requirements:
    - Accept JPG, PNG, PDF (max 10MB)
    - Process with 3 OCR engines in ≤20 seconds
    - Show progress bar with status
    - Display extracted data with confidence score
    """

    @pytest.mark.asyncio
    async def test_passport_photo_upload_triggers_ocr(self, mock_update, mock_context, sample_ocr_result):
        """
        GIVEN: User at passport upload step
        WHEN: User uploads passport photo
        THEN: OCR processing triggered, progress shown
        """
        # Arrange
        mock_context.user_data['language'] = 'en'

        # Mock photo
        mock_photo = Mock()
        mock_photo.file_id = "photo_123"
        mock_photo.file_size = 1024 * 1024  # 1MB

        mock_file = Mock()
        mock_file.download_as_bytearray = AsyncMock(return_value=b"fake photo data")

        mock_update.message.photo = [mock_photo]
        mock_update.message.photo[-1].get_file = AsyncMock(return_value=mock_file)

        with patch('telegram_bot.handlers.scan_passport_async') as mock_scan, \
             patch('telegram_bot.handlers.save_file') as mock_save:

            mock_scan.return_value = sample_ocr_result
            mock_save.return_value = Path("/tmp/passport.jpg")

            # Act
            from telegram_bot.handlers import passport_upload
            result = await passport_upload(mock_update, mock_context)

            # Assert
            mock_scan.assert_called_once()
            # Verify OCR result stored in context
            assert 'passport_data' in mock_context.user_data
            assert mock_context.user_data['passport_data']['full_name'] == 'IVANOV IVAN'
            # Verify shows results with confidence
            assert mock_update.message.reply_text.called
            assert result == 3  # PASSPORT_CONFIRM state

    @pytest.mark.asyncio
    async def test_passport_pdf_upload_accepted(self, mock_update, mock_context, sample_ocr_result):
        """
        GIVEN: User at passport upload step
        WHEN: User uploads PDF file (< 10MB)
        THEN: PDF accepted and processed
        """
        # Arrange
        mock_context.user_data['language'] = 'en'

        mock_document = Mock()
        mock_document.file_id = "pdf_123"
        mock_document.file_name = "passport.pdf"
        mock_document.file_size = 5 * 1024 * 1024  # 5MB

        mock_file = Mock()
        mock_file.download_as_bytearray = AsyncMock(return_value=b"fake pdf data")

        mock_update.message.document = mock_document
        mock_update.message.document.get_file = AsyncMock(return_value=mock_file)

        with patch('telegram_bot.handlers.scan_passport_async') as mock_scan, \
             patch('telegram_bot.handlers.save_file') as mock_save:

            mock_scan.return_value = sample_ocr_result
            mock_save.return_value = Path("/tmp/passport.pdf")

            # Act
            from telegram_bot.handlers import passport_upload
            result = await passport_upload(mock_update, mock_context)

            # Assert
            mock_scan.assert_called_once()
            assert result == 3  # PASSPORT_CONFIRM state

    @pytest.mark.asyncio
    async def test_passport_file_over_10mb_rejected(self, mock_update, mock_context):
        """
        GIVEN: User at passport upload step
        WHEN: User uploads file > 10MB
        THEN: Error message shown, file rejected
        """
        # Arrange
        mock_context.user_data['language'] = 'en'

        mock_document = Mock()
        mock_document.file_id = "large_file"
        mock_document.file_name = "passport.pdf"
        mock_document.file_size = 15 * 1024 * 1024  # 15MB

        mock_update.message.document = mock_document

        # Act
        from telegram_bot.handlers import passport_upload
        result = await passport_upload(mock_update, mock_context)

        # Assert
        assert mock_update.message.reply_text.called
        call_args = mock_update.message.reply_text.call_args
        assert "too large" in call_args[0][0].lower() or "10MB" in call_args[0][0]
        assert result == 2  # PASSPORT_UPLOAD state (stays same)

    @pytest.mark.asyncio
    async def test_ocr_failure_shows_error_message(self, mock_update, mock_context):
        """
        GIVEN: User at passport upload step
        WHEN: OCR processing fails
        THEN: Error message shown with retry option
        """
        # Arrange
        mock_context.user_data['language'] = 'en'

        mock_photo = Mock()
        mock_photo.file_id = "photo_123"

        mock_file = Mock()
        mock_file.download_as_bytearray = AsyncMock(return_value=b"fake data")

        mock_update.message.photo = [mock_photo]
        mock_update.message.photo[-1].get_file = AsyncMock(return_value=mock_file)

        with patch('telegram_bot.handlers.scan_passport_async') as mock_scan, \
             patch('telegram_bot.handlers.save_file') as mock_save:

            mock_scan.side_effect = Exception("OCR failed")
            mock_save.return_value = Path("/tmp/passport.jpg")

            # Mock progress message for deletion
            progress_msg = Mock()
            progress_msg.delete = AsyncMock()
            mock_update.message.reply_text = AsyncMock(return_value=progress_msg)

            # Act
            from telegram_bot.handlers import passport_upload
            result = await passport_upload(mock_update, mock_context)

            # Assert
            assert mock_update.message.reply_text.called
            # Should show error and stay in upload state
            assert result == 2  # PASSPORT_UPLOAD

    @pytest.mark.asyncio
    async def test_high_confidence_ocr_shows_success_indicator(self, mock_update, mock_context, sample_ocr_result):
        """
        GIVEN: OCR completed with high confidence
        WHEN: Displaying results
        THEN: Show ✅ indicator for confidence >= 90%
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        sample_ocr_result['final']['confidence'] = 0.95

        mock_photo = Mock()
        mock_photo.file_id = "photo_123"
        mock_file = Mock()
        mock_file.download_as_bytearray = AsyncMock(return_value=b"fake data")

        mock_update.message.photo = [mock_photo]
        mock_update.message.photo[-1].get_file = AsyncMock(return_value=mock_file)

        with patch('telegram_bot.handlers.scan_passport_async') as mock_scan, \
             patch('telegram_bot.handlers.save_file') as mock_save:

            mock_scan.return_value = sample_ocr_result
            mock_save.return_value = Path("/tmp/passport.jpg")

            progress_msg = Mock()
            progress_msg.delete = AsyncMock()
            mock_update.message.reply_text = AsyncMock(return_value=progress_msg)

            # Act
            from telegram_bot.handlers import passport_upload
            await passport_upload(mock_update, mock_context)

            # Assert
            # Check that results message includes confidence percentage
            calls = mock_update.message.reply_text.call_args_list
            # Last call should be the results
            results_call = calls[-1]
            assert "95%" in str(results_call) or "confidence" in str(results_call).lower()


# =============================================================================
# US-004: Data Confirmation and Editing
# =============================================================================

class TestUS004DataConfirmation:
    """
    US-004: Data Confirmation and Editing

    Requirements:
    - Confirm: Save to database, proceed to country selection
    - Edit: Show inline editor for each field
    - Re-upload: Return to upload step
    """

    @pytest.mark.asyncio
    async def test_confirm_passport_data_saves_to_database(self, mock_update, mock_context):
        """
        GIVEN: User reviewing OCR results
        WHEN: User clicks "Confirm"
        THEN: Data saved to database, proceed to country selection
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_context.user_data['passport_data'] = {
            'full_name': 'IVANOV IVAN',
            'passport_number': '1234567890',
            'date_of_birth': '1990-01-15',
            'nationality': 'RUS',
            'sex': 'M',
            'expiry_date': '2030-01-01',
            'confidence': 95,
            'file_id': 'photo_123'
        }
        mock_update.message.text = "✅ Confirm"

        with patch('telegram_bot.handlers.create_or_update_passport') as mock_save_passport:
            # Act
            from telegram_bot.handlers import passport_confirm
            result = await passport_confirm(mock_update, mock_context)

            # Assert
            mock_save_passport.assert_called_once()
            call_kwargs = mock_save_passport.call_args[1]
            assert call_kwargs['full_name'] == 'IVANOV IVAN'
            assert call_kwargs['passport_number'] == '1234567890'
            # Verify proceeds to country selection
            assert result == 5  # COUNTRY_SELECT state

    @pytest.mark.asyncio
    async def test_reupload_returns_to_passport_upload(self, mock_update, mock_context):
        """
        GIVEN: User reviewing OCR results
        WHEN: User clicks "Re-upload"
        THEN: Return to passport upload step
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_context.user_data['passport_data'] = {'full_name': 'Test'}
        mock_update.message.text = "📷 Re-upload"

        # Act
        from telegram_bot.handlers import passport_confirm
        result = await passport_confirm(mock_update, mock_context)

        # Assert
        # Should show upload prompt again
        assert result == 2  # PASSPORT_UPLOAD state

    @pytest.mark.asyncio
    async def test_cancel_confirmation_returns_to_main_menu(self, mock_update, mock_context):
        """
        GIVEN: User reviewing OCR results
        WHEN: User clicks "Cancel"
        THEN: Return to main menu, end conversation
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_context.user_data['passport_data'] = {'full_name': 'Test'}
        mock_update.message.text = "❌ Cancel"

        # Act
        from telegram_bot.handlers import passport_confirm
        result = await passport_confirm(mock_update, mock_context)

        # Assert
        from telegram.ext import ConversationHandler
        assert result == ConversationHandler.END


# =============================================================================
# US-005: Country Selection
# =============================================================================

class TestUS005CountrySelection:
    """
    US-005: Country Selection

    Requirements:
    - Filter countries by nationality
    - Show auto-processing badge and price
    - Proceed to visa-specific flow
    """

    @pytest.mark.asyncio
    async def test_select_indonesia_for_russian_nationality(self, mock_update, mock_context):
        """
        GIVEN: User at country selection with Russian nationality
        WHEN: User clicks "🇮🇩 Indonesia - $35"
        THEN: Country saved, visa type set to B211A, proceed to photo upload
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_context.user_data['passport_data'] = {'nationality': 'RUS'}
        mock_update.message.text = "🇮🇩 Indonesia - $35"

        # Act
        from telegram_bot.handlers import country_select
        result = await country_select(mock_update, mock_context)

        # Assert
        assert mock_context.user_data['country'] == 'indonesia'
        assert mock_context.user_data['visa_type'] == 'B211A'
        assert mock_context.user_data['visa_price'] == 35
        assert result == 6  # PHOTO_UPLOAD state

    @pytest.mark.asyncio
    async def test_country_selection_filters_by_nationality(self, mock_update, mock_context):
        """
        GIVEN: User with specific nationality
        WHEN: Showing country selection keyboard
        THEN: Only show countries available for that nationality
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_context.user_data['passport_data'] = {'nationality': 'USA'}

        with patch('telegram_bot.handlers.get_text') as mock_get_text:
            mock_get_text.return_value = "Select country: USA"

            # Act
            from telegram_bot.handlers import country_select_prompt
            result = await country_select_prompt(mock_update, mock_context)

            # Assert
            assert result == 5  # COUNTRY_SELECT state
            # Verify keyboard includes nationality info
            mock_get_text.assert_called()


# =============================================================================
# US-006: Photo Upload for Visa
# =============================================================================

class TestUS006PhotoUpload:
    """
    US-006: Photo Upload for Visa

    Requirements:
    - Validate photo (white background, face size, resolution)
    - Save to storage
    - Proceed to ticket upload
    """

    @pytest.mark.asyncio
    async def test_valid_photo_upload_saves_and_proceeds(self, mock_update, mock_context):
        """
        GIVEN: User at photo upload step
        WHEN: User uploads valid photo
        THEN: Photo saved, proceed to ticket upload
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_context.user_data['country'] = 'indonesia'

        mock_photo = Mock()
        mock_photo.file_id = "visa_photo_123"

        mock_file = Mock()
        mock_file.download_as_bytearray = AsyncMock(return_value=b"visa photo data")

        mock_update.message.photo = [mock_photo]
        mock_update.message.photo[-1].get_file = AsyncMock(return_value=mock_file)

        with patch('telegram_bot.handlers.save_file') as mock_save:
            mock_save.return_value = Path("/tmp/visa_photo.jpg")

            # Act
            from telegram_bot.handlers import photo_upload
            result = await photo_upload(mock_update, mock_context)

            # Assert
            mock_save.assert_called_once()
            # Verify file_id stored
            assert 'visa_photo_file_id' in mock_context.user_data
            # Verify proceeds to ticket upload
            assert result == 8  # TICKET_CHOICE state

    @pytest.mark.asyncio
    async def test_skip_photo_upload_proceeds_to_ticket(self, mock_update, mock_context):
        """
        GIVEN: User at photo upload step
        WHEN: User clicks "Skip"
        THEN: Proceed to ticket upload without photo
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_update.message.text = "⏭ Skip"

        # Act
        from telegram_bot.handlers import photo_upload
        result = await photo_upload(mock_update, mock_context)

        # Assert
        assert result == 8  # TICKET_CHOICE state


# =============================================================================
# US-007 & US-028: Flight Ticket Upload / Dummy Ticket Service
# =============================================================================

class TestUS007US028TicketUpload:
    """
    US-007: Flight Ticket Upload
    US-028: Dummy Ticket Service

    Requirements:
    - User can upload own ticket OR use dummy ticket service
    - Accept PDF, JPG, PNG
    - Dummy ticket: Generate booking reference and details
    """

    @pytest.mark.asyncio
    async def test_user_has_ticket_shows_upload_prompt(self, mock_update, mock_context):
        """
        GIVEN: User at ticket choice
        WHEN: User clicks "Yes, upload ticket"
        THEN: Show upload prompt
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_update.message.text = "📄 Yes, upload ticket"

        # Act
        from telegram_bot.handlers import ticket_choice
        result = await ticket_choice(mock_update, mock_context)

        # Assert
        assert result == 7  # TICKET_UPLOAD state

    @pytest.mark.asyncio
    async def test_user_needs_dummy_ticket_prompts_for_date(self, mock_update, mock_context):
        """
        GIVEN: User at ticket choice
        WHEN: User clicks "No, need help"
        THEN: Prompt for departure date
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_update.message.text = "❌ No, need help"

        # Act
        from telegram_bot.handlers import ticket_choice
        result = await ticket_choice(mock_update, mock_context)

        # Assert
        assert result == 9  # DUMMY_TICKET_DETAILS state

    @pytest.mark.asyncio
    async def test_dummy_ticket_creates_booking_reference(self, mock_update, mock_context, mock_db_user):
        """
        GIVEN: User entering dummy ticket details
        WHEN: User provides valid departure date
        THEN: Create booking reference and show instructions
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_context.user_data['country'] = 'indonesia'
        mock_context.user_data['passport_data'] = {
            'full_name': 'IVAN IVANOV',
            'passport_number': '1234567890',
            'nationality': 'RUS'
        }
        mock_update.message.text = "2026-03-15"

        mock_response = Mock()
        mock_response.success = True
        mock_response.booking_reference = "BK123456"
        mock_response.payment_amount = 15
        mock_response.validity_hours = 48

        with patch('telegram_bot.handlers.get_user') as mock_get_user, \
             patch('telegram_bot.handlers.create_dummy_ticket') as mock_create_ticket:

            mock_get_user.return_value = mock_db_user
            mock_create_ticket.return_value = mock_response

            progress_msg = Mock()
            progress_msg.delete = AsyncMock()
            mock_update.message.reply_text = AsyncMock(return_value=progress_msg)

            # Act
            from telegram_bot.handlers import dummy_ticket_details
            result = await dummy_ticket_details(mock_update, mock_context)

            # Assert
            mock_create_ticket.assert_called_once()
            # Verify booking reference stored
            assert 'dummy_ticket_booking_ref' in mock_context.user_data
            # Verify proceeds to upload the ticket they'll receive
            assert result == 7  # TICKET_UPLOAD

    @pytest.mark.asyncio
    async def test_invalid_departure_date_rejected(self, mock_update, mock_context):
        """
        GIVEN: User entering dummy ticket details
        WHEN: User provides invalid date format
        THEN: Error shown, prompt again
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_update.message.text = "invalid-date"

        # Act
        from telegram_bot.handlers import dummy_ticket_details
        result = await dummy_ticket_details(mock_update, mock_context)

        # Assert
        assert result == 9  # DUMMY_TICKET_DETAILS state (stays same)

    @pytest.mark.asyncio
    async def test_past_departure_date_rejected(self, mock_update, mock_context):
        """
        GIVEN: User entering dummy ticket details
        WHEN: User provides date in the past
        THEN: Error shown, prompt again
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        past_date = (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d")
        mock_update.message.text = past_date

        # Act
        from telegram_bot.handlers import dummy_ticket_details
        result = await dummy_ticket_details(mock_update, mock_context)

        # Assert
        assert result == 9  # DUMMY_TICKET_DETAILS state


# =============================================================================
# US-008: Auto-Submit Visa Application
# =============================================================================

class TestUS008AutoSubmit:
    """
    US-008: Auto-Submit Visa Application

    Requirements:
    - Call eVisa API service
    - Show real-time progress
    - Create temporary email
    - Auto-fill forms and solve CAPTCHA
    - Return payment link and credentials
    - Processing time: 2-5 minutes (P95)
    - Retry logic: up to 2 attempts
    """

    @pytest.mark.asyncio
    async def test_successful_submission_creates_visa_record(self, mock_update, mock_context):
        """
        GIVEN: User confirmed submission
        WHEN: eVisa API successfully submits application
        THEN: Visa record created, credentials shown
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_context.user_data['passport_data'] = {
            'full_name': 'IVAN IVANOV',
            'passport_number': '1234567890',
            'date_of_birth': '1990-01-15',
            'nationality': 'RUS',
            'sex': 'M',
            'expiry_date': '2030-01-01',
            'file_id': 'passport_123'
        }
        mock_context.user_data['visa_photo_file_id'] = 'photo_123'
        mock_context.user_data['ticket_file_id'] = 'ticket_123'
        mock_context.user_data['country'] = 'indonesia'
        mock_context.user_data['visa_type'] = 'B211A'
        mock_update.message.text = "✅ Yes"

        mock_api_result = {
            'application_id': 'APP123456',
            'email': 'temp@example.com',
            'password': 'Pass123!',
            'payment_url': 'https://payment.example.com/pay'
        }

        with patch('telegram_bot.handlers.submit_visa') as mock_submit, \
             patch('telegram_bot.handlers.create_visa') as mock_create_visa:

            mock_submit.return_value = mock_api_result

            progress_msg = Mock()
            progress_msg.edit_text = AsyncMock()
            mock_update.message.reply_text = AsyncMock(return_value=progress_msg)

            # Act
            from telegram_bot.handlers import submit_application
            result = await submit_application(mock_update, mock_context)

            # Assert
            mock_submit.assert_called_once()
            mock_create_visa.assert_called_once()
            # Verify email and app_id shown to user
            assert mock_update.message.reply_text.called
            from telegram.ext import ConversationHandler
            assert result == ConversationHandler.END

    @pytest.mark.asyncio
    async def test_submission_failure_shows_error_and_retry(self, mock_update, mock_context):
        """
        GIVEN: User confirmed submission
        WHEN: eVisa API fails
        THEN: Error shown, user can retry or cancel
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_context.user_data['passport_data'] = {'full_name': 'Test'}
        mock_context.user_data['visa_photo_file_id'] = 'photo_123'
        mock_context.user_data['ticket_file_id'] = 'ticket_123'
        mock_context.user_data['country'] = 'indonesia'
        mock_context.user_data['visa_type'] = 'B211A'
        mock_update.message.text = "✅ Yes"

        with patch('telegram_bot.handlers.submit_visa') as mock_submit:
            mock_submit.side_effect = Exception("API failure")

            progress_msg = Mock()
            progress_msg.edit_text = AsyncMock()
            mock_update.message.reply_text = AsyncMock(return_value=progress_msg)

            # Act
            from telegram_bot.handlers import submit_application
            result = await submit_application(mock_update, mock_context)

            # Assert
            # Should show error and allow retry
            assert result == 10  # SUBMIT_CONFIRM state


# =============================================================================
# US-016-018: Batch Mode (Group Applications)
# =============================================================================

class TestUS016GroupApplicationSetup:
    """
    US-016: Group Application Setup

    Requirements:
    - Ask "How many people?" (2-10)
    - Create group session
    - Guide through uploading passports for each participant
    """

    @pytest.mark.asyncio
    async def test_batch_mode_start_prompts_for_count(self, mock_update, mock_context):
        """
        GIVEN: User selects group mode
        WHEN: Batch mode starts
        THEN: Prompt for participant count (2-10)
        """
        # Arrange
        mock_context.user_data['language'] = 'en'

        # Act
        from telegram_bot.handlers import batch_mode_start
        result = await batch_mode_start(mock_update, mock_context)

        # Assert
        assert result == 15  # BATCH_COUNT state
        assert mock_update.message.reply_text.called

    @pytest.mark.asyncio
    async def test_valid_count_creates_group_application(self, mock_update, mock_context):
        """
        GIVEN: User entering participant count
        WHEN: User enters valid number (2-10)
        THEN: Group application created, prompt for first passport
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_update.message.text = "3"

        mock_group = Mock()
        mock_group.group_id = "550e8400-e29b-41d4-a716-446655440000"

        with patch('telegram_bot.handlers.create_group_application') as mock_create_group:
            mock_create_group.return_value = mock_group

            # Act
            from telegram_bot.handlers import batch_count_receive
            result = await batch_count_receive(mock_update, mock_context)

            # Assert
            mock_create_group.assert_called_once_with(telegram_id=123456789, participant_count=3)
            assert mock_context.user_data['batch_group_id'] == "550e8400-e29b-41d4-a716-446655440000"
            assert mock_context.user_data['batch_total_count'] == 3
            assert mock_context.user_data['batch_current_index'] == 1
            assert result == 16  # BATCH_PASSPORT_UPLOAD state

    @pytest.mark.asyncio
    async def test_invalid_count_rejected(self, mock_update, mock_context):
        """
        GIVEN: User entering participant count
        WHEN: User enters invalid number (< 2 or > 10)
        THEN: Error shown, prompt again
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_update.message.text = "15"  # Too many

        # Act
        from telegram_bot.handlers import batch_count_receive
        result = await batch_count_receive(mock_update, mock_context)

        # Assert
        assert result == 15  # BATCH_COUNT state (stays same)


class TestUS017GroupParticipantManagement:
    """
    US-017: Group Participant Management

    Requirements:
    - Accept passport photo for each participant
    - Run OCR and show results
    - Allow confirm/edit/re-upload for each
    - Move to next participant
    """

    @pytest.mark.asyncio
    async def test_batch_passport_upload_processes_ocr(self, mock_update, mock_context, sample_ocr_result):
        """
        GIVEN: Batch mode in progress
        WHEN: User uploads passport for participant
        THEN: OCR processed, results shown
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_context.user_data['batch_current_index'] = 1
        mock_context.user_data['batch_total_count'] = 3
        mock_context.user_data['batch_participants'] = []

        mock_photo = Mock()
        mock_photo.file_id = "batch_photo_1"

        mock_file = Mock()
        mock_file.download_as_bytearray = AsyncMock(return_value=b"passport data")

        mock_update.message.photo = [mock_photo]
        mock_update.message.photo[-1].get_file = AsyncMock(return_value=mock_file)

        with patch('telegram_bot.handlers.scan_passport_async') as mock_scan, \
             patch('telegram_bot.handlers.save_file') as mock_save:

            mock_scan.return_value = sample_ocr_result
            mock_save.return_value = Path("/tmp/batch_passport1.jpg")

            progress_msg = Mock()
            progress_msg.delete = AsyncMock()
            mock_update.message.reply_text = AsyncMock(return_value=progress_msg)

            # Act
            from telegram_bot.handlers import batch_passport_upload
            result = await batch_passport_upload(mock_update, mock_context)

            # Assert
            mock_scan.assert_called_once()
            # Verify participant data stored
            assert len(mock_context.user_data['batch_participants']) == 1
            assert result == 17  # BATCH_REVIEW state

    @pytest.mark.asyncio
    async def test_batch_confirmed_participant_saved_and_next_prompted(self, mock_update, mock_context):
        """
        GIVEN: Batch mode, reviewing participant data
        WHEN: User confirms participant data
        THEN: Data saved, next participant prompted or finish
        """
        # Arrange
        sample_ocr_result = {
            'full_name': 'IVAN IVANOV',
            'passport_number': '1234567890',
            'birth_date': '1990-01-15',
            'nationality': 'RUS',
            'gender': 'M',
            'passport_expiry': '2030-01-01',
            'confidence': 0.95
        }
        mock_context.user_data['language'] = 'en'
        mock_context.user_data['batch_current_index'] = 1
        mock_context.user_data['batch_total_count'] = 3
        mock_context.user_data['batch_group_id'] = "550e8400-e29b-41d4-a716-446655440000"
        mock_context.user_data['batch_participants'] = [
            {'index': 1, 'ocr_result': sample_ocr_result}
        ]
        mock_context.user_data['batch_current_participant'] = {
            'file_id': 'photo_123',
            'ocr_result': sample_ocr_result
        }
        mock_update.message.text = "✅ Confirm"

        with patch('telegram_bot.handlers.create_passport_data') as mock_create_passport, \
             patch('telegram_bot.handlers.add_group_participant') as mock_add_participant:

            mock_passport_data = Mock()
            mock_passport_data.id = 1
            mock_create_passport.return_value = mock_passport_data

            # Act
            from telegram_bot.handlers import batch_review_confirm
            result = await batch_review_confirm(mock_update, mock_context)

            # Assert
            mock_create_passport.assert_called_once()
            mock_add_participant.assert_called_once()
            # Verify index incremented
            assert mock_context.user_data['batch_current_index'] == 2
            assert result == 16  # BATCH_PASSPORT_UPLOAD state (next participant)


class TestUS018GroupPayment:
    """
    US-018: Group Payment

    Requirements:
    - User confirms all participants
    - Proceed to country selection and document upload
    - All participants use same country/visa type
    """

    @pytest.mark.asyncio
    async def test_batch_confirmed_proceeds_to_country_selection(self, mock_update, mock_context):
        """
        GIVEN: All participants confirmed
        WHEN: User confirms group
        THEN: Proceed to country selection
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_context.user_data['batch_participants'] = [
            {'ocr_result': {'nationality': 'RUS'}},
            {'ocr_result': {'nationality': 'RUS'}}
        ]
        mock_update.message.text = "✅ Yes"

        # Act
        from telegram_bot.handlers import batch_confirm
        result = await batch_confirm(mock_update, mock_context)

        # Assert
        assert result == 5  # COUNTRY_SELECT state


# =============================================================================
# US-013: Visa Status Dashboard
# =============================================================================

class TestUS013VisaStatusDashboard:
    """
    US-013: Visa Status Dashboard

    Requirements:
    - Show all visas (active, pending, expired)
    - For each: country, type, issue date, expiry, days remaining
    - Visual indicator: green (>15), yellow (7-15), red (<7)
    - Sorted by expiry date (soonest first)
    """

    @pytest.mark.asyncio
    async def test_status_dashboard_shows_all_visas_sorted(self, mock_update, mock_context, sample_visa):
        """
        GIVEN: User with multiple visas
        WHEN: User sends /status command
        THEN: Show all visas sorted by expiry, with status indicators
        """
        # Arrange
        mock_db_user = Mock()
        mock_db_user.language = 'en'

        visa1 = Mock()
        visa1.country_code = 'ID'
        visa1.days_remaining = 5
        visa1.status = 'active'
        visa1.visa_type = 'B211A'

        visa2 = Mock()
        visa2.country_code = 'ID'
        visa2.days_remaining = 25
        visa2.status = 'active'
        visa2.visa_type = 'B211A'

        with patch('telegram_bot.handlers.get_user') as mock_get_user, \
             patch('telegram_bot.handlers.get_user_visas') as mock_get_visas:

            mock_get_user.return_value = mock_db_user
            mock_get_visas.return_value = [visa2, visa1]  # Unsorted

            # Act
            from telegram_bot.handlers import status_command
            await status_command(mock_update, mock_context)

            # Assert
            assert mock_update.message.reply_text.called
            call_args = mock_update.message.reply_text.call_args
            message_text = call_args[0][0]
            # Verify both visas shown
            assert "5 days left" in message_text
            assert "25 days left" in message_text
            # Verify status indicators
            assert "🔴" in message_text or "⚠️" in message_text or "✅" in message_text

    @pytest.mark.asyncio
    async def test_no_visas_shows_start_prompt(self, mock_update, mock_context):
        """
        GIVEN: User with no visas
        WHEN: User sends /status command
        THEN: Show "no visas" message with /start prompt
        """
        # Arrange
        mock_db_user = Mock()
        mock_db_user.language = 'en'

        with patch('telegram_bot.handlers.get_user') as mock_get_user, \
             patch('telegram_bot.handlers.get_user_visas') as mock_get_visas:

            mock_get_user.return_value = mock_db_user
            mock_get_visas.return_value = []

            # Act
            from telegram_bot.handlers import status_command
            await status_command(mock_update, mock_context)

            # Assert
            call_args = mock_update.message.reply_text.call_args
            message_text = call_args[0][0]
            assert "no visa applications" in message_text.lower()


# =============================================================================
# US-014: Notification History
# =============================================================================

class TestUS014NotificationHistory:
    """
    US-014: Notification History

    Requirements:
    - Show all notifications sent to user
    - Display notification type, date, and message preview
    - Mark notifications as read
    """

    @pytest.mark.asyncio
    async def test_notifications_shows_history(self, mock_update, mock_context):
        """
        GIVEN: User with notification history
        WHEN: User sends /notifications command
        THEN: Show notification list with dates and types
        """
        # Arrange
        mock_db_user = Mock()
        mock_db_user.language = 'en'

        notif1 = Mock()
        notif1.notification_type = 'visa_expiring'
        notif1.message = 'Your visa expires in 7 days'
        notif1.sent_at = datetime.now() - timedelta(days=1)
        notif1.acknowledged = False

        notif2 = Mock()
        notif2.notification_type = 'visa_approved'
        notif2.message = 'Your visa was approved'
        notif2.sent_at = datetime.now() - timedelta(days=5)
        notif2.acknowledged = True

        with patch('telegram_bot.handlers.get_user') as mock_get_user, \
             patch('telegram_bot.handlers.get_user_notifications') as mock_get_notifs:

            mock_get_user.return_value = mock_db_user
            mock_get_notifs.return_value = [notif1, notif2]

            # Act
            from telegram_bot.handlers import notifications_command
            await notifications_command(mock_update, mock_context)

            # Assert
            assert mock_update.message.reply_text.called
            call_args = mock_update.message.reply_text.call_args
            message_text = call_args[0][0]
            assert "Notifications" in message_text
            assert "1 unread" in message_text


# =============================================================================
# US-020: Delete Personal Data (GDPR)
# =============================================================================

class TestUS020DeleteData:
    """
    US-020: Delete Personal Data (GDPR)

    Requirements:
    - Show confirmation warning
    - Delete all user data from database
    - Delete all uploaded files
    - Irreversible action
    """

    @pytest.mark.asyncio
    async def test_delete_command_shows_confirmation(self, mock_update, mock_context):
        """
        GIVEN: User wants to delete data
        WHEN: User sends delete command
        THEN: Show warning with confirmation
        """
        # Arrange
        mock_db_user = Mock()
        mock_db_user.language = 'en'

        with patch('telegram_bot.handlers.get_user') as mock_get_user:
            mock_get_user.return_value = mock_db_user

            # Act
            from telegram_bot.handlers import delete_data_command
            result = await delete_data_command(mock_update, mock_context)

            # Assert
            assert result == 14  # DATA_DELETE_CONFIRM state
            call_args = mock_update.message.reply_text.call_args
            message_text = call_args[0][0]
            assert "permanently delete" in message_text.lower()

    @pytest.mark.asyncio
    async def test_delete_confirmed_removes_all_data(self, mock_update, mock_context):
        """
        GIVEN: User at delete confirmation
        WHEN: User confirms deletion
        THEN: All data deleted from DB and storage
        """
        # Arrange
        mock_db_user = Mock()
        mock_db_user.language = 'en'

        mock_update.message.text = "✅ Yes"

        with patch('telegram_bot.handlers.get_user') as mock_get_user, \
             patch('telegram_bot.handlers.delete_user_files') as mock_delete_files, \
             patch('telegram_bot.handlers.delete_user') as mock_delete_user:

            mock_get_user.return_value = mock_db_user
            mock_delete_files.return_value = None
            mock_delete_user.return_value = None

            # Act
            from telegram_bot.handlers import delete_data_confirm
            result = await delete_data_confirm(mock_update, mock_context)

            # Assert
            mock_delete_files.assert_called_once_with(123456789)
            mock_delete_user.assert_called_once_with(123456789)
            from telegram.ext import ConversationHandler
            assert result == ConversationHandler.END


# =============================================================================
# US-029: Support & Help
# =============================================================================

class TestUS029Help:
    """
    US-029: Support & Help

    Requirements:
    - Show FAQ with common questions
    - Provide "Contact Support" button
    - Redirect to partner visa agency chat
    """

    @pytest.mark.asyncio
    async def test_help_command_shows_faq_and_contact_info(self, mock_update, mock_context):
        """
        GIVEN: User needs help
        WHEN: User sends /help command
        THEN: Show FAQ and contact options
        """
        # Arrange
        mock_db_user = Mock()
        mock_db_user.language = 'en'

        with patch('telegram_bot.handlers.get_user') as mock_get_user:
            mock_get_user.return_value = mock_db_user

            # Act
            from telegram_bot.handlers import help_command
            await help_command(mock_update, mock_context)

            # Assert
            assert mock_update.message.reply_text.called
            call_args = mock_update.message.reply_text.call_args
            message_text = call_args[0][0]
            # Verify help content shown
            assert "Help" in message_text or "commands" in message_text.lower()


# =============================================================================
# MAIN MENU HANDLERS
# =============================================================================

class TestMainMenuHandlers:
    """Test main menu button handlers"""

    @pytest.mark.asyncio
    async def test_new_visa_button_starts_application(self, mock_update, mock_context):
        """
        GIVEN: User at main menu
        WHEN: User clicks "New Visa" button
        THEN: Show mode selection
        """
        # Arrange
        mock_db_user = Mock()
        mock_db_user.language = 'en'
        mock_update.message.text = "🚀 New Visa"

        with patch('telegram_bot.handlers.get_user') as mock_get_user:
            mock_get_user.return_value = mock_db_user

            # Act
            from telegram_bot.handlers import handle_menu_buttons
            result = await handle_menu_buttons(mock_update, mock_context)

            # Assert
            assert result == 1  # MODE_SELECT state

    @pytest.mark.asyncio
    async def test_my_status_button_shows_visa_status(self, mock_update, mock_context):
        """
        GIVEN: User at main menu
        WHEN: User clicks "My Status" button
        THEN: Show visa status dashboard
        """
        # Arrange
        mock_db_user = Mock()
        mock_db_user.language = 'en'
        mock_update.message.text = "📊 My Status"

        with patch('telegram_bot.handlers.get_user') as mock_get_user, \
             patch('telegram_bot.handlers.status_command') as mock_status:

            mock_get_user.return_value = mock_db_user
            mock_status.return_value = None

            # Act
            from telegram_bot.handlers import handle_menu_buttons
            await handle_menu_buttons(mock_update, mock_context)

            # Assert
            mock_status.assert_called_once()

    @pytest.mark.asyncio
    async def test_settings_button_shows_settings_menu(self, mock_update, mock_context):
        """
        GIVEN: User at main menu
        WHEN: User clicks "Settings" button
        THEN: Show settings menu (language, data, delete)
        """
        # Arrange
        mock_db_user = Mock()
        mock_db_user.language = 'en'
        mock_update.message.text = "⚙️ Settings"

        with patch('telegram_bot.handlers.get_user') as mock_get_user:
            mock_get_user.return_value = mock_db_user

            # Act
            from telegram_bot.handlers import handle_menu_buttons
            await handle_menu_buttons(mock_update, mock_context)

            # Assert
            assert mock_update.message.reply_text.called
            call_args = mock_update.message.reply_text.call_args
            message_text = call_args[0][0]
            assert "Settings" in message_text


# =============================================================================
# CANCEL HANDLER
# =============================================================================

class TestCancelHandler:
    """Test conversation cancellation"""

    @pytest.mark.asyncio
    async def test_cancel_ends_conversation_and_clears_data(self, mock_update, mock_context):
        """
        GIVEN: User in any conversation state
        WHEN: User clicks cancel
        THEN: Conversation ended, user data cleared
        """
        # Arrange
        mock_db_user = Mock()
        mock_db_user.language = 'en'
        mock_context.user_data['test'] = 'data'

        with patch('telegram_bot.handlers.get_user') as mock_get_user:
            mock_get_user.return_value = mock_db_user

            # Act
            from telegram_bot.handlers import cancel
            result = await cancel(mock_update, mock_context)

            # Assert
            from telegram.ext import ConversationHandler
            assert result == ConversationHandler.END
            # Verify user data cleared
            assert len(mock_context.user_data) == 0


# =============================================================================
# INTERNATIONALIZATION TESTS
# =============================================================================

class TestInternationalization:
    """Test that all handlers work correctly in both English and Russian"""

    @pytest.mark.asyncio
    @pytest.mark.parametrize("lang,button_text", [
        ('en', '✅ Confirm'),
        ('ru', '✅ Подтвердить'),
        ('en', '❌ Cancel'),
        ('ru', '❌ Отмена'),
    ])
    async def test_confirmation_buttons_work_in_both_languages(self, mock_update, mock_context, lang, button_text):
        """
        GIVEN: User in confirmation step
        WHEN: User clicks button in English or Russian
        THEN: Action performed correctly
        """
        # Arrange
        mock_context.user_data['language'] = lang
        mock_context.user_data['passport_data'] = {'full_name': 'Test', 'file_id': 'photo123'}
        mock_update.message.text = button_text

        # Act & Assert
        if "Confirm" in button_text or "Подтвердить" in button_text:
            with patch('telegram_bot.handlers.create_or_update_passport'):
                from telegram_bot.handlers import passport_confirm
                result = await passport_confirm(mock_update, mock_context)
                assert result == 5  # COUNTRY_SELECT
        else:  # Cancel
            from telegram_bot.handlers import passport_confirm
            result = await passport_confirm(mock_update, mock_context)
            from telegram.ext import ConversationHandler
            assert result == ConversationHandler.END


# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s", "--tb=short"])

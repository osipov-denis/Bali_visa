"""
Integration tests for Telegram Bot - Mode Selection Flow

Tests the critical user journey:
1. User starts bot (/start)
2. User selects language
3. User selects mode (Individual vs Group)
4. Bot proceeds to next step correctly

This test would have PREVENTED the emoji bug where buttons weren't recognized.
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from telegram import Update, Message, User, Chat
from telegram.ext import ContextTypes

# Import handlers
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from telegram_bot.handlers import (
    start, mode_select, language_select,
    MODE_SELECT, LANGUAGE_SELECT, PASSPORT_UPLOAD
)


@pytest.fixture
def mock_update():
    """Create mock Update object"""
    update = Mock(spec=Update)
    update.effective_user = Mock(spec=User)
    update.effective_user.id = 12345
    update.effective_user.username = "testuser"
    update.effective_user.first_name = "Test"

    update.message = Mock(spec=Message)
    update.message.message_id = 1
    update.message.from_user = update.effective_user
    update.message.reply_text = AsyncMock()

    return update


@pytest.fixture
def mock_context():
    """Create mock Context object"""
    context = Mock(spec=ContextTypes)
    context.user_data = {}
    return context


class TestBotStartFlow:
    """Test /start command and language selection"""

    @pytest.mark.asyncio
    async def test_start_creates_new_user(self, mock_update, mock_context):
        """
        GIVEN: New user starts bot
        WHEN: User sends /start
        THEN: User record created, language selection shown
        """
        # Arrange
        mock_update.message.text = "/start"

        # Act
        result = await start(mock_update, mock_context)

        # Assert
        assert result == LANGUAGE_SELECT
        mock_update.message.reply_text.assert_called_once()
        call_args = mock_update.message.reply_text.call_args
        assert "Welcome" in call_args[0][0] or "Добро пожаловать" in call_args[0][0]

    @pytest.mark.asyncio
    async def test_start_returns_for_existing_user(self, mock_update, mock_context):
        """
        GIVEN: Returning user
        WHEN: User sends /start
        THEN: Welcome back message with active visas
        """
        # Arrange
        mock_update.message.text = "/start"

        with patch('telegram_bot.handlers.get_user') as mock_get_user:
            mock_get_user.return_value = Mock(language='en', username='testuser')

            with patch('telegram_bot.handlers.get_user_visas') as mock_get_visas:
                mock_get_visas.return_value = []

                # Act
                result = await start(mock_update, mock_context)

                # Assert
                assert result == -1  # ConversationHandler.END
                mock_update.message.reply_text.assert_called_once()


class TestLanguageSelection:
    """Test language selection handler"""

    @pytest.mark.asyncio
    async def test_language_select_english(self, mock_update, mock_context):
        """
        GIVEN: User at language selection
        WHEN: User selects "🇬🇧 English"
        THEN: Language saved, mode selection shown
        """
        # Arrange
        mock_update.message.text = "🇬🇧 English"

        with patch('telegram_bot.handlers.create_or_update_user') as mock_update_user:
            # Act
            result = await language_select(mock_update, mock_context)

            # Assert
            assert result == MODE_SELECT
            mock_update_user.assert_called_once()
            mock_update.message.reply_text.assert_called_once()

    @pytest.mark.asyncio
    async def test_language_select_russian(self, mock_update, mock_context):
        """
        GIVEN: User at language selection
        WHEN: User selects "🇷🇺 Русский"
        THEN: Language saved, mode selection shown
        """
        # Arrange
        mock_update.message.text = "🇷🇺 Русский"

        with patch('telegram_bot.handlers.create_or_update_user') as mock_update_user:
            # Act
            result = await language_select(mock_update, mock_context)

            # Assert
            assert result == MODE_SELECT
            mock_update_user.assert_called_once()


class TestModeSelection:
    """
    CRITICAL TESTS - These would have caught the emoji bug!

    Bug: Button text was "👤 Один человек" but code checked for "Один человек" (no emoji)
    Fix: Code now checks for both with and without emoji
    """

    @pytest.mark.asyncio
    async def test_mode_select_individual_english(self, mock_update, mock_context):
        """
        GIVEN: User at mode selection (English)
        WHEN: User clicks "👤 One person"
        THEN: Mode set to 'individual', proceeds to passport upload
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_update.message.text = "👤 One person"  # ACTUAL button text with emoji

        # Act
        result = await mode_select(mock_update, mock_context)

        # Assert
        assert mock_context.user_data['mode'] == 'individual'
        assert result == PASSPORT_UPLOAD  # Should proceed to passport upload
        mock_update.message.reply_text.assert_called_once()

    @pytest.mark.asyncio
    async def test_mode_select_individual_russian(self, mock_update, mock_context):
        """
        GIVEN: User at mode selection (Russian)
        WHEN: User clicks "👤 Один человек"
        THEN: Mode set to 'individual', proceeds to passport upload
        """
        # Arrange
        mock_context.user_data['language'] = 'ru'
        mock_update.message.text = "👤 Один человек"  # ACTUAL button text with emoji

        # Act
        result = await mode_select(mock_update, mock_context)

        # Assert
        assert mock_context.user_data['mode'] == 'individual'
        assert result == PASSPORT_UPLOAD
        mock_update.message.reply_text.assert_called_once()

    @pytest.mark.asyncio
    async def test_mode_select_group_english(self, mock_update, mock_context):
        """
        GIVEN: User at mode selection (English)
        WHEN: User clicks "👨‍👩‍👧‍👦 Family/Group"
        THEN: Mode set to 'group', proceeds to batch mode
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_update.message.text = "👨‍👩‍👧‍👦 Family/Group"

        # Act
        result = await mode_select(mock_update, mock_context)

        # Assert
        assert mock_context.user_data['mode'] == 'group'
        mock_update.message.reply_text.assert_called_once()

    @pytest.mark.asyncio
    async def test_mode_select_group_russian(self, mock_update, mock_context):
        """
        GIVEN: User at mode selection (Russian)
        WHEN: User clicks "👨‍👩‍👧‍👦 Семья/Группа"
        THEN: Mode set to 'group', proceeds to batch mode
        """
        # Arrange
        mock_context.user_data['language'] = 'ru'
        mock_update.message.text = "👨‍👩‍👧‍👦 Семья/Группа"

        # Act
        result = await mode_select(mock_update, mock_context)

        # Assert
        assert mock_context.user_data['mode'] == 'group'
        mock_update.message.reply_text.assert_called_once()

    @pytest.mark.asyncio
    async def test_mode_select_invalid_input_shows_menu_again(self, mock_update, mock_context):
        """
        GIVEN: User at mode selection
        WHEN: User types invalid text (not clicking button)
        THEN: Show mode selection menu again
        """
        # Arrange
        mock_context.user_data['language'] = 'en'
        mock_update.message.text = "Invalid input"

        # Act
        result = await mode_select(mock_update, mock_context)

        # Assert
        assert result == MODE_SELECT  # Stay in same state
        mock_update.message.reply_text.assert_called_once()


class TestCriticalButtonRecognition:
    """
    CRITICAL: These tests specifically check button text recognition
    This is where the original bug occurred - emojis weren't accounted for
    """

    @pytest.mark.asyncio
    @pytest.mark.parametrize("button_text,language", [
        ("👤 One person", "en"),
        ("👤 Один человек", "ru"),
        ("One person", "en"),  # Without emoji (should still work)
        ("Один человек", "ru"),  # Without emoji (should still work)
    ])
    async def test_individual_button_recognized(self, button_text, language, mock_update, mock_context):
        """
        GIVEN: Mode selection screen shown
        WHEN: User clicks individual button (with or without emoji)
        THEN: Button is recognized and flow continues
        """
        # Arrange
        mock_context.user_data['language'] = language
        mock_update.message.text = button_text

        # Act
        result = await mode_select(mock_update, mock_context)

        # Assert - CRITICAL: Must recognize the button!
        assert mock_context.user_data.get('mode') == 'individual', \
            f"Failed to recognize button: '{button_text}' for language: {language}"

    @pytest.mark.asyncio
    @pytest.mark.parametrize("button_text,language", [
        ("👨‍👩‍👧‍👦 Family/Group", "en"),
        ("👨‍👩‍👧‍👦 Семья/Группа", "ru"),
        ("Family", "en"),
        ("Group", "en"),
        ("Семья", "ru"),
        ("Группа", "ru"),
    ])
    async def test_group_button_recognized(self, button_text, language, mock_update, mock_context):
        """
        GIVEN: Mode selection screen shown
        WHEN: User clicks group button (various text formats)
        THEN: Button is recognized and flow continues
        """
        # Arrange
        mock_context.user_data['language'] = language
        mock_update.message.text = button_text

        # Act
        result = await mode_select(mock_update, mock_context)

        # Assert - CRITICAL: Must recognize the button!
        assert mock_context.user_data.get('mode') == 'group', \
            f"Failed to recognize button: '{button_text}' for language: {language}"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])

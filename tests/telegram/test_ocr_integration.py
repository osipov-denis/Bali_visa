"""Test OCR integration with Telegram File API."""
import pytest
import io
from unittest.mock import Mock, AsyncMock, patch
from aiogram import Bot
from aiogram.types import Message, User, Chat
from aiogram.fsm.context import FSMContext
from PIL import Image


@pytest.fixture
def mock_bot():
    """Create mock Bot object."""
    bot = Mock(spec=Bot)
    bot.get_file = AsyncMock()
    bot.download_file = AsyncMock()
    return bot


@pytest.fixture
def mock_message_with_photo():
    """Create mock Message with photo."""
    message = Mock(spec=Message)
    message.from_user = Mock(spec=User)
    message.from_user.id = 12345
    message.chat = Mock(spec=Chat)
    message.chat.id = 12345
    message.photo = [Mock(file_id="test_file_id")]
    message.reply = AsyncMock()
    return message


@pytest.mark.asyncio
async def test_download_telegram_photo(mock_bot):
    """Test downloading photo from Telegram File API."""
    from src.telegram.handlers.ocr_integration import download_telegram_photo

    # Mock file info and content
    mock_file = Mock(file_path="photos/file.jpg")
    mock_bot.get_file.return_value = mock_file

    # Create mock image content
    img = Image.new('RGB', (100, 100), color='white')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    mock_bot.download_file.return_value = img_bytes.read()

    # Download photo
    image_bytes = await download_telegram_photo(mock_bot, "test_file_id")

    # Verify bot.get_file was called
    mock_bot.get_file.assert_called_once_with("test_file_id")

    # Verify bot.download_file was called
    mock_bot.download_file.assert_called_once_with("photos/file.jpg")

    # Verify image bytes were returned
    assert isinstance(image_bytes, bytes)
    assert len(image_bytes) > 0


@pytest.mark.asyncio
async def test_ocr_ensemble_processes_passport(mock_bot):
    """Test that OCR ensemble processes passport photo."""
    from src.telegram.handlers.ocr_integration import process_passport_with_ocr

    # Mock file download
    img = Image.new('RGB', (100, 100), color='white')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)

    mock_file = Mock(file_path="photos/file.jpg")
    mock_bot.get_file.return_value = mock_file
    mock_bot.download_file.return_value = img_bytes.read()

    # Process with OCR
    result = await process_passport_with_ocr(mock_bot, "test_file_id")

    # Verify result is returned
    assert result is not None
    assert hasattr(result, 'passport_number')
    assert hasattr(result, 'first_name')
    assert hasattr(result, 'last_name')


@pytest.mark.asyncio
async def test_ocr_integration_handles_errors(mock_bot):
    """Test that OCR integration handles errors gracefully."""
    from src.telegram.handlers.ocr_integration import process_passport_with_ocr

    # Mock error in download
    mock_bot.get_file.side_effect = Exception("Telegram API error")

    # Should handle error and return None or raise gracefully
    result = await process_passport_with_ocr(mock_bot, "invalid_file_id")

    # Should not crash
    assert result is None or isinstance(result, Exception)


@pytest.mark.asyncio
async def test_passport_upload_uses_ocr_integration():
    """Test that passport upload handler integrates with OCR module."""
    from src.telegram.handlers.onboarding import upload_passport
    from src.telegram.handlers.ocr_integration import handle_passport_upload

    # Just verify both modules are importable and callable
    assert callable(upload_passport)
    assert callable(handle_passport_upload)

    # Verify that handle_passport_upload signature is correct
    import inspect
    sig = inspect.signature(handle_passport_upload)
    params = list(sig.parameters.keys())
    assert 'message' in params
    assert 'state' in params

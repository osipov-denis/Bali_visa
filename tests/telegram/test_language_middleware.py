"""Test language middleware"""
import pytest
from unittest.mock import AsyncMock, MagicMock
from src.telegram.middleware import LanguageMiddleware


@pytest.mark.asyncio
async def test_language_middleware_sets_language():
    """Test that language middleware detects user language"""
    mock_handler = AsyncMock(return_value=None)
    middleware = LanguageMiddleware()

    # Mock user with Russian language
    from aiogram.types import Update, Message, User, Chat
    user = User(id=123, is_bot=False, first_name="Ivan", language_code="ru")
    chat = Chat(id=456, type="private")
    message = Message(message_id=1, date=1234567890, chat=chat, from_user=user, content="/start")
    update = Update(update_id=1, message=message)

    data = {}

    # Call middleware
    await middleware(mock_handler, update, data)

    # Verify language was set in data
    assert "language" in data
    assert data["language"] == "ru"

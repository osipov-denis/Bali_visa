"""Test auth middleware"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from src.telegram.middleware import AuthMiddleware


@pytest.mark.asyncio
async def test_auth_middleware_passes_through():
    """Test that auth middleware passes through to handler"""
    mock_handler = AsyncMock(return_value=None)
    middleware = AuthMiddleware()

    # Mock user from Telegram
    from aiogram.types import Update, Message, User, Chat
    user = User(id=123, is_bot=False, first_name="Test")
    chat = Chat(id=456, type="private")
    message = Message(message_id=1, date=1234567890, chat=chat, from_user=user, content="/start")
    update = Update(update_id=1, message=message)

    # Call middleware
    result = await middleware(mock_handler, update, {})

    # Verify handler was called (middleware passes through)
    assert mock_handler.called
    assert mock_handler.call_count == 1

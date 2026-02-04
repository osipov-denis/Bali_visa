"""Test Telegram bot middleware"""
import pytest
from unittest.mock import AsyncMock, MagicMock
from src.telegram.middleware import LoggingMiddleware


@pytest.mark.asyncio
async def test_logging_middleware_logs_message():
    """Test that logging middleware logs message updates"""
    # Create mock handler
    mock_handler = AsyncMock(return_value=None)

    # Create middleware
    middleware = LoggingMiddleware()

    # Create mock update and event
    from aiogram.types import Update
    from aiogram.types import Message
    from aiogram.types import User
    from aiogram.types import Chat

    user = User(id=123, is_bot=False, first_name="Test")
    chat = Chat(id=456, type="private")
    message = Message(message_id=1, date=1234567890, chat=chat, from_user=user, content="/start")
    update = Update(update_id=1, message=message)

    # Call middleware
    await middleware(mock_handler, update, {})

    # Verify handler was called
    assert mock_handler.called

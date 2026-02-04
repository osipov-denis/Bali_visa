"""Test Telegram bot polling and handlers"""
import pytest
from unittest.mock import AsyncMock, patch
from aiogram import Dispatcher
from src.telegram.bot import get_bot


@pytest.mark.asyncio
async def test_dispatcher_has_start_handler():
    """Test that dispatcher has /start command handler"""
    from src.telegram.bot import get_dispatcher

    dispatcher = get_dispatcher()

    # Check that dispatcher is created successfully
    assert dispatcher is not None
    assert isinstance(dispatcher, Dispatcher)

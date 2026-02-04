"""Test Telegram bot initialization"""
import pytest
from unittest.mock import AsyncMock, patch
from src.telegram.bot import get_bot


@pytest.mark.asyncio
async def test_get_bot_creates_bot_instance():
    """Test that get_bot creates a Bot instance with token"""
    # Use valid token format: 123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
    test_token = "123456789:ABCDEF1234567890abcdef1234567890"
    with patch.dict('os.environ', {'TELEGRAM_BOT_TOKEN': test_token}):
        bot = get_bot()

        assert bot is not None
        assert bot.token == test_token

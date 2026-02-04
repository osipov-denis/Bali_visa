"""Test main bot entry point"""
import pytest
from unittest.mock import AsyncMock, patch, MagicMock


@pytest.mark.asyncio
async def test_main_starts_bot():
    """Test that main_bot() starts bot polling"""
    # Mock environment variables
    with patch.dict('os.environ', {
        'TELEGRAM_BOT_TOKEN': '123456789:ABCDEF1234567890abcdef1234567890',
        'DATABASE_URL': 'postgresql+asyncpg://test:test@localhost/test',
        'REDIS_URL': 'redis://localhost:6379/0'
    }):
        # Mock the bot and dispatcher
        mock_bot = MagicMock()
        mock_bot.start_polling = AsyncMock()

        with patch('src.telegram.bot.get_bot', return_value=mock_bot):
            with patch('src.telegram.bot.get_dispatcher'):
                with patch('src.telegram.middleware.LoggingMiddleware'):
                    with patch('src.telegram.middleware.AuthMiddleware'):
                        with patch('src.telegram.middleware.LanguageMiddleware'):
                            # Import and run main_bot
                            from src.main import main_bot

                            # Execute the function
                            await main_bot()

                            # Verify bot.start_polling was called
                            mock_bot.start_polling.assert_called_once()


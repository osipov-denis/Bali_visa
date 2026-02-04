"""
Main entry point for the Bali Visa Auto-Extension Application
"""
import os
import sys
import logging
import asyncio
from pathlib import Path
from dotenv import load_dotenv
import yaml


def load_config():
    """Load configuration from config.yaml"""
    config_path = Path(__file__).parent.parent / "config" / "config.yaml"
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def setup_logging(config):
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, config['logging']['level']),
        format=config['logging']['format']
    )
    return logging.getLogger(__name__)


def main():
    """Main application logic"""
    # Load environment variables
    env_path = Path(__file__).parent.parent / "config" / ".env"
    load_dotenv(env_path)

    # Load configuration
    config = load_config()
    logger = setup_logging(config)

    logger.info("=== Bali Visa Auto-Extension Application ===")
    logger.info("Environment setup completed")

    # Check for required credentials
    email = os.getenv('EVISA_EMAIL')
    password = os.getenv('EVISA_PASSWORD')

    if not email or not password:
        logger.error("Missing credentials. Please set EVISA_EMAIL and EVISA_PASSWORD in config/.env")
        sys.exit(1)

    logger.info(f"Loaded credentials for: {email}")
    logger.info("Application ready")


async def main_bot() -> None:
    """Start the Telegram bot with polling."""
    from src.telegram.bot import get_bot, get_dispatcher
    from src.telegram.middleware import LoggingMiddleware, AuthMiddleware, LanguageMiddleware

    # Get bot token
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN not set")

    # Initialize bot and dispatcher
    bot = get_bot(token)
    dispatcher = get_dispatcher()

    # Register middleware
    dispatcher.update.outer_middleware(LoggingMiddleware())
    dispatcher.update.middleware(AuthMiddleware())
    dispatcher.update.middleware(LanguageMiddleware())

    # Start polling
    print("Starting bot polling...")
    await bot.start_polling(dispatcher, skip_updates=True)


if __name__ == "__main__":
    # Check if we should run bot or main application
    if os.getenv("TELEGRAM_BOT_TOKEN"):
        asyncio.run(main_bot())
    else:
        main()

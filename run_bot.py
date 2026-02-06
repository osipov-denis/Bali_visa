"""Запуск Telegram бота в режиме polling."""
import asyncio
import os
import logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from src.telegram.handlers import router
from src.telegram.middleware import LoggingMiddleware, AuthMiddleware, LanguageMiddleware


async def main():
    """Запуск Telegram бота с polling."""
    load_dotenv('config/.env')

    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not token:
        print('[ERROR] TELEGRAM_BOT_TOKEN not found in config/.env')
        return

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Initialize bot and dispatcher
    bot = Bot(token=token)
    dispatcher = Dispatcher()

    # Register handlers
    dispatcher.include_router(router)

    # Register middleware
    dispatcher.update.outer_middleware(LoggingMiddleware())
    dispatcher.update.middleware(AuthMiddleware())
    dispatcher.update.middleware(LanguageMiddleware())

    print('='*50)
    print('[START] Bali Visa Bot starting...')
    print(f'[INFO] Bot: @nomad_visa_bot')
    print('[INFO] Polling mode enabled')
    print('='*50)
    print('[INFO] Send /start to @nomad_visa_bot in Telegram')
    print('[INFO] Press Ctrl+C to stop')
    print('='*50)

    try:
        # Start polling
        await bot.delete_webhook(drop_pending_updates=True)
        await dispatcher.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == '__main__':
    asyncio.run(main())

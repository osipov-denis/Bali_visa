"""
Main Telegram Bot module
"""
import logging
import asyncio
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    filters
)

from config import BOT_TOKEN
from database import init_db
from handlers import (
    start,
    help_command,
    status,
    start_registration,
    receive_email,
    receive_password,
    receive_passport,
    receive_photo,
    receive_ticket,
    cancel,
    handle_text,
    handle_photo_direct,
    quick_passport_check,
    quick_visa_check,
    delete_my_data,
    confirm_credentials,
    WAITING_EMAIL,
    WAITING_PASSWORD,
    WAITING_PASSPORT,
    WAITING_PHOTO,
    WAITING_TICKET,
    CONFIRM_DATA,
)

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


def create_application() -> Application:
    """Create and configure the bot application"""
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Main conversation handler - all user flows
    main_conv = ConversationHandler(
        entry_points=[
            # Registration flow
            MessageHandler(filters.Regex("^📝 Регистрация$"), start_registration),
            MessageHandler(filters.Regex("^📤 Загрузить документы$"), start_registration),
            # Quick actions (new buttons)
            MessageHandler(filters.Regex("^📷 Сканировать паспорт$"), quick_passport_check),
            MessageHandler(filters.Regex("^🔐 Войти на evisa"), quick_visa_check),
            # Old button names for compatibility
            MessageHandler(filters.Regex("^📷 Проверить паспорт$"), quick_passport_check),
            MessageHandler(filters.Regex("^🔐 Проверить визу$"), quick_visa_check),
        ],
        states={
            WAITING_EMAIL: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_email)
            ],
            WAITING_PASSWORD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_password)
            ],
            WAITING_PASSPORT: [
                MessageHandler(filters.PHOTO | filters.Document.ALL, receive_passport),
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_passport)
            ],
            WAITING_PHOTO: [
                MessageHandler(filters.PHOTO, receive_photo),
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_photo)
            ],
            WAITING_TICKET: [
                MessageHandler(filters.PHOTO | filters.Document.ALL, receive_ticket),
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_ticket)
            ],
            CONFIRM_DATA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, confirm_credentials)
            ],
        },
        fallbacks=[
            CommandHandler("cancel", cancel),
            MessageHandler(filters.Regex("^❌ Отмена$"), cancel)
        ],
    )
    
    # Add handlers in order of priority
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status))
    
    # Main conversation handler (must come before generic handlers)
    application.add_handler(main_conv)
    
    # Direct photo handler - process any photo as passport scan
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo_direct))
    
    # Fallback text handler for menu buttons
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    return application


async def main():
    """Start the bot"""
    logger.info("=" * 60)
    logger.info("Starting Bali Visa Telegram Bot")
    logger.info("=" * 60)
    
    # Initialize database
    await init_db()
    logger.info("Database initialized")
    
    # Create and run application
    application = create_application()
    
    logger.info("Bot is starting...")
    logger.info(f"Bot token: {BOT_TOKEN[:20]}...")
    
    # Run polling
    await application.initialize()
    await application.start()
    await application.updater.start_polling(allowed_updates=Update.ALL_TYPES)
    
    logger.info("=" * 60)
    logger.info("Bot is running! Press Ctrl+C to stop.")
    logger.info("=" * 60)
    
    # Keep running until interrupted
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("Stopping bot...")
    finally:
        await application.updater.stop()
        await application.stop()
        await application.shutdown()
        logger.info("Bot stopped")


if __name__ == "__main__":
    asyncio.run(main())

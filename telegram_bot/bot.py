"""
Main Telegram Bot module - Refactored for 29 User Stories
"""
import logging
import asyncio
import sys
from pathlib import Path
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

# Add parent directory to path for scheduler imports
sys.path.insert(0, str(Path(__file__).parent.parent))
from scheduler.cron_scheduler import VisaMonitoringScheduler
from handlers import (
    # States
    LANGUAGE_SELECT, MODE_SELECT,
    PASSPORT_UPLOAD, PASSPORT_CONFIRM, PASSPORT_EDIT,
    COUNTRY_SELECT, PHOTO_UPLOAD, TICKET_UPLOAD, TICKET_CHOICE,
    DUMMY_TICKET_DETAILS, SUBMIT_CONFIRM, PAYMENT_CONFIRM,
    EXTENSION_TICKET, EXTENSION_CONFIRM,
    BATCH_COUNT, BATCH_PASSPORT_UPLOAD, BATCH_REVIEW, BATCH_CONFIRM,
    DATA_VIEW, DATA_DELETE_CONFIRM,
    SETTINGS_MENU, HELP_MENU,

    # Handlers
    start, language_select, mode_select,
    passport_upload_prompt, passport_upload, passport_confirm,
    country_select_prompt, country_select,
    photo_upload_prompt, photo_upload,
    ticket_upload_prompt, ticket_choice, dummy_ticket_details, ticket_upload,
    submit_confirm_prompt, submit_application,
    batch_mode_start, batch_count_receive, batch_passport_upload,
    batch_review_confirm, batch_confirm,
    status_command, notifications_command, help_command, test_notification_command,
    delete_data_command, delete_data_confirm,
    cancel, handle_menu_buttons,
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

    # Main conversation handler - covers all user flows
    main_conv = ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
        ],
        states={
            # Onboarding
            LANGUAGE_SELECT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, language_select)
            ],
            MODE_SELECT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, mode_select)
            ],

            # Individual flow - Passport
            PASSPORT_UPLOAD: [
                MessageHandler(filters.PHOTO | filters.Document.ALL, passport_upload)
            ],
            PASSPORT_CONFIRM: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, passport_confirm)
            ],

            # Country & Documents
            COUNTRY_SELECT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, country_select)
            ],
            PHOTO_UPLOAD: [
                MessageHandler(filters.PHOTO | filters.Document.ALL, photo_upload)
            ],
            TICKET_CHOICE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, ticket_choice)
            ],
            DUMMY_TICKET_DETAILS: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, dummy_ticket_details)
            ],
            TICKET_UPLOAD: [
                MessageHandler(filters.PHOTO | filters.Document.ALL, ticket_upload)
            ],

            # Submission
            SUBMIT_CONFIRM: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, submit_application)
            ],

            # Batch mode
            BATCH_COUNT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, batch_count_receive)
            ],
            BATCH_PASSPORT_UPLOAD: [
                MessageHandler(filters.PHOTO | filters.Document.ALL, batch_passport_upload)
            ],
            BATCH_REVIEW: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, batch_review_confirm)
            ],
            BATCH_CONFIRM: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, batch_confirm)
            ],

            # Data management
            DATA_VIEW: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, delete_data_command)
            ],
            DATA_DELETE_CONFIRM: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, delete_data_confirm)
            ],

            # Main menu state (for returning users)
            HELP_MENU: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_menu_buttons),
                MessageHandler(filters.PHOTO | filters.Document.ALL, passport_upload)
            ],
            SETTINGS_MENU: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_menu_buttons)
            ],
        },
        fallbacks=[
            CommandHandler("cancel", cancel),
            MessageHandler(filters.Regex("^❌ Cancel$|^❌ Отмена$"), cancel)
        ],
    )

    # Add handlers in order of priority
    application.add_handler(main_conv)

    # Command handlers (work outside conversation)
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("notifications", notifications_command))
    application.add_handler(CommandHandler("testnotify", test_notification_command))

    # Menu button handler (fallback for non-conversation menu interactions)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_menu_buttons))

    # Photo/document handler (fallback for when user uploads photo outside conversation)
    # This handles returning users who select mode from main menu
    application.add_handler(MessageHandler(filters.PHOTO | filters.Document.ALL, passport_upload))

    return application


async def main():
    """Start the bot with integrated scheduler service"""
    logger.info("=" * 60)
    logger.info("Starting Visa Assistant Telegram Bot (v2.0)")
    logger.info("=" * 60)

    # Initialize database
    init_db()
    logger.info("Database initialized")

    # Create and run application
    application = create_application()

    logger.info("Bot is starting...")
    logger.info(f"Bot token: {BOT_TOKEN[:20]}...")

    # Initialize and run bot
    await application.initialize()
    await application.start()
    await application.updater.start_polling(allowed_updates=Update.ALL_TYPES)

    logger.info("Bot started successfully")

    # Initialize and start the visa monitoring scheduler
    logger.info("Initializing visa monitoring scheduler...")
    scheduler = VisaMonitoringScheduler(
        telegram_bot=application.bot,  # Pass bot instance for notifications
        cron_hour=9,  # 9:00 AM UTC daily
        cron_minute=0,
        timezone='UTC'
    )
    scheduler.start()
    logger.info("Scheduler started - daily monitoring at 09:00 UTC")

    logger.info("=" * 60)
    logger.info("Bot is running! Press Ctrl+C to stop.")
    logger.info("Scheduler: Daily visa checks at 09:00 UTC")
    logger.info("=" * 60)

    # Keep running until interrupted
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("Stopping services...")
    finally:
        # Stop scheduler first
        logger.info("Stopping scheduler...")
        scheduler.stop()

        # Then stop bot
        logger.info("Stopping bot...")
        await application.updater.stop()
        await application.stop()
        await application.shutdown()

        logger.info("All services stopped successfully")


if __name__ == "__main__":
    asyncio.run(main())

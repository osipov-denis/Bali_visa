"""OCR integration with Telegram File API."""
import logging
from aiogram import Bot
from aiogram.types import Message
from src.ocr.ensemble import OCREnsemble
from src.ocr.tesseract import TesseractEngine
from src.ocr.easyocr import EasyOCREngine
from src.ocr.paddleocr import PaddleOCREngine


logger = logging.getLogger(__name__)


# Initialize OCR ensemble (lazy loading)
_ocr_ensemble = None


def get_ocr_ensemble() -> OCREnsemble:
    """Get or create OCR ensemble instance.

    Returns:
        OCREnsemble instance with 3 engines.
    """
    global _ocr_ensemble

    if _ocr_ensemble is None:
        _ocr_ensemble = OCREnsemble([
            TesseractEngine(),
            EasyOCREngine(),
            PaddleOCREngine()
        ])
        logger.info("OCR ensemble initialized with 3 engines")

    return _ocr_ensemble


async def download_telegram_photo(bot: Bot, file_id: str) -> bytes:
    """Download photo from Telegram File API.

    Args:
        bot: Aiogram Bot instance.
        file_id: Telegram file ID.

    Returns:
        Photo file content as bytes.

    Raises:
        Exception: If download fails.
    """
    try:
        # Get file info
        file = await bot.get_file(file_id)

        # Download file content
        file_path = file.file_path
        file_content = await bot.download_file(file_path)

        logger.info(f"Downloaded photo from Telegram: {file_path}, size: {len(file_content)} bytes")

        return file_content

    except Exception as e:
        logger.error(f"Failed to download photo from Telegram: {e}")
        raise


async def process_passport_with_ocr(bot: Bot, file_id: str):
    """Process passport photo using OCR ensemble.

    Args:
        bot: Aiogram Bot instance.
        file_id: Telegram file ID.

    Returns:
        Extracted passport data or None if failed.
    """
    try:
        # Download photo from Telegram
        image_bytes = await download_telegram_photo(bot, file_id)

        # Process with OCR ensemble
        ocr = get_ocr_ensemble()
        result = await ocr.extract_passport(image_bytes)

        logger.info(f"OCR extraction completed: passport={result.passport_number}, name={result.first_name} {result.last_name}")

        return result

    except Exception as e:
        logger.error(f"OCR processing failed: {e}")
        return None


async def handle_passport_upload(message: Message, state):
    """Handle passport photo upload in onboarding flow.

    Args:
        message: Telegram message with photo.
        state: FSM context.

    Returns:
        Extracted passport data or None if failed.
    """
    # Get bot instance from message
    bot = message.bot

    # Get photo file ID (largest size)
    photo = message.photo[-1]
    file_id = photo.file_id

    # Process with OCR
    result = await process_passport_with_ocr(bot, file_id)

    if result:
        # Store extracted data in FSM
        await state.update_data(
            passport_photo_id=file_id,
            passport_number=result.passport_number,
            first_name=result.first_name,
            last_name=result.last_name,
            date_of_birth=result.date_of_birth,
            nationality=result.nationality
        )
        logger.info(f"Passport data stored for user {message.from_user.id}")
    else:
        logger.warning(f"Failed to extract passport data for user {message.from_user.id}")

    return result

"""
File storage module
"""
import os
import logging
from pathlib import Path
from datetime import datetime

from telegram_bot.config import UPLOADS_DIR

logger = logging.getLogger(__name__)


def get_user_folder(telegram_id: int) -> Path:
    """Get or create user's upload folder"""
    user_folder = UPLOADS_DIR / str(telegram_id)
    user_folder.mkdir(parents=True, exist_ok=True)
    return user_folder


async def save_file(telegram_id: int, file_bytes: bytes, file_type: str, extension: str = "jpg") -> str:
    """
    Save uploaded file to user's folder
    
    Args:
        telegram_id: User's Telegram ID
        file_bytes: File content as bytes
        file_type: Type of file (passport, photo, ticket)
        extension: File extension
        
    Returns:
        str: Path to saved file
    """
    user_folder = get_user_folder(telegram_id)
    
    # Generate filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{file_type}_{timestamp}.{extension}"
    filepath = user_folder / filename
    
    # Save file
    with open(filepath, "wb") as f:
        f.write(file_bytes)
    
    logger.info(f"Saved {file_type} for user {telegram_id}: {filepath}")
    return str(filepath)


def get_user_files(telegram_id: int) -> dict:
    """Get list of user's uploaded files"""
    user_folder = get_user_folder(telegram_id)
    
    files = {
        "passport": [],
        "photo": [],
        "ticket": []
    }
    
    for file in user_folder.iterdir():
        if file.is_file():
            name = file.name.lower()
            if "passport" in name:
                files["passport"].append(str(file))
            elif "photo" in name:
                files["photo"].append(str(file))
            elif "ticket" in name:
                files["ticket"].append(str(file))
    
    return files


def delete_user_files_sync(telegram_id: int) -> int:
    """Delete all user's files (sync version)"""
    user_folder = UPLOADS_DIR / str(telegram_id)
    
    import shutil
    count = 0
    if user_folder.exists():
        # Count files before deleting
        for f in user_folder.iterdir():
            if f.is_file():
                count += 1
        shutil.rmtree(user_folder)
        logger.info(f"Deleted {count} files for user {telegram_id}")
    return count


async def delete_user_files(telegram_id: int) -> int:
    """Delete all user's files (async wrapper)"""
    return delete_user_files_sync(telegram_id)

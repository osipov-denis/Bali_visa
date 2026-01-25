"""
Configuration for Telegram Bot
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)

# Bot configuration
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "8101572294:AAFheGH0vVkJr5_JsKx1XM7s8ncmKyaHD0I")

# Database (PostgreSQL)
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/visa_bot")

# eVisa API Configuration
EVISA_API_URL = os.getenv("EVISA_API_URL", "http://localhost:8000")
EVISA_API_TIMEOUT = float(os.getenv("EVISA_API_TIMEOUT", "300.0"))  # 5 minutes
EVISA_API_MAX_RETRIES = int(os.getenv("EVISA_API_MAX_RETRIES", "2"))

# Storage
UPLOADS_DIR = Path(__file__).parent / "uploads"
UPLOADS_DIR.mkdir(exist_ok=True)

# Photo requirements message
PHOTO_REQUIREMENTS = """
📸 Требования к фото для визы:

• Белый или светлый фон
• Лицо занимает 70-80% кадра
• Прямой взгляд в камеру
• Без головных уборов и очков
• Хорошее освещение, без теней
• Формат: JPG или PNG
• Минимальный размер: 600x600 px
"""

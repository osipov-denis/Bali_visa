"""
Telegram bot command handlers - Implementing 29 User Stories from PRD

User Stories Implemented:
- US-001: Bot Startup and Welcome
- US-002: Mode Selection (Individual vs Group)
- US-003: Passport OCR Scanning
- US-004: Data Confirmation and Editing
- US-005: Country Selection
- US-006: Photo Upload for Visa
- US-007: Flight Ticket Upload
- US-008: Auto-Submit Visa Application
- US-009: Visa Payment
- US-011: Visa Extension
- US-012: Extension History Tracking
- US-013: Visa Status Dashboard
- US-014: Expiration Notifications
- US-016: Group Application Setup
- US-017: Group Participant Management
- US-018: Group Payment
- US-019: View Saved Data
- US-020: Delete Personal Data (GDPR)
- US-027: Language Selection
- US-028: Dummy Ticket Service
- US-029: Support & Help
"""
import logging
import asyncio
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes, ConversationHandler

# Database operations
from telegram_bot.database import (
    get_user, create_or_update_user, delete_user,
    get_passport_data, create_or_update_passport, create_passport_data,
    get_user_visas, create_visa, update_visa,
    get_visa_extensions, create_visa_extension,
    create_group_application, add_group_participant,
    get_user_notifications, acknowledge_notification
)

# Services
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "services"))
from ocr_service import scan_passport_async
from dummy_ticket_service import create_dummy_ticket, TicketProvider

from telegram_bot.evisa_client import submit_visa
from telegram_bot.storage import save_file, delete_user_files
from telegram_bot.config import PHOTO_REQUIREMENTS

logger = logging.getLogger(__name__)

# ============================================================================
# CONSTANTS
# ============================================================================

# File validation
MAX_FILE_SIZE_MB = 10
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
ALLOWED_PHOTO_EXTENSIONS = ['jpg', 'jpeg', 'png', 'pdf']

# OCR confidence thresholds
OCR_CONFIDENCE_EXCELLENT = 90
OCR_CONFIDENCE_GOOD = 70

# Batch application limits
BATCH_MIN_PARTICIPANTS = 2
BATCH_MAX_PARTICIPANTS = 10

# Country codes and mappings
COUNTRY_FLAGS = {
    'ID': ('🇮🇩', 'Indonesia'),
    'IN': ('🇮🇳', 'India'),
    'TH': ('🇹🇭', 'Thailand'),
    'VN': ('🇻🇳', 'Vietnam'),
    'EG': ('🇪🇬', 'Egypt'),
}

# Visa status indicators
VISA_DAYS_SAFE = 15
VISA_DAYS_WARNING = 7

# ============================================================================
# CONVERSATION STATES
# ============================================================================

# Main flow states
(
    # Onboarding
    LANGUAGE_SELECT,
    MODE_SELECT,

    # Individual flow
    PASSPORT_UPLOAD,
    PASSPORT_CONFIRM,
    PASSPORT_EDIT,

    # Country & documents
    COUNTRY_SELECT,
    PHOTO_UPLOAD,
    TICKET_UPLOAD,
    TICKET_CHOICE,
    DUMMY_TICKET_DETAILS,

    # Submission
    SUBMIT_CONFIRM,
    PAYMENT_CONFIRM,

    # Extension
    EXTENSION_TICKET,
    EXTENSION_CONFIRM,

    # Data management
    DATA_DELETE_CONFIRM,

    # Batch mode
    BATCH_COUNT,
    BATCH_PASSPORT_UPLOAD,
    BATCH_REVIEW,
    BATCH_CONFIRM,

    # Settings
    SETTINGS_MENU,

    # Support
    HELP_MENU,
) = range(21)

# ============================================================================
# TRANSLATIONS (i18n)
# ============================================================================

TRANSLATIONS = {
    'en': {
        'welcome_new': """🌴 Welcome to Visa Assistant!

I help you:
• 📸 Apply for visa in 5 minutes
• 🔔 Track visa expiration
• 🔄 Extend visa on time

🌐 Choose language:""",
        'welcome_back': """👋 Welcome back, {name}!

Your active visas:
{visas}

What would you like to do?""",
        'language_set': "✅ Language set to English",
        'mode_select': "👥 Visa application for:",
        'mode_individual': "👤 One person",
        'mode_group': "👨‍👩‍👧‍👦 Family/Group",
        'passport_upload_prompt': """📸 Upload passport photo

Requirements:
• Photo page with your picture
• Good lighting, no glare
• MRZ zone visible (bottom lines)
• Formats: JPG, PNG, PDF (max 10MB)""",
        'ocr_processing': "⏳ Scanning passport...\n\nEstimated: {seconds} seconds remaining",
        'ocr_success': """✅ Passport scanned in {time} sec!

📋 Recognized data:
┌────────────────────────────────┐
│ 👤 Name: {name}
│ 🔢 Passport: {passport_no}
│ 📅 Birth: {dob}
│ 🌍 Nationality: {nationality}
│ ⚧ Gender: {gender}
│ 📅 Valid until: {expiry}
└────────────────────────────────┘

Recognition accuracy: {confidence}% {status}""",
        'confirm': "✅ Confirm",
        'edit': "✏️ Edit",
        'reupload': "📷 Re-upload",
        'country_select_prompt': """🌏 Select destination country

Your nationality: {nationality} (from passport)

Popular destinations:
🇮🇩 Indonesia - $35""",
        'photo_upload_prompt': """📸 Visa Photo

Requirements for {country}:
{requirements}""",
        'ticket_prompt': """✈️ Return Flight Ticket

Visa requires proof of return flight from {country}.

Do you have a ticket?""",
        'ticket_yes': "📄 Yes, upload ticket",
        'ticket_need_help': "❌ No, need help",
        'auto_submit_progress': """🤖 Auto-submitting visa application...

{progress_bar} {percent}%

{status}

Estimated time: {time} minutes
Do not close the bot.""",
        'submit_success': """🎉 Application submitted successfully!

📧 Email: {email}
🔑 Password: ••••••••
   [👁️ Show password]

📝 Application ID: {app_id}

💳 Next step: Pay for visa

⚠️ Save email and password!
   You'll need them to check status on visa website.""",
        'help_text': """❓ Help & Support

📋 *Available Commands:*
• /start - Start new visa application
• /status - View all your visas
• /notifications - View notification history
• /help - Show this help message
• /testnotify - Test notification system (admin)

🔔 *Notifications:*
• You'll receive alerts 15, 7, and 3 days before visa expiry
• Use /notifications to view all past notifications

---

Frequently Asked Questions:
• How long does visa processing take?
• Can I modify application after submission?
• What if my passport expires soon?
• Refund policy

[📖 View FAQ]

---

Need personal assistance?

[💬 Contact Visa Experts]
(Connects to friendly visa agency)""",
        'delete_confirm': """🗑️ Delete All Data

⚠️ Are you sure?

This will permanently delete:
• Personal information
• Uploaded documents
• Visa history
• Notification settings

This action CANNOT be undone!""",
        'delete_success': """✅ Data Deleted

All your data has been permanently removed.

Thank you for using Visa Assistant! 👋

You can restart anytime: /start""",
        'cancel': "❌ Cancel",
        'skip': "⏭ Skip",
        'back': "◀️ Back",
    },
    'ru': {
        'welcome_new': """🌴 Добро пожаловать в Визовый Ассистент!

Я помогу вам:
• 📸 Подать на визу за 5 минут
• 🔔 Отслеживать срок действия визы
• 🔄 Вовремя продлевать визу

🌐 Выберите язык:""",
        'welcome_back': """👋 С возвращением, {name}!

Ваши активные визы:
{visas}

Что вы хотите сделать?""",
        'language_set': "✅ Язык установлен: Русский",
        'mode_select': "👥 Заявка на визу для:",
        'mode_individual': "👤 Один человек",
        'mode_group': "👨‍👩‍👧‍👦 Семья/Группа",
        'passport_upload_prompt': """📸 Загрузите фото паспорта

Требования:
• Страница с вашей фотографией
• Хорошее освещение, без бликов
• Машиночитаемая зона видна (нижние строки)
• Форматы: JPG, PNG, PDF (макс 10МБ)""",
        'ocr_processing': "⏳ Сканирую паспорт...\n\nОсталось примерно: {seconds} секунд",
        'ocr_success': """✅ Паспорт отсканирован за {time} сек!

📋 Распознанные данные:
┌────────────────────────────────┐
│ 👤 Имя: {name}
│ 🔢 Паспорт: {passport_no}
│ 📅 Дата рождения: {dob}
│ 🌍 Гражданство: {nationality}
│ ⚧ Пол: {gender}
│ 📅 Действителен до: {expiry}
└────────────────────────────────┘

Точность распознавания: {confidence}% {status}""",
        'confirm': "✅ Подтвердить",
        'edit': "✏️ Редактировать",
        'reupload': "📷 Загрузить снова",
        'country_select_prompt': """🌏 Выберите страну назначения

Ваше гражданство: {nationality} (из паспорта)

Популярные направления:
🇮🇩 Индонезия - $35""",
        'photo_upload_prompt': """📸 Фото для визы

Требования для {country}:
{requirements}""",
        'ticket_prompt': """✈️ Обратный билет

Для визы требуется подтверждение обратного рейса из {country}.

У вас есть билет?""",
        'ticket_yes': "📄 Да, загрузить билет",
        'ticket_need_help': "❌ Нет, нужна помощь",
        'auto_submit_progress': """🤖 Автоматическая подача заявки...

{progress_bar} {percent}%

{status}

Примерное время: {time} минут
Не закрывайте бот.""",
        'submit_success': """🎉 Заявка успешно подана!

📧 Email: {email}
🔑 Пароль: ••••••••
   [👁️ Показать пароль]

📝 ID заявки: {app_id}

💳 Следующий шаг: Оплатить визу

⚠️ Сохраните email и пароль!
   Они понадобятся для проверки статуса на сайте визы.""",
        'help_text': """❓ Помощь и Поддержка

📋 *Доступные команды:*
• /start - Начать новую заявку на визу
• /status - Посмотреть все ваши визы
• /notifications - Просмотреть историю уведомлений
• /help - Показать эту справку
• /testnotify - Тест системы уведомлений (админ)

🔔 *Уведомления:*
• Вы получите уведомления за 15, 7 и 3 дня до истечения визы
• Используйте /notifications для просмотра всех прошлых уведомлений

---

Часто задаваемые вопросы:
• Сколько времени занимает оформление визы?
• Можно ли изменить заявку после подачи?
• Что делать, если паспорт скоро истекает?
• Политика возврата средств

[📖 Посмотреть FAQ]

---

Нужна персональная помощь?

[💬 Связаться с визовыми экспертами]
(Подключает к партнёрскому визовому агентству)""",
        'delete_confirm': """🗑️ Удалить все данные

⚠️ Вы уверены?

Это безвозвратно удалит:
• Личную информацию
• Загруженные документы
• Историю виз
• Настройки уведомлений

Это действие НЕЛЬЗЯ отменить!""",
        'delete_success': """✅ Данные удалены

Все ваши данные были безвозвратно удалены.

Спасибо за использование Визового Ассистента! 👋

Вы можете начать заново: /start""",
        'cancel': "❌ Отмена",
        'skip': "⏭ Пропустить",
        'back': "◀️ Назад",
    }
}

def get_text(lang: str, key: str, **kwargs) -> str:
    """Get translated text by key

    Args:
        lang: Language code ('en' or 'ru')
        key: Translation key
        **kwargs: Format arguments for the text

    Returns:
        Translated and formatted text
    """
    text = TRANSLATIONS.get(lang, TRANSLATIONS['en']).get(key, key)
    if kwargs:
        return text.format(**kwargs)
    return text

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_user_language(context: ContextTypes.DEFAULT_TYPE, user_id: int) -> str:
    """Get user's preferred language from database or context

    Args:
        context: Bot context
        user_id: Telegram user ID

    Returns:
        Language code ('en' or 'ru')
    """
    # Try context first
    if 'language' in context.user_data:
        return context.user_data['language']

    # Fallback to database
    db_user = get_user(user_id)
    return db_user.language if db_user else 'en'


def is_english_text(text: str) -> bool:
    """Check if text contains English keywords

    Args:
        text: Text to check

    Returns:
        True if text appears to be in English
    """
    english_keywords = ['Yes', 'No', 'Confirm', 'Cancel', 'Edit', 'Skip', 'Back',
                       'Help', 'Settings', 'Delete', 'Change', 'upload']
    return any(keyword in text for keyword in english_keywords)


def get_ocr_status_indicator(confidence: int) -> str:
    """Get status emoji based on OCR confidence score

    Args:
        confidence: Confidence score (0-100)

    Returns:
        Status emoji (✅, ⚠️, or ❌)
    """
    if confidence >= OCR_CONFIDENCE_EXCELLENT:
        return "✅"
    elif confidence >= OCR_CONFIDENCE_GOOD:
        return "⚠️"
    else:
        return "❌"


def get_visa_status_indicator(days_remaining: int) -> str:
    """Get status emoji for visa based on days remaining

    Args:
        days_remaining: Number of days until visa expires

    Returns:
        Status emoji (✅, ⚠️, or 🔴)
    """
    if days_remaining > VISA_DAYS_SAFE:
        return "✅"
    elif days_remaining > VISA_DAYS_WARNING:
        return "⚠️"
    else:
        return "🔴"


async def validate_and_download_file(
    update: Update,
    lang: str,
    max_size_bytes: int = MAX_FILE_SIZE_BYTES
) -> tuple[Optional[bytes], Optional[str], Optional[str]]:
    """Validate and download a file from Telegram message

    Args:
        update: Telegram update object
        lang: User language code
        max_size_bytes: Maximum allowed file size in bytes

    Returns:
        Tuple of (file_bytes, file_id, extension) or (None, None, None) if invalid
    """
    if not update.message:
        return None, None, None

    # Handle photo
    if update.message.photo:
        file = await update.message.photo[-1].get_file()
        file_id = update.message.photo[-1].file_id
        file_bytes = await file.download_as_bytearray()
        return bytes(file_bytes), file_id, "jpg"

    # Handle document
    elif update.message.document:
        # Validate file size
        if update.message.document.file_size > max_size_bytes:
            return None, None, None

        file = await update.message.document.get_file()
        file_id = update.message.document.file_id
        file_name = update.message.document.file_name
        file_bytes = await file.download_as_bytearray()

        # Extract extension
        extension = file_name.split(".")[-1].lower() if "." in file_name else "pdf"
        return bytes(file_bytes), file_id, extension

    else:
        return None, None, None


def get_country_info(country_code: str) -> tuple[str, str]:
    """Get country flag and name from country code

    Args:
        country_code: ISO country code (e.g., 'ID', 'IN')

    Returns:
        Tuple of (flag_emoji, country_name)
    """
    return COUNTRY_FLAGS.get(country_code, ('🌍', country_code))

# ============================================================================
# KEYBOARD BUILDERS
# ============================================================================

def get_language_keyboard():
    """Language selection keyboard"""
    keyboard = [
        [KeyboardButton("🇷🇺 Русский"), KeyboardButton("🇬🇧 English")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)

def get_mode_keyboard(lang: str = 'en'):
    """Mode selection keyboard (individual vs group)"""
    keyboard = [
        [KeyboardButton(get_text(lang, 'mode_individual'))],
        [KeyboardButton(get_text(lang, 'mode_group'))]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)

def get_confirm_keyboard(lang: str = 'en'):
    """Confirmation keyboard with Confirm/Edit/Re-upload options"""
    keyboard = [
        [KeyboardButton(get_text(lang, 'confirm'))],
        [KeyboardButton(get_text(lang, 'edit')), KeyboardButton(get_text(lang, 'reupload'))],
        [KeyboardButton(get_text(lang, 'cancel'))]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_cancel_keyboard(lang: str = 'en'):
    """Simple cancel keyboard"""
    keyboard = [[KeyboardButton(get_text(lang, 'cancel'))]]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_skip_cancel_keyboard(lang: str = 'en'):
    """Skip and cancel keyboard"""
    keyboard = [
        [KeyboardButton(get_text(lang, 'skip'))],
        [KeyboardButton(get_text(lang, 'cancel'))]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_main_menu_keyboard(lang: str = 'en', has_active_visa: bool = False):
    """Main menu keyboard"""
    keyboard = [
        [KeyboardButton("🚀 Новая виза" if lang == 'ru' else "🚀 New Visa")],
        [KeyboardButton("📊 Мой статус" if lang == 'ru' else "📊 My Status"),
         KeyboardButton("⚙️ Настройки" if lang == 'ru' else "⚙️ Settings")],
    ]

    if has_active_visa:
        keyboard.insert(1, [KeyboardButton("🔄 Продлить визу" if lang == 'ru' else "🔄 Extend Visa")])

    keyboard.append([KeyboardButton("❓ Помощь" if lang == 'ru' else "❓ Help")])

    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_country_keyboard(lang: str = 'en', nationality: str = 'RUS'):
    """Country selection keyboard based on nationality"""
    # Countries available for Russian citizens (MVP)
    countries = [
        ("🇮🇩 Indonesia", "$35", "indonesia"),
        # Future: India, Thailand, Vietnam, Egypt
    ]

    keyboard = []
    for country_name, price, country_code in countries:
        button_text = f"{country_name} - {price}"
        keyboard.append([KeyboardButton(button_text)])

    keyboard.append([KeyboardButton(get_text(lang, 'cancel'))])

    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)

def get_ticket_choice_keyboard(lang: str = 'en'):
    """Ticket upload choice keyboard"""
    keyboard = [
        [KeyboardButton(get_text(lang, 'ticket_yes'))],
        [KeyboardButton(get_text(lang, 'ticket_need_help'))],
        [KeyboardButton(get_text(lang, 'cancel'))]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)

def get_yes_no_keyboard(lang: str = 'en'):
    """Yes/No confirmation keyboard"""
    keyboard = [
        [KeyboardButton("✅ Да" if lang == 'ru' else "✅ Yes"),
         KeyboardButton("❌ Нет" if lang == 'ru' else "❌ No")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)

# ============================================================================
# US-001: Bot Startup and Welcome
# ============================================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-001: Handle /start command

    Functional:
    - New user: Show welcome + language selection
    - Returning user: Show "Welcome back" + active visas + main menu

    Technical:
    - Create user record in PostgreSQL
    - Check for existing visas
    - Response time: ≤ 2 seconds

    Args:
        update: Telegram update object
        context: Bot context

    Returns:
        Next conversation state
    """
    user = update.effective_user
    logger.info(f"User {user.id} started the bot")

    # Get or create user
    db_user = get_user(user.id)

    if not db_user:
        # New user - create record
        create_or_update_user(
            telegram_id=user.id,
            username=user.username
        )

        # Show language selection
        await update.message.reply_text(
            get_text('en', 'welcome_new'),
            reply_markup=get_language_keyboard()
        )
        return LANGUAGE_SELECT
    else:
        # Returning user - stay in conversation to handle menu interactions
        lang = db_user.language if db_user else 'en'

        # Store language in context for later use
        context.user_data['language'] = lang

        # Get active visas
        visas = get_user_visas(user.id)

        if visas:
            visa_list = []
            for visa in visas:
                days_left = visa.days_remaining or 0
                flag, country_name = get_country_info(visa.country_code)
                visa_list.append(f"• {flag} {country_name}: {days_left} days left ✅")
            visas_text = "\n".join(visa_list)
        else:
            visas_text = "• No active visas"

        await update.message.reply_text(
            get_text(lang, 'welcome_back', name=user.first_name, visas=visas_text),
            parse_mode="Markdown",
            reply_markup=get_main_menu_keyboard(lang, bool(visas))
        )
        # Return to a special state that allows menu interactions but not photo uploads yet
        # This keeps conversation alive so button presses work
        return HELP_MENU  # Use HELP_MENU as a "main menu" state

# ============================================================================
# US-027: Language Selection
# ============================================================================

async def language_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-027: Handle language selection

    Functional:
    - User selects Russian or English
    - Language saved permanently
    - All subsequent messages in selected language
    """
    text = update.message.text
    user_id = update.effective_user.id

    # Determine language from button text
    if "Русский" in text or "🇷🇺" in text:
        lang = 'ru'
    elif "English" in text or "🇬🇧" in text:
        lang = 'en'
    else:
        # Invalid choice
        await update.message.reply_text(
            "Please select a language:",
            reply_markup=get_language_keyboard()
        )
        return LANGUAGE_SELECT

    # Save language preference
    create_or_update_user(telegram_id=user_id, language=lang)
    context.user_data['language'] = lang

    # Confirm and proceed to mode selection
    await update.message.reply_text(
        get_text(lang, 'language_set'),
        reply_markup=ReplyKeyboardRemove()
    )

    await update.message.reply_text(
        get_text(lang, 'mode_select'),
        reply_markup=get_mode_keyboard(lang)
    )

    return MODE_SELECT

# ============================================================================
# US-002: Mode Selection (Individual vs Group)
# ============================================================================

async def mode_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-002: Handle mode selection

    Functional:
    - Individual: Single passport upload
    - Group: Batch mode (2-10 people)
    """
    text = update.message.text
    lang = context.user_data.get('language', 'en')

    # Fixed: Match actual button text including emoji
    if "One person" in text or "Один человек" in text or "👤" in text:
        context.user_data['mode'] = 'individual'
        return await passport_upload_prompt(update, context)

    elif "Family" in text or "Group" in text or "Семья" in text or "Группа" in text or "👨‍👩‍👧‍👦" in text:
        context.user_data['mode'] = 'group'
        return await batch_mode_start(update, context)

    else:
        await update.message.reply_text(
            get_text(lang, 'mode_select'),
            reply_markup=get_mode_keyboard(lang)
        )
        return MODE_SELECT

# ============================================================================
# US-003: Passport OCR Scanning
# ============================================================================

async def passport_upload_prompt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show passport upload instructions"""
    lang = context.user_data.get('language', 'en')

    await update.message.reply_text(
        get_text(lang, 'passport_upload_prompt'),
        parse_mode="Markdown",
        reply_markup=get_cancel_keyboard(lang)
    )

    return PASSPORT_UPLOAD

async def passport_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-003: Handle passport upload and OCR processing

    Functional:
    - Accept JPG, PNG, PDF (max 10MB)
    - Process with 3 OCR engines in ≤20 seconds
    - Show progress bar with status
    - Display extracted data with confidence score

    Technical:
    - Async OCR via services/ocr_service.py
    - Redis caching for repeat uploads
    - Prometheus metrics

    Args:
        update: Telegram update object
        context: Bot context

    Returns:
        Next conversation state
    """
    lang = get_user_language(context, update.effective_user.id)
    user_id = update.effective_user.id

    # Check for cancel
    if update.message.text and get_text(lang, 'cancel') in update.message.text:
        await update.message.reply_text(
            "Cancelled." if lang == 'en' else "Отменено.",
            reply_markup=get_main_menu_keyboard(lang)
        )
        return ConversationHandler.END

    # Check document file size BEFORE downloading
    if update.message.document and update.message.document.file_size > MAX_FILE_SIZE_BYTES:
        await update.message.reply_text(
            f"❌ File too large. Max size: {MAX_FILE_SIZE_MB}MB" if lang == 'en'
            else f"❌ Файл слишком большой. Макс размер: {MAX_FILE_SIZE_MB}МБ",
            reply_markup=get_cancel_keyboard(lang)
        )
        return PASSPORT_UPLOAD

    # Validate and download file
    file_bytes, file_id, extension = await validate_and_download_file(update, lang)

    if not file_bytes:
        await update.message.reply_text(
            "❌ Please send a photo or PDF file" if lang == 'en' else "❌ Пожалуйста, отправьте фото или PDF файл",
            reply_markup=get_cancel_keyboard(lang)
        )
        return PASSPORT_UPLOAD

    # Download and save file
    filepath = await save_file(
        telegram_id=user_id,
        file_bytes=file_bytes,
        file_type="passport",
        extension=extension
    )

    # Show processing message
    processing_msg = await update.message.reply_text(
        get_text(lang, 'ocr_processing', seconds=20)
    )

    # Run OCR asynchronously
    start_time = asyncio.get_event_loop().time()
    try:
        result = await scan_passport_async(str(filepath), file_id=file_id)

        processing_time = asyncio.get_event_loop().time() - start_time

        # Extract passport data
        passport_data = result.get('final', {})
        confidence = int(passport_data.get('confidence', 0) * 100)

        # Get status indicator
        status = get_ocr_status_indicator(confidence)

        # Store in context for confirmation step
        context.user_data['passport_data'] = {
            'full_name': passport_data.get('full_name', 'Unknown'),
            'passport_number': passport_data.get('passport_number', 'Unknown'),
            'date_of_birth': passport_data.get('date_of_birth', 'Unknown'),
            'nationality': passport_data.get('nationality', 'Unknown'),
            'sex': passport_data.get('sex', 'Unknown'),
            'expiry_date': passport_data.get('expiry_date', 'Unknown'),
            'confidence': confidence,
            'file_path': str(filepath),
            'file_id': file_id
        }

        # Delete processing message
        await processing_msg.delete()

        # Show OCR results
        await update.message.reply_text(
            get_text(lang, 'ocr_success',
                time=int(processing_time),
                name=passport_data.get('full_name', 'Unknown'),
                passport_no=passport_data.get('passport_number', 'Unknown'),
                dob=passport_data.get('date_of_birth', 'Unknown'),
                nationality=passport_data.get('nationality', 'Unknown'),
                gender=passport_data.get('sex', 'Unknown'),
                expiry=passport_data.get('expiry_date', 'Unknown'),
                confidence=confidence,
                status=status
            ),
            parse_mode="Markdown",
            reply_markup=get_confirm_keyboard(lang)
        )

        return PASSPORT_CONFIRM

    except Exception as e:
        logger.error(f"OCR error: {e}")
        await processing_msg.delete()

        await update.message.reply_text(
            f"⚠️ OCR processing failed. Please try again or enter data manually.\n\nError: {str(e)}" if lang == 'en'
            else f"⚠️ Ошибка обработки OCR. Попробуйте снова или введите данные вручную.\n\nОшибка: {str(e)}",
            reply_markup=get_cancel_keyboard(lang)
        )

        return PASSPORT_UPLOAD

# ============================================================================
# US-004: Data Confirmation and Editing
# ============================================================================

async def passport_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-004: Handle passport data confirmation

    Functional:
    - Confirm: Save to database, proceed to country selection
    - Edit: Show inline editor for each field
    - Re-upload: Return to upload step
    """
    text = update.message.text
    lang = context.user_data.get('language', 'en')
    user_id = update.effective_user.id

    if get_text(lang, 'confirm') in text or "Подтвердить" in text:
        # Save passport data to database
        passport_data = context.user_data.get('passport_data', {})

        create_or_update_passport(
            user_id=user_id,
            full_name=passport_data.get('full_name'),
            passport_number=passport_data.get('passport_number'),
            date_of_birth=passport_data.get('date_of_birth'),
            nationality=passport_data.get('nationality'),
            sex=passport_data.get('sex'),
            expiry_date=passport_data.get('expiry_date'),
            passport_photo_file_id=passport_data.get('file_id'),
            ocr_confidence=passport_data.get('confidence', 0) / 100.0
        )

        await update.message.reply_text(
            "✅ Passport data saved!" if lang == 'en' else "✅ Данные паспорта сохранены!",
            reply_markup=ReplyKeyboardRemove()
        )

        # Proceed to country selection
        return await country_select_prompt(update, context)

    elif get_text(lang, 'edit') in text or "Редактировать" in text:
        # TODO: Implement inline editing (future enhancement)
        await update.message.reply_text(
            "Editing feature coming soon. Please re-upload if data is incorrect." if lang == 'en'
            else "Функция редактирования скоро будет доступна. Пожалуйста, загрузите снова, если данные неверны.",
            reply_markup=get_confirm_keyboard(lang)
        )
        return PASSPORT_CONFIRM

    elif get_text(lang, 'reupload') in text or "Загрузить снова" in text:
        # Return to upload step
        return await passport_upload_prompt(update, context)

    elif get_text(lang, 'cancel') in text or "Отмена" in text:
        await update.message.reply_text(
            "Cancelled." if lang == 'en' else "Отменено.",
            reply_markup=get_main_menu_keyboard(lang)
        )
        return ConversationHandler.END

    else:
        await update.message.reply_text(
            "Please choose an option:" if lang == 'en' else "Пожалуйста, выберите опцию:",
            reply_markup=get_confirm_keyboard(lang)
        )
        return PASSPORT_CONFIRM

# ============================================================================
# US-005: Country Selection
# ============================================================================

async def country_select_prompt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show country selection"""
    lang = context.user_data.get('language', 'en')
    passport_data = context.user_data.get('passport_data', {})
    nationality = passport_data.get('nationality', 'Unknown')

    await update.message.reply_text(
        get_text(lang, 'country_select_prompt', nationality=nationality),
        parse_mode="Markdown",
        reply_markup=get_country_keyboard(lang, nationality)
    )

    return COUNTRY_SELECT

async def country_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-005: Handle country selection

    Functional:
    - Filter countries by nationality
    - Show auto-processing badge and price
    - Proceed to visa-specific flow
    """
    text = update.message.text
    lang = context.user_data.get('language', 'en')

    if get_text(lang, 'cancel') in text or "Отмена" in text:
        await update.message.reply_text(
            "Cancelled." if lang == 'en' else "Отменено.",
            reply_markup=get_main_menu_keyboard(lang)
        )
        return ConversationHandler.END

    # Parse country from button text
    if "Indonesia" in text or "Индонезия" in text:
        context.user_data['country'] = 'indonesia'
        context.user_data['visa_type'] = 'B211A'
        context.user_data['visa_price'] = 35

        # Proceed to photo upload
        return await photo_upload_prompt(update, context)
    else:
        await update.message.reply_text(
            "Please select a country from the menu:" if lang == 'en' else "Пожалуйста, выберите страну из меню:",
            reply_markup=get_country_keyboard(lang)
        )
        return COUNTRY_SELECT

# ============================================================================
# US-006: Photo Upload for Visa
# ============================================================================

async def photo_upload_prompt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show photo upload requirements"""
    lang = context.user_data.get('language', 'en')
    country = context.user_data.get('country', 'Indonesia')

    await update.message.reply_text(
        get_text(lang, 'photo_upload_prompt', country=country.title(), requirements=PHOTO_REQUIREMENTS),
        parse_mode="Markdown",
        reply_markup=get_skip_cancel_keyboard(lang)
    )

    return PHOTO_UPLOAD

async def photo_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-006: Handle visa photo upload

    Functional:
    - Validate photo (white background, face size, resolution)
    - Save to storage
    - Proceed to ticket upload

    Technical:
    - Basic validation (file type, size)
    - Advanced validation (face detection) is optional for MVP

    Args:
        update: Telegram update object
        context: Bot context

    Returns:
        Next conversation state
    """
    lang = get_user_language(context, update.effective_user.id)
    user_id = update.effective_user.id

    # Check for skip/cancel
    if update.message.text:
        if get_text(lang, 'skip') in update.message.text or "Пропустить" in update.message.text:
            # Skip photo (optional for some visas)
            return await ticket_upload_prompt(update, context)
        elif get_text(lang, 'cancel') in update.message.text or "Отмена" in update.message.text:
            await update.message.reply_text(
                "Cancelled." if lang == 'en' else "Отменено.",
                reply_markup=get_main_menu_keyboard(lang)
            )
            return ConversationHandler.END

    # Validate photo
    if not update.message.photo:
        await update.message.reply_text(
            "❌ Please send a photo" if lang == 'en' else "❌ Пожалуйста, отправьте фото",
            reply_markup=get_skip_cancel_keyboard(lang)
        )
        return PHOTO_UPLOAD

    # Download and save
    file = await update.message.photo[-1].get_file()
    file_id = update.message.photo[-1].file_id
    file_bytes = await file.download_as_bytearray()

    filepath = await save_file(
        telegram_id=user_id,
        file_bytes=bytes(file_bytes),
        file_type="photo",
        extension="jpg"
    )

    # Store file_id for later use
    context.user_data['visa_photo_file_id'] = file_id

    await update.message.reply_text(
        "✅ Photo saved!" if lang == 'en' else "✅ Фото сохранено!"
    )

    # Proceed to ticket upload
    return await ticket_upload_prompt(update, context)

# ============================================================================
# US-007 & US-028: Flight Ticket Upload / Dummy Ticket Service
# ============================================================================

async def ticket_upload_prompt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show ticket upload options"""
    lang = context.user_data.get('language', 'en')
    country = context.user_data.get('country', 'Indonesia')

    await update.message.reply_text(
        get_text(lang, 'ticket_prompt', country=country.title()),
        parse_mode="Markdown",
        reply_markup=get_ticket_choice_keyboard(lang)
    )

    return TICKET_CHOICE

async def ticket_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle ticket choice (upload or get dummy ticket)"""
    text = update.message.text
    lang = context.user_data.get('language', 'en')

    if "Yes" in text or "Да" in text or "upload" in text.lower() or "загрузить" in text.lower():
        # User has a ticket - proceed to upload
        await update.message.reply_text(
            "📄 Please upload your return flight ticket (PDF or photo):" if lang == 'en'
            else "📄 Пожалуйста, загрузите ваш обратный билет (PDF или фото):",
            reply_markup=get_cancel_keyboard(lang)
        )
        return TICKET_UPLOAD

    elif "No" in text or "Нет" in text or "help" in text.lower() or "помощь" in text.lower():
        # User needs dummy ticket - proceed to dummy ticket flow
        await update.message.reply_text(
            "📅 When do you plan to leave the country? Enter date (YYYY-MM-DD):" if lang == 'en'
            else "📅 Когда вы планируете покинуть страну? Введите дату (ГГГГ-ММ-ДД):",
            reply_markup=get_cancel_keyboard(lang)
        )
        return DUMMY_TICKET_DETAILS

    else:
        await update.message.reply_text(
            "Please choose an option:" if lang == 'en' else "Пожалуйста, выберите опцию:",
            reply_markup=get_ticket_choice_keyboard(lang)
        )
        return TICKET_CHOICE

async def dummy_ticket_details(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-028: Dummy Ticket Service

    Handle departure date input and create dummy ticket booking.

    Args:
        update: Telegram update object
        context: Bot context

    Returns:
        Next conversation state
    """
    lang = get_user_language(context, update.effective_user.id)
    user_id = update.effective_user.id
    departure_date_input = update.message.text.strip()

    # Check for cancel
    if get_text(lang, 'cancel') in departure_date_input or "Отмена" in departure_date_input:
        await update.message.reply_text(
            "Cancelled. Going back to ticket upload." if lang == 'en' else "Отменено. Возврат к загрузке билета.",
            reply_markup=get_ticket_choice_keyboard(lang)
        )
        return TICKET_CHOICE

    # Validate date format
    try:
        departure_date = datetime.strptime(departure_date_input, "%Y-%m-%d")

        # Validate date is in future
        if departure_date.date() <= datetime.now().date():
            await update.message.reply_text(
                "❌ Departure date must be in the future. Please try again (YYYY-MM-DD):" if lang == 'en'
                else "❌ Дата вылета должна быть в будущем. Попробуйте снова (ГГГГ-ММ-ДД):",
                reply_markup=get_cancel_keyboard(lang)
            )
            return DUMMY_TICKET_DETAILS

        # Get passport data
        passport_data = context.user_data.get('passport_data', {})
        user = get_user(user_id)

        if not passport_data or not user:
            await update.message.reply_text(
                "❌ Passport data not found. Please restart the application process." if lang == 'en'
                else "❌ Данные паспорта не найдены. Пожалуйста, начните процесс заново.",
                reply_markup=get_main_menu_keyboard(lang)
            )
            return ConversationHandler.END

        # Show progress
        progress_msg = await update.message.reply_text(
            "⏳ Creating dummy ticket booking..." if lang == 'en'
            else "⏳ Создаём заявку на временный билет..."
        )

        # Get country info
        country = context.user_data.get('country', 'Indonesia')

        # Set default departure/arrival cities based on country
        if country.lower() == 'indonesia':
            departure_city = "Denpasar, Indonesia"
            departure_airport = "DPS"
        else:
            departure_city = f"{country}"
            departure_airport = "XXX"  # Generic

        # Default arrival (Singapore is common destination from Indonesia)
        arrival_city = "Singapore"
        arrival_airport = "SIN"

        # Create dummy ticket booking
        response = await create_dummy_ticket(
            full_name=passport_data.get('full_name', 'Unknown'),
            passport_number=passport_data.get('passport_number', 'Unknown'),
            nationality=passport_data.get('nationality', 'Unknown'),
            date_of_birth=passport_data.get('date_of_birth', '1990-01-01'),
            departure_date=departure_date_input,
            email=user.get('email', f"user{user_id}@temporary.com"),
            departure_city=departure_city,
            departure_airport=departure_airport,
            arrival_city=arrival_city,
            arrival_airport=arrival_airport,
            provider=TicketProvider.MANUAL_ORDER
        )

        # Delete progress message
        await progress_msg.delete()

        if response.success:
            # Format message for user
            message = f"""✅ Dummy Ticket Booking Created

📋 Booking Reference: {response.booking_reference}

👤 Passenger: {passport_data.get('full_name', 'Unknown')}
🔢 Passport: {passport_data.get('passport_number', 'Unknown')}

✈️ Flight Details:
• From: {departure_city} ({departure_airport})
• To: {arrival_city} ({arrival_airport})
• Date: {departure_date_input}

💰 Cost: ${response.payment_amount} USD
⏱️ Validity: {response.validity_hours} hours

📝 Next Steps:
1. Visit a dummy ticket service:
   • OnwardTicket.com (recommended)
   • BestOnwardTicket.com

2. Enter the details above when ordering

3. Upload the ticket PDF when received

⏱️ Tickets are usually delivered within 5-30 minutes

When you receive your ticket, upload it below:""" if lang == 'en' else f"""✅ Заявка на временный билет создана

📋 Номер бронирования: {response.booking_reference}

👤 Пассажир: {passport_data.get('full_name', 'Unknown')}
🔢 Паспорт: {passport_data.get('passport_number', 'Unknown')}

✈️ Детали рейса:
• Откуда: {departure_city} ({departure_airport})
• Куда: {arrival_city} ({arrival_airport})
• Дата: {departure_date_input}

💰 Стоимость: ${response.payment_amount} USD
⏱️ Срок действия: {response.validity_hours} часов

📝 Следующие шаги:
1. Посетите сервис временных билетов:
   • OnwardTicket.com (рекомендуется)
   • BestOnwardTicket.com

2. Введите детали выше при заказе

3. Загрузите PDF билета когда получите

⏱️ Билеты обычно приходят в течение 5-30 минут

Когда получите билет, загрузите его ниже:"""

            # Store booking reference
            context.user_data['dummy_ticket_booking_ref'] = response.booking_reference

            await update.message.reply_text(
                message,
                reply_markup=get_cancel_keyboard(lang)
            )

            # Proceed to ticket upload
            return TICKET_UPLOAD

        else:
            # Error creating booking
            await update.message.reply_text(
                f"❌ Failed to create dummy ticket booking: {response.message}\n\n"
                f"Please try again or upload your own ticket." if lang == 'en'
                else f"❌ Не удалось создать заявку: {response.message}\n\n"
                f"Попробуйте снова или загрузите свой билет.",
                reply_markup=get_ticket_choice_keyboard(lang)
            )
            return TICKET_CHOICE

    except ValueError:
        # Invalid date format
        await update.message.reply_text(
            "❌ Invalid date format. Please use YYYY-MM-DD (e.g., 2026-03-15):" if lang == 'en'
            else "❌ Неверный формат даты. Используйте ГГГГ-ММ-ДД (например, 2026-03-15):",
            reply_markup=get_cancel_keyboard(lang)
        )
        return DUMMY_TICKET_DETAILS

async def ticket_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-007: Handle ticket upload

    Functional:
    - Accept PDF, JPG, PNG
    - Basic validation (file readable, contains date patterns)
    - Save and proceed to submission

    Args:
        update: Telegram update object
        context: Bot context

    Returns:
        Next conversation state
    """
    lang = get_user_language(context, update.effective_user.id)
    user_id = update.effective_user.id

    # Check for cancel
    if update.message.text and (get_text(lang, 'cancel') in update.message.text or "Отмена" in update.message.text):
        await update.message.reply_text(
            "Cancelled." if lang == 'en' else "Отменено.",
            reply_markup=get_main_menu_keyboard(lang)
        )
        return ConversationHandler.END

    # Validate and download file
    file_bytes, file_id, extension = await validate_and_download_file(update, lang)

    if not file_bytes:
        await update.message.reply_text(
            "❌ Please send a photo or PDF file" if lang == 'en' else "❌ Пожалуйста, отправьте фото или PDF файл",
            reply_markup=get_cancel_keyboard(lang)
        )
        return TICKET_UPLOAD

    # Save file
    filepath = await save_file(
        telegram_id=user_id,
        file_bytes=file_bytes,
        file_type="ticket",
        extension=extension
    )

    # Store file_id
    context.user_data['ticket_file_id'] = file_id

    await update.message.reply_text(
        "✅ Ticket saved!" if lang == 'en' else "✅ Билет сохранён!"
    )

    # Proceed to submission confirmation
    return await submit_confirm_prompt(update, context)

# ============================================================================
# US-008: Auto-Submit Visa Application
# ============================================================================

async def submit_confirm_prompt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show submission confirmation"""
    lang = context.user_data.get('language', 'en')

    summary = "📋 Application Summary:\n\n"
    passport_data = context.user_data.get('passport_data', {})
    summary += f"👤 Name: {passport_data.get('full_name', 'Unknown')}\n"
    summary += f"🔢 Passport: {passport_data.get('passport_number', 'Unknown')}\n"
    summary += f"🌍 Destination: {context.user_data.get('country', 'Unknown').title()}\n"
    summary += f"💰 Visa cost: ${context.user_data.get('visa_price', 0)}\n\n"

    summary += "Ready to submit?\n\n"
    summary += "The bot will automatically:\n" if lang == 'en' else "Бот автоматически:\n"
    summary += "• Create temporary email\n" if lang == 'en' else "• Создаст временный email\n"
    summary += "• Fill all forms\n" if lang == 'en' else "• Заполнит все формы\n"
    summary += "• Solve CAPTCHAs\n" if lang == 'en' else "• Решит капчи\n"
    summary += "• Upload documents\n" if lang == 'en' else "• Загрузит документы\n"
    summary += "• Submit application\n\n" if lang == 'en' else "• Подаст заявку\n\n"
    summary += "This takes 2-5 minutes." if lang == 'en' else "Это займёт 2-5 минут."

    await update.message.reply_text(
        summary,
        parse_mode="Markdown",
        reply_markup=get_yes_no_keyboard(lang)
    )

    return SUBMIT_CONFIRM

async def submit_application(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-008: Handle visa application submission

    Functional:
    - Call eVisa API service
    - Show real-time progress
    - Create temporary email
    - Auto-fill forms and solve CAPTCHA
    - Return payment link and credentials

    Technical:
    - Uses evisa_client.py to call FastAPI service
    - Playwright automation runs on separate service
    - Processing time: 2-5 minutes (P95)
    - Retry logic: up to 2 attempts

    Args:
        update: Telegram update object
        context: Bot context

    Returns:
        Next conversation state
    """
    text = update.message.text
    lang = get_user_language(context, update.effective_user.id)
    user_id = update.effective_user.id

    if "Yes" not in text and "Да" not in text:
        await update.message.reply_text(
            "Cancelled." if lang == 'en' else "Отменено.",
            reply_markup=get_main_menu_keyboard(lang)
        )
        return ConversationHandler.END

    # Show progress message
    progress_msg = await update.message.reply_text(
        get_text(lang, 'auto_submit_progress',
            progress_bar="████░░░░░░░░░░░░░░░░",
            percent=20,
            status="⏳ Creating account..." if lang == 'en' else "⏳ Создание аккаунта...",
            time=4
        ),
        reply_markup=ReplyKeyboardRemove()
    )

    try:
        # Prepare data for submission
        passport_data = context.user_data.get('passport_data', {})

        submission_data = {
            'full_name': passport_data.get('full_name'),
            'passport_number': passport_data.get('passport_number'),
            'date_of_birth': passport_data.get('date_of_birth'),
            'nationality': passport_data.get('nationality'),
            'sex': passport_data.get('sex'),
            'passport_expiry': passport_data.get('expiry_date'),
            'visa_photo_file_id': context.user_data.get('visa_photo_file_id'),
            'ticket_file_id': context.user_data.get('ticket_file_id'),
            'passport_photo_file_id': passport_data.get('file_id'),
            'country': context.user_data.get('country'),
            'visa_type': context.user_data.get('visa_type'),
        }

        # Call eVisa API service
        result = await submit_visa(**submission_data)

        # Update progress
        await progress_msg.edit_text(
            get_text(lang, 'auto_submit_progress',
                progress_bar="████████████████████",
                percent=100,
                status="✅ Application submitted!" if lang == 'en' else "✅ Заявка подана!",
                time=0
            )
        )

        # Save visa to database
        create_visa(
            user_id=user_id,
            country=context.user_data.get('country'),
            visa_type=context.user_data.get('visa_type'),
            status='pending',
            application_id=result.get('application_id'),
            email=result.get('email'),
            password_encrypted=result.get('password'),  # Will be encrypted by database layer
            payment_url=result.get('payment_url')
        )

        # Show success message
        await update.message.reply_text(
            get_text(lang, 'submit_success',
                email=result.get('email', 'N/A'),
                app_id=result.get('application_id', 'N/A')
            ),
            parse_mode="Markdown"
        )

        # Show payment button
        await update.message.reply_text(
            f"💳 Payment link: {result.get('payment_url', 'N/A')}\n\n" +
            ("Click to pay for your visa." if lang == 'en' else "Нажмите, чтобы оплатить визу."),
            reply_markup=get_main_menu_keyboard(lang)
        )

        return ConversationHandler.END

    except Exception as e:
        logger.error(f"Submission error: {e}")

        await progress_msg.edit_text(
            f"❌ Submission failed: {str(e)}\n\n" +
            ("Please try again or contact support." if lang == 'en' else "Пожалуйста, попробуйте снова или свяжитесь с поддержкой.")
        )

        await update.message.reply_text(
            "You can retry or cancel:" if lang == 'en' else "Вы можете повторить или отменить:",
            reply_markup=get_yes_no_keyboard(lang)
        )

        return SUBMIT_CONFIRM

# ============================================================================
# US-016-018: Batch Mode (Group Applications)
# ============================================================================

async def batch_mode_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-016: Start batch mode

    Functional:
    - Ask "How many people?" (2-10)
    - Create group session
    - Guide through uploading passports for each participant
    """
    lang = context.user_data.get('language', 'en')

    await update.message.reply_text(
        """👨‍👩‍👧‍👦 Group Visa Application

How many people in your group?

Please enter a number (2-10):""" if lang == 'en'
        else """👨‍👩‍👧‍👦 Групповая заявка на визу

Сколько человек в вашей группе?

Пожалуйста, введите число (2-10):""",
        reply_markup=get_cancel_keyboard(lang)
    )

    return BATCH_COUNT


async def batch_count_receive(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-016: Receive participant count and start batch collection

    Functional:
    - Validate count (2-10)
    - Create group application in database
    - Start collecting passports for each participant

    Args:
        update: Telegram update object
        context: Bot context

    Returns:
        Next conversation state
    """
    user_id = update.effective_user.id
    lang = get_user_language(context, user_id)
    text = update.message.text

    try:
        count = int(text)
        if count < BATCH_MIN_PARTICIPANTS or count > BATCH_MAX_PARTICIPANTS:
            raise ValueError(f"Count must be between {BATCH_MIN_PARTICIPANTS} and {BATCH_MAX_PARTICIPANTS}")
    except (ValueError, TypeError):
        await update.message.reply_text(
            f"❌ Please enter a valid number between {BATCH_MIN_PARTICIPANTS} and {BATCH_MAX_PARTICIPANTS}:" if lang == 'en'
            else f"❌ Пожалуйста, введите число от {BATCH_MIN_PARTICIPANTS} до {BATCH_MAX_PARTICIPANTS}:",
            reply_markup=get_cancel_keyboard(lang)
        )
        return BATCH_COUNT

    # Create group application
    group = create_group_application(
        telegram_id=user_id,
        participant_count=count
    )

    # Store group info in context
    context.user_data['batch_group_id'] = str(group.group_id)
    context.user_data['batch_total_count'] = count
    context.user_data['batch_current_index'] = 1
    context.user_data['batch_participants'] = []

    await update.message.reply_text(
        f"""✅ Group application for {count} people created!

📸 Upload passport for participant 1/{count}

Requirements:
• Photo page with picture
• Good lighting, no glare
• MRZ zone visible (bottom lines)
• Formats: JPG, PNG, PDF (max {MAX_FILE_SIZE_MB}MB)""" if lang == 'en'
        else f"""✅ Групповая заявка на {count} человек создана!

📸 Загрузите паспорт участника 1/{count}

Требования:
• Страница с фото
• Хорошее освещение
• Видна зона MRZ (нижние строки)
• Форматы: JPG, PNG, PDF (макс {MAX_FILE_SIZE_MB}МБ)""",
        reply_markup=get_cancel_keyboard(lang)
    )

    return BATCH_PASSPORT_UPLOAD


async def batch_passport_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-017: Handle batch passport uploads

    Functional:
    - Accept passport photo for current participant
    - Run OCR on passport
    - Show recognized data
    - Allow confirm/edit/re-upload
    - Move to next participant

    Args:
        update: Telegram update object
        context: Bot context

    Returns:
        Next conversation state
    """
    user_id = update.effective_user.id
    lang = get_user_language(context, user_id)

    current_index = context.user_data.get('batch_current_index', 1)
    total_count = context.user_data.get('batch_total_count', BATCH_MIN_PARTICIPANTS)

    # Handle photo/document upload
    if update.message.photo:
        file_id = update.message.photo[-1].file_id
        file = await update.message.photo[-1].get_file()
    elif update.message.document:
        if update.message.document.file_size > MAX_FILE_SIZE_BYTES:
            await update.message.reply_text(
                f"❌ File too large! Maximum {MAX_FILE_SIZE_MB}MB." if lang == 'en'
                else f"❌ Файл слишком большой! Максимум {MAX_FILE_SIZE_MB}МБ."
            )
            return BATCH_PASSPORT_UPLOAD
        file_id = update.message.document.file_id
        file = await update.message.document.get_file()
    else:
        await update.message.reply_text(
            "❌ Please upload a photo or PDF." if lang == 'en'
            else "❌ Пожалуйста, загрузите фото или PDF."
        )
        return BATCH_PASSPORT_UPLOAD

    # Download and save file
    file_path = await save_file(file, user_id, f'batch_passport_{current_index}')

    # Show processing message
    processing_msg = await update.message.reply_text(
        get_text(lang, 'ocr_processing').format(seconds='10-20')
    )

    try:
        # Run OCR
        start_time = datetime.now()
        ocr_result = await scan_passport_async(file_path, file_id)
        processing_time = (datetime.now() - start_time).total_seconds()

        # Delete processing message
        await processing_msg.delete()

        if not ocr_result or ocr_result.get('success') == False:
            await update.message.reply_text(
                "❌ OCR failed. Please re-upload a clearer photo." if lang == 'en'
                else "❌ Не удалось распознать паспорт. Загрузите более четкое фото."
            )
            return BATCH_PASSPORT_UPLOAD

        # Store participant data
        participant_data = {
            'index': current_index,
            'file_id': file_id,
            'file_path': file_path,
            'ocr_result': ocr_result,
            'processing_time': processing_time
        }

        if 'batch_participants' not in context.user_data:
            context.user_data['batch_participants'] = []
        context.user_data['batch_participants'].append(participant_data)
        context.user_data['batch_current_participant'] = participant_data

        # Show OCR results
        confidence = int(ocr_result.get('confidence', 0) * 100)
        status_emoji = get_ocr_status_indicator(confidence)

        await update.message.reply_text(
            get_text(lang, 'ocr_success').format(
                time=round(processing_time, 1),
                name=ocr_result.get('full_name', 'N/A'),
                passport_no=ocr_result.get('passport_number', 'N/A'),
                dob=ocr_result.get('birth_date', 'N/A'),
                nationality=ocr_result.get('nationality', 'N/A'),
                gender=ocr_result.get('gender', 'N/A'),
                expiry=ocr_result.get('passport_expiry', 'N/A'),
                confidence=round(confidence, 1),
                status=status_emoji
            ),
            reply_markup=get_confirm_keyboard(lang)
        )

        return BATCH_REVIEW

    except Exception as e:
        logger.error(f"Batch OCR error: {e}")
        await processing_msg.delete()
        await update.message.reply_text(
            "❌ Error processing passport. Please try again." if lang == 'en'
            else "❌ Ошибка обработки паспорта. Попробуйте снова."
        )
        return BATCH_PASSPORT_UPLOAD


async def batch_review_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-017: Review and confirm batch participant data

    Functional:
    - User confirms OCR data
    - Save to database
    - Move to next participant or finish
    """
    user_id = update.effective_user.id
    lang = context.user_data.get('language', 'en')
    text = update.message.text

    current_index = context.user_data.get('batch_current_index', 1)
    total_count = context.user_data.get('batch_total_count', 2)
    group_id = context.user_data.get('batch_group_id')
    participant_data = context.user_data.get('batch_current_participant', {})
    ocr_result = participant_data.get('ocr_result', {})

    if "Re-upload" in text or "Загрузить заново" in text:
        # Remove last participant from list
        if context.user_data.get('batch_participants'):
            context.user_data['batch_participants'].pop()

        await update.message.reply_text(
            f"📸 Upload passport for participant {current_index}/{total_count} again:" if lang == 'en'
            else f"📸 Загрузите паспорт участника {current_index}/{total_count} снова:",
            reply_markup=get_cancel_keyboard(lang)
        )
        return BATCH_PASSPORT_UPLOAD

    elif "Edit" in text or "Редактировать" in text:
        await update.message.reply_text(
            "✏️ Manual editing not yet implemented.\n\nPlease re-upload the passport." if lang == 'en'
            else "✏️ Ручное редактирование пока недоступно.\n\nПожалуйста, загрузите паспорт заново.",
            reply_markup=get_confirm_keyboard(lang)
        )
        return BATCH_REVIEW

    elif "Confirm" in text or "Подтвердить" in text:
        # Save passport data to database
        try:
            passport_data = create_passport_data(
                telegram_id=user_id,
                full_name=ocr_result.get('full_name', ''),
                passport_number=ocr_result.get('passport_number', ''),
                birth_date=datetime.strptime(ocr_result.get('birth_date', '2000-01-01'), '%Y-%m-%d').date(),
                nationality=ocr_result.get('nationality', ''),
                gender=ocr_result.get('gender', 'M'),
                passport_expiry=datetime.strptime(ocr_result.get('passport_expiry', '2030-01-01'), '%Y-%m-%d').date(),
                passport_photo_file_id=participant_data.get('file_id'),
                ocr_confidence=ocr_result.get('confidence', 0)
            )

            # Add participant to group
            from uuid import UUID
            add_group_participant(
                group_id=UUID(group_id),
                participant_number=current_index,
                passport_data_id=passport_data.id
            )

            logger.info(f"Batch participant {current_index}/{total_count} saved for group {group_id}")

        except Exception as e:
            logger.error(f"Error saving batch participant: {e}")
            await update.message.reply_text(
                "❌ Error saving data. Please try again." if lang == 'en'
                else "❌ Ошибка сохранения данных. Попробуйте снова."
            )
            return BATCH_REVIEW

        # Check if we need more participants
        if current_index < total_count:
            context.user_data['batch_current_index'] = current_index + 1
            next_index = current_index + 1

            await update.message.reply_text(
                f"""✅ Participant {current_index} saved!

📸 Upload passport for participant {next_index}/{total_count}:""" if lang == 'en'
                else f"""✅ Участник {current_index} сохранен!

📸 Загрузите паспорт участника {next_index}/{total_count}:""",
                reply_markup=get_cancel_keyboard(lang)
            )
            return BATCH_PASSPORT_UPLOAD
        else:
            # All participants collected, show review
            participants = context.user_data.get('batch_participants', [])

            review_text = f"""✅ All {total_count} passports collected!

📋 Review group application:

""" if lang == 'en' else f"""✅ Все {total_count} паспортов собраны!

📋 Проверьте групповую заявку:

"""

            for i, p in enumerate(participants, 1):
                ocr = p.get('ocr_result', {})
                review_text += f"{i}. {ocr.get('full_name', 'N/A')} ({ocr.get('nationality', 'N/A')})\n"

            review_text += "\n" + ("Proceed to country selection?" if lang == 'en'
                                  else "Перейти к выбору страны?")

            await update.message.reply_text(
                review_text,
                reply_markup=get_yes_no_keyboard(lang)
            )
            return BATCH_CONFIRM

    else:
        await update.message.reply_text(
            "Please use the buttons:" if lang == 'en' else "Пожалуйста, используйте кнопки:",
            reply_markup=get_confirm_keyboard(lang)
        )
        return BATCH_REVIEW


async def batch_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-018: Confirm group and proceed to application

    Functional:
    - User confirms all participants
    - Proceed to country selection and document upload
    - All participants will use same country/visa type
    """
    user_id = update.effective_user.id
    lang = context.user_data.get('language', 'en')
    text = update.message.text

    if "Yes" in text or "Да" in text:
        # Get first participant's nationality for country filtering
        participants = context.user_data.get('batch_participants', [])
        if participants:
            first_ocr = participants[0].get('ocr_result', {})
            nationality = first_ocr.get('nationality', 'Unknown')

            await update.message.reply_text(
                f"""✅ Group confirmed!

🌏 Select destination country

Your nationality: {nationality} (from first passport)

Popular destinations:""" if lang == 'en'
                else f"""✅ Группа подтверждена!

🌏 Выберите страну назначения

Ваше гражданство: {nationality} (из первого паспорта)

Популярные направления:""",
                reply_markup=get_country_keyboard(lang, nationality)
            )

            return COUNTRY_SELECT
    else:
        # Cancel batch mode
        await update.message.reply_text(
            "❌ Batch application cancelled." if lang == 'en'
            else "❌ Групповая заявка отменена.",
            reply_markup=get_main_menu_keyboard(lang)
        )
        context.user_data.clear()
        return ConversationHandler.END


# ============================================================================
# US-013: Visa Status Dashboard
# ============================================================================

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-013: Handle /status command - show visa dashboard

    Functional:
    - Show all visas (active, pending, expired)
    - For each: country, type, issue date, expiry, days remaining
    - Visual indicator: green (>15 days), yellow (7-15), red (<7)
    - Sorted by expiry date (soonest first)

    Args:
        update: Telegram update object
        context: Bot context
    """
    user_id = update.effective_user.id
    lang = get_user_language(context, user_id)

    # Get all visas
    visas = get_user_visas(user_id)

    if not visas:
        await update.message.reply_text(
            "📋 You have no visa applications yet.\n\nStart with /start" if lang == 'en'
            else "📋 У вас пока нет заявок на визу.\n\nНачните с /start",
            reply_markup=get_main_menu_keyboard(lang)
        )
        return

    status_text = "📋 My Visas\n\n" if lang == 'en' else "📋 Мои визы\n\n"

    for visa in sorted(visas, key=lambda v: v.days_remaining or 999):
        flag, country_name = get_country_info(visa.country_code)
        visa_type = visa.visa_type or ''
        status = visa.status or 'unknown'
        days_left = visa.days_remaining or 0

        # Get status indicator
        indicator = get_visa_status_indicator(days_left)

        status_text += f"{indicator} {flag} {country_name}: {days_left} days left\n"
        status_text += f"   Status: {status.title()}\n"
        status_text += f"   Type: {visa_type}\n\n"

    has_active_visa = any(v.status == 'active' for v in visas)
    await update.message.reply_text(
        status_text,
        reply_markup=get_main_menu_keyboard(lang, has_active_visa)
    )


# ============================================================================
# US-014: Notification History
# ============================================================================

async def notifications_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-014: Handle /notifications command - show notification history

    Functional:
    - Show all notifications sent to the user
    - Display notification type, date, and message preview
    - Option to view full notification
    - Mark notifications as read

    Args:
        update: Telegram update object
        context: Bot context
    """
    user_id = update.effective_user.id
    lang = get_user_language(context, user_id)

    # Get user notifications (unacknowledged first, then recent)
    notifications = get_user_notifications(user_id)

    if not notifications:
        await update.message.reply_text(
            "🔔 You have no notifications yet." if lang == 'en'
            else "🔔 У вас пока нет уведомлений.",
            reply_markup=get_main_menu_keyboard(lang)
        )
        return

    # Count unacknowledged notifications
    unread_count = sum(1 for n in notifications if not n.acknowledged)

    # Build notification list
    notif_text = (
        f"🔔 *Notifications* ({unread_count} unread)\n\n" if lang == 'en'
        else f"🔔 *Уведомления* ({unread_count} непрочитанных)\n\n"
    )

    # Show last 10 notifications
    for i, notif in enumerate(notifications[:10], 1):
        # Status indicator
        status_icon = "🆕" if not notif.acknowledged else "✅"

        # Format date
        sent_date = notif.sent_at.strftime('%Y-%m-%d %H:%M')

        # Extract notification type description
        notif_type = notif.notification_type.replace('_', ' ').title()

        # Show first line of message as preview
        message_preview = notif.message.split('\n')[0][:50]
        if len(notif.message.split('\n')[0]) > 50:
            message_preview += "..."

        notif_text += f"{status_icon} {notif_type}\n"
        notif_text += f"   📅 {sent_date}\n"
        notif_text += f"   {message_preview}\n\n"

    # Add footer
    if len(notifications) > 10:
        notif_text += (
            f"\n_Showing 10 of {len(notifications)} notifications_" if lang == 'en'
            else f"\n_Показано 10 из {len(notifications)} уведомлений_"
        )

    await update.message.reply_text(
        notif_text,
        parse_mode="Markdown",
        reply_markup=get_main_menu_keyboard(lang)
    )


# ============================================================================
# US-020: Delete Personal Data (GDPR)
# ============================================================================

async def delete_data_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-020: Handle data deletion request

    Functional:
    - Show confirmation warning
    - Delete all user data from database
    - Delete all uploaded files
    - Irreversible action

    Args:
        update: Telegram update object
        context: Bot context

    Returns:
        Next conversation state
    """
    user_id = update.effective_user.id
    lang = get_user_language(context, user_id)

    await update.message.reply_text(
        get_text(lang, 'delete_confirm'),
        parse_mode="Markdown",
        reply_markup=get_yes_no_keyboard(lang)
    )

    return DATA_DELETE_CONFIRM

async def delete_data_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Confirm and execute data deletion"""
    text = update.message.text
    user_id = update.effective_user.id
    db_user = get_user(user_id)
    lang = db_user.language if db_user else 'en'

    if "Yes" in text or "Да" in text:
        try:
            # Delete files
            await delete_user_files(user_id)

            # Delete from database (CASCADE will delete all related data)
            await delete_user(user_id)

            await update.message.reply_text(
                get_text(lang, 'delete_success'),
                reply_markup=ReplyKeyboardRemove()
            )

            logger.info(f"User {user_id} data deleted successfully (GDPR)")

        except Exception as e:
            logger.error(f"Error deleting user data: {e}")
            await update.message.reply_text(
                "❌ Error deleting data. Please try again later or contact support." if lang == 'en'
                else "❌ Ошибка при удалении данных. Попробуйте позже или свяжитесь с поддержкой."
            )
    else:
        await update.message.reply_text(
            "Deletion cancelled." if lang == 'en' else "Удаление отменено.",
            reply_markup=get_main_menu_keyboard(lang)
        )

    return ConversationHandler.END

# ============================================================================
# US-029: Support & Help
# ============================================================================

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    US-029: Handle /help command

    Functional:
    - Show FAQ with common questions
    - Provide "Contact Support" button
    - Redirect to partner visa agency chat

    Args:
        update: Telegram update object
        context: Bot context
    """
    user_id = update.effective_user.id
    lang = get_user_language(context, user_id)

    await update.message.reply_text(
        get_text(lang, 'help_text'),
        parse_mode="Markdown",
        reply_markup=get_main_menu_keyboard(lang)
    )

# ============================================================================
# CANCEL HANDLER
# ============================================================================

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Cancel current conversation

    Args:
        update: Telegram update object
        context: Bot context

    Returns:
        ConversationHandler.END to terminate conversation
    """
    user_id = update.effective_user.id
    lang = get_user_language(context, user_id)

    await update.message.reply_text(
        "❌ Operation cancelled." if lang == 'en' else "❌ Операция отменена.",
        reply_markup=get_main_menu_keyboard(lang)
    )

    # Clear user data
    context.user_data.clear()

    return ConversationHandler.END

# ============================================================================
# MENU HANDLERS
# ============================================================================

async def handle_menu_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle main menu button presses

    Args:
        update: Telegram update object
        context: Bot context

    Returns:
        Next conversation state or None
    """
    text = update.message.text
    user_id = update.effective_user.id
    lang = get_user_language(context, user_id)

    if "New Visa" in text or "Новая виза" in text:
        # Start new visa application
        await update.message.reply_text(
            get_text(lang, 'mode_select'),
            reply_markup=get_mode_keyboard(lang)
        )
        return MODE_SELECT

    # Handle mode selection from main menu (for returning users)
    elif "One person" in text or "Один человек" in text or "👤" in text:
        context.user_data['mode'] = 'individual'
        return await passport_upload_prompt(update, context)

    elif "Family" in text or "Group" in text or "Семья" in text or "Группа" in text or "👨‍👩‍👧‍👦" in text:
        context.user_data['mode'] = 'group'
        return await batch_mode_start(update, context)

    elif "My Status" in text or "Мой статус" in text:
        await status_command(update, context)

    elif "Settings" in text or "Настройки" in text:
        await update.message.reply_text(
            "⚙️ Settings\n\n" +
            ("Choose an option:" if lang == 'en' else "Выберите опцию:"),
            reply_markup=ReplyKeyboardMarkup([
                [KeyboardButton("🌐 Change Language" if lang == 'en' else "🌐 Изменить язык")],
                [KeyboardButton("📂 My Data" if lang == 'en' else "📂 Мои данные")],
                [KeyboardButton("🗑️ Delete All Data" if lang == 'en' else "🗑️ Удалить все данные")],
                [KeyboardButton(get_text(lang, 'back'))]
            ], resize_keyboard=True)
        )

    elif "Help" in text or "Помощь" in text:
        await help_command(update, context)

    elif "Delete All Data" in text or "Удалить все данные" in text:
        return await delete_data_command(update, context)

    elif "Change Language" in text or "Изменить язык" in text:
        await update.message.reply_text(
            "🌐 Select language:" if lang == 'en' else "🌐 Выберите язык:",
            reply_markup=get_language_keyboard()
        )
        return LANGUAGE_SELECT

    else:
        await update.message.reply_text(
            "Please use the menu buttons:" if lang == 'en' else "Пожалуйста, используйте кнопки меню:",
            reply_markup=get_main_menu_keyboard(lang)
        )

# ============================================================================
# ADMIN/TEST COMMANDS
# ============================================================================

async def testnotify_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Test command to trigger visa monitoring job manually.
    Usage: /testnotify

    This is for testing the scheduler integration and notification delivery.

    Args:
        update: Telegram update object
        context: Bot context
    """
    user_id = update.effective_user.id
    lang = get_user_language(context, user_id)

    await update.message.reply_text(
        "🔄 Running manual visa check..." if lang == 'en' else "🔄 Выполняется ручная проверка виз...",
    )

    try:
        # Import scheduler module
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from scheduler.visa_monitor import monitor_visas_job

        # Get the bot instance from context
        bot = context.bot

        # Run monitoring job
        stats = await monitor_visas_job(bot)

        # Report results
        message = f"""✅ Monitoring job completed!

📊 Statistics:
• Visas checked: {stats['visas_checked']}
• Status updates: {stats['status_updates']}
• Notifications sent: {stats['notifications_sent']}
• Errors: {stats['errors']}"""

        if lang == 'ru':
            message = f"""✅ Проверка завершена!

📊 Статистика:
• Проверено виз: {stats['visas_checked']}
• Обновлений статусов: {stats['status_updates']}
• Уведомлений отправлено: {stats['notifications_sent']}
• Ошибок: {stats['errors']}"""

        await update.message.reply_text(message)

    except Exception as e:
        logger.error(f"Error in test notification command: {str(e)}")
        await update.message.reply_text(
            f"❌ Error: {str(e)}" if lang == 'en' else f"❌ Ошибка: {str(e)}"
        )

# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
    # States
    'LANGUAGE_SELECT', 'MODE_SELECT', 'PASSPORT_UPLOAD', 'PASSPORT_CONFIRM', 'PASSPORT_EDIT',
    'COUNTRY_SELECT', 'PHOTO_UPLOAD', 'TICKET_UPLOAD', 'TICKET_CHOICE', 'DUMMY_TICKET_DETAILS',
    'SUBMIT_CONFIRM', 'PAYMENT_CONFIRM', 'DATA_DELETE_CONFIRM',
    'EXTENSION_TICKET', 'EXTENSION_CONFIRM',
    'BATCH_COUNT', 'BATCH_PASSPORT_UPLOAD', 'BATCH_REVIEW', 'BATCH_CONFIRM',
    'SETTINGS_MENU', 'HELP_MENU',

    # Handlers
    'start', 'language_select', 'mode_select',
    'passport_upload_prompt', 'passport_upload', 'passport_confirm',
    'country_select_prompt', 'country_select',
    'photo_upload_prompt', 'photo_upload',
    'ticket_upload_prompt', 'ticket_choice', 'dummy_ticket_details', 'ticket_upload',
    'submit_confirm_prompt', 'submit_application',
    'batch_mode_start', 'batch_count_receive', 'batch_passport_upload',
    'batch_review_confirm', 'batch_confirm',
    'status_command', 'notifications_command', 'help_command', 'testnotify_command',
    'delete_data_command', 'delete_data_confirm',
    'cancel', 'handle_menu_buttons',
]

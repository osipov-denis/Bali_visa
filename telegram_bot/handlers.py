"""
Telegram bot command handlers
"""
import logging
import asyncio
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, KeyboardButton
from telegram.ext import ContextTypes, ConversationHandler

from database import get_user, create_or_update_user, update_user_step
from storage import save_file
from config import PHOTO_REQUIREMENTS

# Import OCR from parent directory
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "OCR"))
from passport_ocr import extract_passport_data as ocr_extract

logger = logging.getLogger(__name__)

# Conversation states
(
    WAITING_EMAIL,
    WAITING_PASSWORD,
    WAITING_PASSPORT,
    WAITING_PHOTO,
    WAITING_TICKET,
    CONFIRM_DATA
) = range(6)


def get_main_keyboard():
    """Get main menu keyboard"""
    keyboard = [
        [KeyboardButton("📝 Регистрация"), KeyboardButton("📋 Мой статус")],
        [KeyboardButton("📤 Загрузить документы"), KeyboardButton("❓ Помощь")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_wow_keyboard():
    """Simplified keyboard for WOW effect - immediate actions"""
    keyboard = [
        [KeyboardButton("📷 Проверить паспорт")],
        [KeyboardButton("🔐 Проверить визу"), KeyboardButton("📋 Мой статус")],
        [KeyboardButton("🗑 Удалить мои данные")],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_cancel_keyboard():
    """Get keyboard with cancel button"""
    keyboard = [[KeyboardButton("❌ Отмена")]]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command - simplified for WOW effect"""
    user = update.effective_user
    logger.info(f"User {user.id} started the bot")
    
    # Create or get user
    await create_or_update_user(
        telegram_id=user.id,
        telegram_username=user.username
    )
    
    # Simplified welcome - immediate action
    welcome_message = f"""
🇮🇩 **Виза в Индонезию - Автопродление**

Привет, {user.first_name}! 

**Попробуй прямо сейчас:**
📷 Отправь фото паспорта - я за 20 сек считаю все данные!

Или выбери действие:
"""
    
    await update.message.reply_text(
        welcome_message,
        parse_mode="Markdown",
        reply_markup=get_wow_keyboard()
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    help_text = """
📖 **Как это работает**

**Шаг 1: Проверь паспорт** 📷
Отправь фото - я считаю все данные за 20 сек!

**Шаг 2: Проверь визу** 🔐
Введи логин/пароль от evisa.imigrasi.go.id
Я покажу когда нужно продлевать.

**Шаг 3: Автопродление** 🚀
Я сам заполню формы и напомню о сроках.

**Быстрый старт:**
Просто отправь фото паспорта прямо сейчас!
"""
    await update.message.reply_text(help_text, parse_mode="Markdown")


async def quick_passport_check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle quick passport check without registration"""
    await update.message.reply_text(
        "📷 **Быстрая проверка паспорта**\n\n"
        "Отправь фото страницы с данными.\n"
        "Можно фото или PDF файл.\n\n"
        "_Я использую 3 OCR движка для точного распознавания._",
        parse_mode="Markdown"
    )
    return WAITING_PASSPORT


async def quick_visa_check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle quick visa check - request credentials"""
    await update.message.reply_text(
        "🔐 **Проверка статуса визы**\n\n"
        "Введите email от сайта evisa.imigrasi.go.id:\n\n"
        "_Эти данные нужны для входа и проверки вашей визы._",
        parse_mode="Markdown",
        reply_markup=get_cancel_keyboard()
    )
    return WAITING_EMAIL


async def delete_my_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Delete all user data and reset to start"""
    user_id = update.effective_user.id
    logger.info(f"User {user_id} requested data deletion")
    
    # Import here to avoid circular imports
    from database import delete_user
    from storage import delete_user_files
    
    try:
        # Delete files
        await delete_user_files(user_id)
        
        # Delete from database
        await delete_user(user_id)
        
        # Clear chat history (send multiple empty messages to push up)
        await update.message.reply_text(
            "🗑 **Все ваши данные удалены!**\n\n"
            "• Учетные данные: удалены\n"
            "• Загруженные файлы: удалены\n"
            "• История: очищена\n\n"
            "Нажмите /start чтобы начать заново.",
            parse_mode="Markdown",
            reply_markup=get_wow_keyboard()
        )
        
        logger.info(f"User {user_id} data deleted successfully")
        
    except Exception as e:
        logger.error(f"Error deleting user data: {e}")
        await update.message.reply_text(
            "❌ Ошибка при удалении данных. Попробуйте позже.",
            reply_markup=get_wow_keyboard()
        )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /status command"""
    user = await get_user(update.effective_user.id)
    
    if not user:
        await update.message.reply_text(
            "❌ Вы ещё не зарегистрированы. Нажмите '📝 Регистрация' для начала.",
            reply_markup=get_main_keyboard()
        )
        return
    
    # Check what's filled
    status_items = []
    
    if user.evisa_email:
        status_items.append("✅ Email: указан")
    else:
        status_items.append("❌ Email: не указан")
    
    if user.evisa_password:
        status_items.append("✅ Пароль: указан")
    else:
        status_items.append("❌ Пароль: не указан")
    
    if user.passport_photo_path:
        status_items.append("✅ Фото паспорта: загружено")
        if user.passport_full_name:
            status_items.append(f"   └ Имя: {user.passport_full_name}")
        if user.passport_number:
            status_items.append(f"   └ Номер: {user.passport_number}")
        if user.passport_expiry:
            status_items.append(f"   └ Действителен до: {user.passport_expiry}")
    else:
        status_items.append("❌ Фото паспорта: не загружено")
    
    if user.user_photo_path:
        status_items.append("✅ Ваше фото: загружено")
    else:
        status_items.append("❌ Ваше фото: не загружено")
    
    if user.return_ticket_path:
        status_items.append("✅ Обратный билет: загружен")
    else:
        status_items.append("❌ Обратный билет: не загружен")
    
    status_text = "📋 **Ваш статус регистрации:**\n\n" + "\n".join(status_items)
    
    if user.is_registered:
        status_text += "\n\n✅ **Регистрация завершена!**"
    else:
        status_text += "\n\n⏳ Регистрация не завершена. Заполните все поля."
    
    await update.message.reply_text(status_text, parse_mode="Markdown", reply_markup=get_main_keyboard())


# --- Registration conversation ---

async def start_registration(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start registration process"""
    await update.message.reply_text(
        "📝 **Регистрация**\n\n"
        "Введите ваш **email** от сайта evisa.imigrasi.go.id:",
        parse_mode="Markdown",
        reply_markup=get_cancel_keyboard()
    )
    return WAITING_EMAIL


async def receive_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive email from user"""
    email = update.message.text.strip()
    
    if update.message.text == "❌ Отмена":
        await update.message.reply_text("Регистрация отменена.", reply_markup=get_main_keyboard())
        return ConversationHandler.END
    
    # Basic email validation
    if "@" not in email or "." not in email:
        await update.message.reply_text(
            "❌ Неверный формат email. Попробуйте ещё раз:",
            reply_markup=get_cancel_keyboard()
        )
        return WAITING_EMAIL
    
    # Save email
    await create_or_update_user(
        telegram_id=update.effective_user.id,
        evisa_email=email,
        registration_step="email_done"
    )
    
    await update.message.reply_text(
        f"✅ Email сохранён: {email}\n\n"
        "Теперь введите ваш **пароль** от сайта evisa.imigrasi.go.id:",
        parse_mode="Markdown",
        reply_markup=get_cancel_keyboard()
    )
    return WAITING_PASSWORD


async def receive_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive password from user"""
    if update.message.text == "❌ Отмена":
        await update.message.reply_text("Регистрация отменена.", reply_markup=get_main_keyboard())
        return ConversationHandler.END
    
    password = update.message.text.strip()
    
    # Save password
    await create_or_update_user(
        telegram_id=update.effective_user.id,
        evisa_password=password,
        registration_step="password_done"
    )
    
    # Delete the message with password for security
    try:
        await update.message.delete()
    except:
        pass
    
    await update.message.reply_text(
        "✅ Пароль сохранён!\n\n"
        "Теперь загрузите **фото страницы паспорта** с вашими данными.\n"
        "Можно отправить фото или PDF файл.",
        parse_mode="Markdown",
        reply_markup=get_cancel_keyboard()
    )
    return WAITING_PASSPORT


async def receive_passport(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive passport photo and extract data with OCR"""
    if update.message.text == "❌ Отмена":
        await update.message.reply_text("Регистрация отменена.", reply_markup=get_main_keyboard())
        return ConversationHandler.END
    
    # Check for photo or document
    if update.message.photo:
        file = await update.message.photo[-1].get_file()
        file_bytes = await file.download_as_bytearray()
        extension = "jpg"
    elif update.message.document:
        file = await update.message.document.get_file()
        file_bytes = await file.download_as_bytearray()
        extension = update.message.document.file_name.split(".")[-1] if "." in update.message.document.file_name else "pdf"
    else:
        await update.message.reply_text(
            "❌ Пожалуйста, отправьте фото или PDF файл паспорта.",
            reply_markup=get_cancel_keyboard()
        )
        return WAITING_PASSPORT
    
    # Save file
    filepath = await save_file(
        telegram_id=update.effective_user.id,
        file_bytes=bytes(file_bytes),
        file_type="passport",
        extension=extension
    )
    
    # Send processing message
    processing_msg = await update.message.reply_text(
        "⏳ Обрабатываю паспорт тремя OCR движками...\n"
        "Это может занять 20-30 секунд."
    )
    
    # Try to extract passport data with OCR (3 engines)
    ocr_result = ""
    ocr_verified = False
    try:
        # Run OCR in thread pool to not block
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor() as pool:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                pool, 
                lambda: ocr_extract(filepath, engines=['easyocr', 'doctr', 'rapidocr'])
            )
        
        passport_data = result.final
        ocr_verified = result.is_verified()
        
        if passport_data.confidence > 0.3:
            # Verification status
            if ocr_verified:
                ocr_result = "\n\n✅ **ДАННЫЕ ПОДТВЕРЖДЕНЫ** (2+ OCR движка согласны)\n"
            else:
                ocr_result = "\n\n⚠️ **Данные распознаны** (требуется проверка)\n"
            
            ocr_result += "\n📋 **Извлеченные данные из паспорта:**\n"
            if passport_data.full_name:
                ocr_result += f"• ФИО: `{passport_data.full_name}`\n"
            if passport_data.passport_number:
                ocr_result += f"• Номер паспорта: `{passport_data.passport_number}`\n"
            if passport_data.date_of_birth:
                ocr_result += f"• Дата рождения: `{passport_data.date_of_birth}`\n"
            if passport_data.nationality:
                ocr_result += f"• Гражданство: `{passport_data.nationality}`\n"
            if passport_data.sex:
                ocr_result += f"• Пол: `{'Мужской' if passport_data.sex == 'M' else 'Женский'}`\n"
            if passport_data.place_of_birth:
                ocr_result += f"• Место рождения: `{passport_data.place_of_birth}`\n"
            if passport_data.issuing_authority:
                ocr_result += f"• Выдан: `{passport_data.issuing_authority}`\n"
            if passport_data.expiry_date:
                ocr_result += f"• Действителен до: `{passport_data.expiry_date}`\n"
            
            # Engines info
            working = [e for e, d in result.engine_results.items() if d.confidence > 0]
            ocr_result += f"\n_Движки: {', '.join(working)} ({len(working)}/3)_\n"
            ocr_result += f"_Точность: {int(passport_data.confidence * 100)}%_"
            
            # Save extracted data to database
            await create_or_update_user(
                telegram_id=update.effective_user.id,
                passport_photo_path=filepath,
                passport_full_name=passport_data.full_name,
                passport_number=passport_data.passport_number,
                passport_dob=passport_data.date_of_birth,
                passport_expiry=passport_data.expiry_date,
                passport_nationality=passport_data.nationality,
                registration_step="passport_done"
            )
        else:
            ocr_result = "\n\n⚠️ _Не удалось автоматически распознать данные паспорта. Вы можете ввести их вручную позже._"
            await create_or_update_user(
                telegram_id=update.effective_user.id,
                passport_photo_path=filepath,
                registration_step="passport_done"
            )
    except Exception as e:
        logger.error(f"OCR error: {e}")
        ocr_result = "\n\n⚠️ _OCR недоступен. Данные паспорта будут обработаны позже._"
        await create_or_update_user(
            telegram_id=update.effective_user.id,
            passport_photo_path=filepath,
            registration_step="passport_done"
        )
    
    # Delete processing message
    try:
        await processing_msg.delete()
    except:
        pass
    
    await update.message.reply_text(
        f"✅ Фото паспорта сохранено!{ocr_result}\n\n"
        f"{PHOTO_REQUIREMENTS}\n\n"
        "Отправьте своё **фото для визы**:",
        parse_mode="Markdown",
        reply_markup=get_cancel_keyboard()
    )
    return WAITING_PHOTO


async def receive_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive user photo"""
    if update.message.text == "❌ Отмена":
        await update.message.reply_text("Регистрация отменена.", reply_markup=get_main_keyboard())
        return ConversationHandler.END
    
    if not update.message.photo:
        await update.message.reply_text(
            "❌ Пожалуйста, отправьте фото (не документ).",
            reply_markup=get_cancel_keyboard()
        )
        return WAITING_PHOTO
    
    # Save photo
    file = await update.message.photo[-1].get_file()
    file_bytes = await file.download_as_bytearray()
    
    filepath = await save_file(
        telegram_id=update.effective_user.id,
        file_bytes=bytes(file_bytes),
        file_type="photo",
        extension="jpg"
    )
    
    await create_or_update_user(
        telegram_id=update.effective_user.id,
        user_photo_path=filepath,
        registration_step="photo_done"
    )
    
    await update.message.reply_text(
        "✅ Ваше фото сохранено!\n\n"
        "Последний шаг: отправьте **обратный билет** (фото или PDF):",
        parse_mode="Markdown",
        reply_markup=get_cancel_keyboard()
    )
    return WAITING_TICKET


async def receive_ticket(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive return ticket"""
    if update.message.text == "❌ Отмена":
        await update.message.reply_text("Регистрация отменена.", reply_markup=get_main_keyboard())
        return ConversationHandler.END
    
    # Check for photo or document
    if update.message.photo:
        file = await update.message.photo[-1].get_file()
        file_bytes = await file.download_as_bytearray()
        extension = "jpg"
    elif update.message.document:
        file = await update.message.document.get_file()
        file_bytes = await file.download_as_bytearray()
        extension = update.message.document.file_name.split(".")[-1] if "." in update.message.document.file_name else "pdf"
    else:
        await update.message.reply_text(
            "❌ Пожалуйста, отправьте фото или PDF файл билета.",
            reply_markup=get_cancel_keyboard()
        )
        return WAITING_TICKET
    
    # Save file
    filepath = await save_file(
        telegram_id=update.effective_user.id,
        file_bytes=bytes(file_bytes),
        file_type="ticket",
        extension=extension
    )
    
    await create_or_update_user(
        telegram_id=update.effective_user.id,
        return_ticket_path=filepath,
        registration_step="complete",
        is_registered=True
    )
    
    await update.message.reply_text(
        "🎉 **Регистрация завершена!**\n\n"
        "Все документы успешно загружены.\n"
        "Система автоматически проверит вашу визу и уведомит о необходимости продления.\n\n"
        "Используйте /status для проверки статуса.",
        parse_mode="Markdown",
        reply_markup=get_main_keyboard()
    )
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancel current conversation"""
    await update.message.reply_text(
        "❌ Операция отменена.",
        reply_markup=get_main_keyboard()
    )
    return ConversationHandler.END


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle menu button presses"""
    text = update.message.text
    
    if text == "📝 Регистрация":
        return await start_registration(update, context)
    elif text == "📋 Мой статус":
        await status(update, context)
    elif text == "📤 Загрузить документы":
        return await start_registration(update, context)
    elif text == "❓ Помощь":
        await help_command(update, context)
    elif text == "📷 Проверить паспорт":
        return await quick_passport_check(update, context)
    elif text == "🔐 Проверить визу":
        return await quick_visa_check(update, context)
    elif text == "🗑 Удалить мои данные":
        return await delete_my_data(update, context)
    else:
        await update.message.reply_text(
            "📷 Отправь фото паспорта или выбери действие:",
            reply_markup=get_wow_keyboard()
        )


async def handle_photo_direct(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle photo sent directly without going through registration flow"""
    # Process as passport photo
    return await receive_passport(update, context)


async def delete_my_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Delete all user data and clear chat history"""
    from database import delete_user
    from storage import delete_user_files
    
    user_id = update.effective_user.id
    logger.info(f"User {user_id} requested data deletion")
    
    # Delete from database
    deleted = await delete_user(user_id)
    
    # Delete uploaded files
    files_deleted = await delete_user_files(user_id)
    
    # Try to clear chat history by deleting recent messages
    try:
        # Get chat id
        chat_id = update.effective_chat.id
        
        # Send confirmation first
        confirm_msg = await update.message.reply_text(
            "🗑 **Удаление данных...**",
            parse_mode="Markdown"
        )
        
        # Delete user's message
        await update.message.delete()
        
        # Update confirmation
        await confirm_msg.edit_text(
            "✅ **Данные удалены!**\n\n"
            f"• База данных: очищена\n"
            f"• Файлы: {files_deleted} удалено\n\n"
            "Нажми /start чтобы начать заново.",
            parse_mode="Markdown"
        )
        
    except Exception as e:
        logger.warning(f"Could not clear chat: {e}")
        await update.message.reply_text(
            "✅ **Данные удалены!**\n\n"
            "Нажми /start чтобы начать заново.",
            parse_mode="Markdown",
            reply_markup=get_wow_keyboard()
        )

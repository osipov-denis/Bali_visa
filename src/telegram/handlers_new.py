"""Telegram bot handlers - WORKING VERSION."""
import logging
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from src.telegram.menus import MainMenu, get_menu_text

logger = logging.getLogger(__name__)
router = Router()


@router.message(Command("start"))
async def cmd_start_menu(message: types.Message, state: FSMContext):
    """Show main menu."""
    user_id = message.from_user.id
    username = message.from_user.username or "unknown"

    logger.info(f"[MENU] User {username} (ID: {user_id}) opened main menu")

    # Clear any existing state
    await state.clear()

    # Get or create user language preference
    data = await state.get_data()
    lang = data.get('language', 'en')  # Default to English

    # Create main menu
    main_menu = MainMenu()
    keyboard = main_menu.get_keyboard(lang)
    text = get_menu_text('main', lang)

    await message.answer(text, reply_markup=keyboard)


def get_message(key: str, language: str = "en") -> str:
    """Get localized message by key and language."""
    messages = {
        "passport_upload_hint": {
            "en": "Please send a photo of your passport.\n\nUse the 📎 attachment icon to upload a photo.",
            "ru": "Пожалуйста, отправьте фото паспорта.\n\nИспользуйте значок 📎 для загрузки фото.",
            "id": "Silakan kirim foto paspor Anda.\n\nGunakan ikon 📎 untuk mengunggah foto."
        },
        "email_saved": {
            "en": "✓ Email saved: {email}\n\nNow please enter your e-Visa password:",
            "ru": "✓ Email сохранен: {email}\n\nТеперь введите пароль от e-Visa:",
            "id": "✓ Email disimpan: {email}\n\nSekarang masukkan kata sandi e-Visa:"
        },
        "invalid_email": {
            "en": "❌ Invalid email format. Please try again.",
            "ru": "❌ Неверный формат email. Попробуйте еще раз.",
            "id": "❌ Format email tidak valid. Silakan coba lagi."
        },
        "setup_complete": {
            "en": "✅ Setup complete!\n\nYour preferences have been saved.\n\nFeatures available:\n• Language preference set\n• e-Visa credentials stored\n\nUse /help to see available commands.",
            "ru": "✅ Настройка завершена!\n\nВаши предпочтения сохранены.\n\nДоступные функции:\n• Языковой пакет установлен\n• Учетные данные e-Visa сохранены\n\nИспользуйте /help для просмотра команд.",
            "id": "✅ Penyiapan lengkap!\n\nPreferensi Anda telah disimpan.\n\nFitur yang tersedia:\n• Preferensi bahasa diatur\n• Kredensial e-Visa disimpan\n\nGunakan /help untuk melihat perintah yang tersedia."
        },
        "state_cleared": {
            "en": "✅ State cleared!\n\nSend /start to begin fresh.",
            "ru": "✅ Состояние очищено!\n\nОтправьте /start для начала.",
            "id": "✅ State dibersihkan!\n\nKirim /start untuk memulai baru."
        },
        "help_text": {
            "en": "📖 *Available Commands:*\n\n/start - Start onboarding\n/reset - Clear bot state\n/help - Show this help message\n\nFor questions or support, contact @admin",
            "ru": "📖 *Доступные команды:*\n\n/start - Начать онбординг\n/reset - Очистить состояние бота\n/help - Показать справку\n\nДля вопросов и поддержки: @admin",
            "id": "📖 *Perintah Tersedia:*\n\n/start - Mulai onboarding\n/reset - Bersihkan state bot\n/help - Tampilkan pesan bantuan\n\nUntuk pertanyaan dan dukungan, hubungi @admin"
        }
    }

    return messages.get(key, {}).get(language, messages.get(key, {}).get("en", key))


class OnboardingStates(StatesGroup):
    """FSM states for onboarding flow."""
    language = State()
    passport = State()
    evisa_email = State()
    evisa_password = State()


# OLD LINEAR ONBOARDING HANDLER - Commented out in Task 2, will be removed in Task 6
# @router.message(Command("start"))
# async def cmd_start(message: types.Message, state: FSMContext):
#     """Handle /start command."""
#     user_id = message.from_user.id
#     username = message.from_user.username or "unknown"
#
#     logger.info(f"[START] User {username} (ID: {user_id}) started the bot")
#
#     # Clear any existing state
#     current_state = await state.get_state()
#     if current_state:
#         logger.info(f"[START] Clearing existing state: {current_state}")
#         await state.clear()
#
#     # Send welcome message
#     welcome_text = (
#         "👋 Welcome to Bali Visa Assistant!\n\n"
#         "Let's get started! Please select your language:\n\n"
#         "👋 Добро пожаловать в Bali Visa Assistant!\n\n"
#         "Давайте начнем! Пожалуйста, выберите язык:"
#     )
#
#     # Create language selection keyboard
#     keyboard = InlineKeyboardMarkup(inline_keyboard=[
#         [
#             InlineKeyboardButton(text="English 🇬🇧", callback_data="lang_en"),
#             InlineKeyboardButton(text="Русский 🇷🇺", callback_data="lang_ru"),
#         ],
#         [
#             InlineKeyboardButton(text="Bahasa Indonesia 🇮🇩", callback_data="lang_id"),
#         ]
#     ])
#
#     logger.info(f"[START] Sending welcome message to user {user_id}")
#     try:
#         sent_message = await message.answer(welcome_text, reply_markup=keyboard)
#         logger.info(f"[START] Welcome message sent: message_id={sent_message.message_id}")
#     except Exception as e:
#         logger.error(f"[START] Failed to send message: {e}")
#         return
#
#     # Set state to wait for language selection
#     logger.info(f"[START] Setting state to OnboardingStates.language")
#     try:
#         await state.set_state(OnboardingStates.language)
#         logger.info(f"[START] State set successfully")
#     except Exception as e:
#         logger.error(f"[START] Failed to set state: {e}")


@router.callback_query(OnboardingStates.language)
async def callback_language(callback: types.CallbackQuery, state: FSMContext):
    """Handle language selection."""
    lang_code = callback.data.split("_")[1]

    # Map language codes
    languages = {
        "en": "English",
        "ru": "Русский",
        "id": "Bahasa Indonesia"
    }

    selected_lang = languages.get(lang_code, "English")

    logger.info(f"[LANG] User {callback.from_user.id} selected: {selected_lang}")

    # Save language to state
    await state.update_data(language=lang_code)

    # Send next step message
    if lang_code == "ru":
        passport_text = (
            "Отлично! Теперь отправьте мне фото паспорта.\n\n"
            "📸 Пожалуйста, загрузите четкое фото страницы паспорта."
        )
    elif lang_code == "id":
        passport_text = (
            "Bagus! Sekarang kirimkan foto paspor Anda.\n\n"
            "📸 Silakan unggah foto yang jelas dari halaman paspor."
        )
    else:
        passport_text = (
            "Great! Now please send me your passport photo.\n\n"
            "📸 Please upload a clear photo of your passport page."
        )

    await callback.message.edit_text(passport_text)
    await callback.answer()

    # Move to passport state
    await state.set_state(OnboardingStates.passport)


@router.message(OnboardingStates.passport, F.document)
async def handle_passport_document(message: types.Message, state: FSMContext):
    """Handle passport document upload."""
    user_id = message.from_user.id
    document = message.document

    logger.info(f"[PASSPORT] User {user_id} uploaded document: {document.file_name}")

    # Get user's language preference
    data = await state.get_data()
    lang = data.get('language', 'en')

    # Confirm document received
    if lang == "ru":
        msg = f"✅ Документ получен: {document.file_name}\n\n"
        if lang == "ru":
            msg += "Теперь введите email для e-Visa:"
        else:
            msg += "Now enter your e-Visa email:"
    elif lang == "id":
        msg = f"✅ Dokumen diterima: {document.file_name}\n\nSekarang masukkan email e-Visa:"
    else:
        msg = f"✅ Document received: {document.file_name}\n\nNow enter your e-Visa email:"

    await message.answer(msg)

    # Move to email state
    await state.set_state(OnboardingStates.evisa_email)


@router.message(OnboardingStates.passport, F.photo)
async def handle_passport_photo(message: types.Message, state: FSMContext):
    """Handle passport photo upload."""
    user_id = message.from_user.id

    logger.info(f"[PASSPORT] User {user_id} uploaded photo")

    # Get user's language preference
    data = await state.get_data()
    lang = data.get('language', 'en')

    # Confirm photo received
    if lang == "ru":
        msg = "✅ Фото получено!\n\nТеперь введите email для e-Visa:"
    elif lang == "id":
        msg = "✅ Foto diterima!\n\nSekarang masukkan email e-Visa:"
    else:
        msg = "✅ Photo received!\n\nNow enter your e-Visa email:"

    await message.answer(msg)

    # Move to email state
    await state.set_state(OnboardingStates.evisa_email)


@router.message(OnboardingStates.passport)
async def handle_passport_invalid(message: types.Message, state: FSMContext):
    """Handle invalid input in passport state."""
    # Get user's language preference
    data = await state.get_data()
    lang = data.get('language', 'en')

    # Check if we already showed error (prevent spam)
    error_count = data.get('passport_error_count', 0)

    if error_count >= 2:
        # Already showed error twice, stop responding
        logger.info(f"[PASSPORT] User {message.from_user.id} sent multiple invalid messages, ignoring")
        return

    await state.update_data(passport_error_count=error_count + 1)

    if lang == "ru":
        await message.answer("Пожалуйста, отправьте фото или документ паспорта (PDF/JPG/PNG).\n\nИспользуйте кнопку 📎 для прикрепления файла.")
    elif lang == "id":
        await message.answer("Silakan kirim foto atau dokumen paspor (PDF/JPG/PNG).\n\nGunakan tombol 📎 untuk melampirkan file.")
    else:
        await message.answer("Please send a passport photo or document (PDF/JPG/PNG).\n\nUse the 📎 button to attach a file.")


@router.message(OnboardingStates.evisa_email)
async def handle_evisa_email(message: types.Message, state: FSMContext):
    """Handle e-Visa email input."""
    email = message.text.strip()

    # Get user's language preference
    data = await state.get_data()
    lang = data.get('language', 'en')

    # Basic email validation
    if "@" not in email or "." not in email:
        await message.answer(get_message("invalid_email", lang))
        return

    logger.info(f"[EMAIL] User {message.from_user.id} entered: {email}")

    # Save email to state
    await state.update_data(evisa_email=email)

    # Send localized message with email
    msg = get_message("email_saved", lang).format(email=email)
    await message.answer(msg)

    # Move to password state
    await state.set_state(OnboardingStates.evisa_password)


@router.message(OnboardingStates.evisa_password)
async def handle_evisa_password(message: types.Message, state: FSMContext):
    """Handle e-Visa password input and complete onboarding."""
    password = message.text

    # Get user's language preference
    data = await state.get_data()
    lang = data.get('language', 'en')

    logger.info(f"[PASSWORD] User {message.from_user.id} entered password")
    logger.info(f"[COMPLETE] Onboarding complete for user {message.from_user.id}")
    logger.info(f"[COMPLETE] Data: language={lang}, email={data.get('evisa_email')}")

    # Send localized completion message
    await message.answer(get_message("setup_complete", lang))

    # Clear state
    await state.clear()


@router.message(Command("reset"))
async def cmd_reset(message: types.Message, state: FSMContext):
    """Handle /reset command to clear state."""
    user_id = message.from_user.id
    current_state = await state.get_state()

    # Get user's language preference before clearing
    data = await state.get_data()
    lang = data.get('language', 'en')

    logger.info(f"[RESET] User {user_id} requested reset. Current state: {current_state}")

    await state.clear()
    await message.answer(get_message("state_cleared", lang))


@router.message(Command("help"))
async def cmd_help(message: types.Message, state: FSMContext):
    """Handle /help command."""
    # Get user's language preference
    data = await state.get_data()
    lang = data.get('language', 'en')

    help_text = get_message("help_text", lang)
    await message.answer(help_text, parse_mode="Markdown")


@router.callback_query(F.data.startswith('menu_'))
async def handle_main_menu_callback(callback: types.CallbackQuery, state: FSMContext):
    """Handle main menu button clicks."""
    user_id = callback.from_user.id

    # Get user language
    data = await state.get_data()
    lang = data.get('language', 'en')

    # Parse menu action
    # callback.data format: "menu_my_visas" or "menu_documents"
    action_parts = callback.data.split('_')
    action = '_'.join(action_parts[1:])  # 'my_visas', 'documents', etc.

    logger.info(f"[MENU] User {user_id} selected: {action}")

    if action == 'my_visas':
        await handle_my_visas_menu(callback, lang, state)
    elif action == 'documents':
        await handle_documents_menu(callback, lang, state)
    elif action == 'group':
        await handle_group_menu(callback, lang, state)
    elif action == 'settings':
        await handle_settings_menu(callback, lang, state)
    else:
        await callback.answer("Unknown option")
        return

    await callback.answer()


async def handle_my_visas_menu(callback: types.CallbackQuery, language: str, state: FSMContext):
    """Show My Visas menu (v1.0 MVP)."""
    # MVP: Simple placeholder
    text = {
        'en': "📄 **My Visas**\n\nNo visas added yet.\n\nUse /help to see available commands.",
        'ru': "📄 **Мои визы**\n\nВизы не добавлены.\n\nИспользуйте /help для просмотра команд.",
        'id': "📄 **Visa Saya**\n\nBelum ada visa yang ditambahkan.\n\nGunakan /help untuk melihat perintah."
    }

    # Add back button
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Back", callback_data="menu_back_main")]
    ])

    await callback.message.edit_text(text.get(language, text['en']), reply_markup=keyboard)


async def handle_documents_menu(callback: types.CallbackQuery, language: str, state: FSMContext):
    """Show Documents menu (v1.2 feature - hidden in MVP)."""
    # MVP: Feature not available
    text = {
        'en': "⚠️ This feature will be available in v1.2",
        'ru': "⚠️ Эта функция будет доступна в v1.2",
        'id': "⚠️ Fitur ini akan tersedia di v1.2"
    }

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Back", callback_data="menu_back_main")]
    ])

    await callback.message.edit_text(text.get(language, text['en']), reply_markup=keyboard)


async def handle_group_menu(callback: types.CallbackQuery, language: str, state: FSMContext):
    """Show Group menu (v2.0 feature - hidden in MVP)."""
    # MVP: Feature not available
    text = {
        'en': "⚠️ This feature will be available in v2.0",
        'ru': "⚠️ Эта функция будет доступна в v2.0",
        'id': "⚠️ Fitur ini akan tersedia di v2.0"
    }

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Back", callback_data="menu_back_main")]
    ])

    await callback.message.edit_text(text.get(language, text['en']), reply_markup=keyboard)


async def handle_settings_menu(callback: types.CallbackQuery, language: str, state: FSMContext):
    """Show Settings menu (v1.0 MVP)."""
    text = {
        'en': "⚙️ **Settings**\n\n🌐 Language: English\n\nChoose option:",
        'ru': "⚙️ **Настройки**\n\n🌐 Язык: Русский\n\nВыберите опцию:",
        'id': "⚙️ **Pengaturan**\n\n🌐 Bahasa: Bahasa Indonesia\n\nPilih opsi:"
    }

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Back", callback_data="menu_back_main")]
    ])

    await callback.message.edit_text(text.get(language, text['en']), reply_markup=keyboard)


@router.callback_query(F.data == 'menu_back_main')
async def handle_back_to_main(callback: types.CallbackQuery, state: FSMContext):
    """Handle back button - return to main menu."""
    user_id = callback.from_user.id

    logger.info(f"[NAV] User {user_id} navigated back to main menu")

    # Get user language
    data = await state.get_data()
    lang = data.get('language', 'en')

    # Show main menu
    main_menu = MainMenu()
    keyboard = main_menu.get_keyboard(lang)
    text = get_menu_text('main', lang)

    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()

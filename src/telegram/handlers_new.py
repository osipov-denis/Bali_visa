"""Telegram bot handlers - Menu-driven version."""
import logging
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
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

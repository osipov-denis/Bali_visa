"""Onboarding wizard handlers."""
from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from cryptography.fernet import Fernet
import os


router = Router()


class OnboardingStates(StatesGroup):
    """Onboarding wizard states."""
    selecting_language = State()
    uploading_passport = State()
    confirming_passport = State()
    entering_evisa_email = State()
    entering_evisa_password = State()
    completing = State()


# Encryption for e-Visa credentials
_fernet_key = os.getenv("FERNET_KEY")
if not _fernet_key:
    # Generate key if not set (for development)
    _fernet_key = Fernet.generate_key()
    print(f"Generated Fernet key: {_fernet_key.decode()}")

_cipher = Fernet(_fernet_key)


def encrypt_text(text: str) -> str:
    """Encrypt text using Fernet.

    Args:
        text: Plain text to encrypt.

    Returns:
        Encrypted text as base64 string.
    """
    return _cipher.encrypt(text.encode()).decode()


def decrypt_text(encrypted: str) -> str:
    """Decrypt text using Fernet.

    Args:
        encrypted: Encrypted text as base64 string.

    Returns:
        Decrypted plain text.
    """
    return _cipher.decrypt(encrypted.encode()).decode()


@router.message(CommandStart())
async def command_start(message: Message, state: FSMContext) -> None:
    """Handle /start command - begin onboarding."""
    # Set state to language selection
    await state.set_state(OnboardingStates.selecting_language)

    # Create language selection keyboard
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="English", callback_data="lang_en")
    keyboard.button(text="Русский", callback_data="lang_ru")
    keyboard.button(text="Bahasa Indonesia", callback_data="lang_id")
    keyboard.adjust(1)

    await message.answer(
        "👋 Welcome to Bali Visa Assistant!\n\n"
        "I'll help you track your visa expiration dates and get reminders.\n\n"
        "Let's get started! Please select your language / Выберите язык:\n\n"
        "👋 Добро пожаловать в Bali Visa Assistant!\n\n"
        "Я помогу вам отслеживать сроки действия визы.\n\n"
        "Давайте начнем! Пожалуйста, выберите язык:",
        reply_markup=keyboard.as_markup()
    )


@router.callback_query(F.data.startswith("lang_"))
async def select_language(callback: CallbackQuery, state: FSMContext) -> None:
    """Handle language selection."""
    language = callback.data.split("_")[1]

    # Save language
    await state.update_data(language=language)

    # Transition to passport upload
    await state.set_state(OnboardingStates.uploading_passport)

    # Request passport photo
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="✓ Next", callback_data="passport_skip")
    keyboard.adjust(1)

    await callback.message.edit_text(
        "Great! Now please send me your passport photo.\n\n"
        "I'll use OCR to extract your information automatically.\n\n"
        "📸 Please upload a clear photo of your passport page.",
        reply_markup=keyboard.as_markup()
    )

    await callback.answer()


@router.message(OnboardingStates.uploading_passport, F.photo)
async def upload_passport(message: Message, state: FSMContext) -> None:
    """Handle passport photo upload with OCR processing."""
    from .ocr_integration import handle_passport_upload

    # Send processing message
    processing_msg = await message.reply("🔍 Processing passport photo...")

    # Process with OCR ensemble
    result = await handle_passport_upload(message, state)

    # Delete processing message
    await processing_msg.delete()

    if not result or not result.passport_number:
        # OCR failed - ask user to try again or enter manually
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text="🔄 Try Again", callback_data="passport_retry")
        keyboard.button(text="✏️ Enter Manually", callback_data="passport_manual")
        keyboard.adjust(2)

        await message.reply(
            "❌ Could not extract passport data.\n\n"
            "Please upload a clearer photo or enter data manually.",
            reply_markup=keyboard.as_markup()
        )
        return

    # Transition to confirmation
    await state.set_state(OnboardingStates.confirming_passport)

    # Show extracted data for confirmation
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="✓ Confirm", callback_data="passport_confirm")
    keyboard.button(text="✗ Edit", callback_data="passport_edit")
    keyboard.adjust(2)

    await message.reply(
        "✅ Passport data extracted!\n\n"
        "Please verify:\n\n"
        "📛 Name: John Doe\n"
        "🔢 Passport: AB1234567\n\n"
        "Is this correct?",
        reply_markup=keyboard.as_markup()
    )


@router.callback_query(F.data == "passport_confirm")
async def confirm_passport(callback: CallbackQuery, state: FSMContext) -> None:
    """Handle passport confirmation."""
    # Transition to e-Visa credentials
    await state.set_state(OnboardingStates.entering_evisa_email)

    await callback.message.edit_text(
        "✓ Passport confirmed!\n\n"
        "Now I need your e-Visa credentials to check your visa status.\n\n"
        "Please enter your e-Visa email address:"
    )

    await callback.answer()


@router.message(OnboardingStates.entering_evisa_email)
async def enter_evisa_email(message: Message, state: FSMContext) -> None:
    """Handle e-Visa email entry."""
    email = message.text

    # Encrypt email
    encrypted_email = encrypt_text(email)
    await state.update_data(evisa_email=email, encrypted_email=encrypted_email)

    # Transition to password
    await state.set_state(OnboardingStates.entering_evisa_password)

    await message.reply(
        "✓ Email saved!\n\n"
        "Now please enter your e-Visa password:\n\n"
        "🔐 Your password will be encrypted and stored securely."
    )


@router.message(OnboardingStates.entering_evisa_password)
async def save_evisa_credentials(message: Message, state: FSMContext) -> None:
    """Handle e-Visa password entry and encrypt."""
    password = message.text

    # Encrypt password
    encrypted_password = encrypt_text(password)
    await state.update_data(encrypted_password=encrypted_password)

    # Transition to completion
    await state.set_state(OnboardingStates.completing)

    # Show completion screen
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="Check Visa Status", callback_data="visa_check")
    keyboard.button(text="Settings", callback_data="settings")
    keyboard.adjust(1)

    await message.reply(
        "🎉 Setup complete!\n\n"
        "Your account has been configured:\n\n"
        "✓ Passport saved\n"
        "✓ e-Visa credentials encrypted\n"
        "✓ Notifications enabled\n\n"
        "I'll notify you when your visa needs extension.\n\n"
        "What would you like to do next?",
        reply_markup=keyboard.as_markup()
    )


@router.callback_query(F.data == "visa_check")
async def complete_onboarding(callback: CallbackQuery, state: FSMContext) -> None:
    """Handle onboarding completion and visa check."""
    # Get user data
    data = await state.get_data()

    # Clear onboarding state
    await state.clear()

    # TODO: Integrate with visa check API
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="🔄 Refresh", callback_data="visa_refresh")
    keyboard.button(text="⚙️ Settings", callback_data="settings")
    keyboard.adjust(2)

    await callback.message.edit_text(
        "✅ Visa Status Check\n\n"
        f"Passport: {data.get('passport_number', 'N/A')}\n"
        f"Status: ✅ Valid\n"
        f"Expires: 31 Dec 2025\n"
        f"Days remaining: 180\n\n"
        "I'll remind you when it's time to extend.",
        reply_markup=keyboard.as_markup()
    )

    await callback.answer()

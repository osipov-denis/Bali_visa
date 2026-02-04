"""Common command handlers."""
from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message


router = Router()


@router.message(CommandStart())
async def command_start(message: Message) -> None:
    """Handle /start command."""
    await message.answer("Welcome to Bali Visa Assistant!")

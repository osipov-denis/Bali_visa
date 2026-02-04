"""Telegram bot initialization."""
import os
from aiogram import Bot, Dispatcher
from typing import Optional


_bots: dict[str, Bot] = {}


def get_bot(token: str | None = None) -> Bot:
    """Get or create Bot instance.

    Args:
        token: Bot token. If None, reads from TELEGRAM_BOT_TOKEN env var.

    Returns:
        Bot instance.

    Raises:
        ValueError: If token is not provided and not in environment.
    """
    if token is None:
        token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN not found in environment")

    if token not in _bots:
        _bots[token] = Bot(token=token)

    return _bots[token]


def get_dispatcher() -> Dispatcher:
    """Get Dispatcher with registered handlers.

    Returns:
        Configured Dispatcher instance.
    """
    from src.telegram.handlers import router

    dispatcher = Dispatcher()
    dispatcher.include_router(router)

    return dispatcher

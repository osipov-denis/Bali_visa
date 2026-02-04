"""Language middleware - detect user language."""
from aiogram import BaseMiddleware
from aiogram.types import Update
from typing import Callable, Dict, Any


class LanguageMiddleware(BaseMiddleware):
    """Middleware to detect and store user language."""

    async def __call__(
        self,
        handler: Callable,
        event: Update,
        data: Dict[str, Any]
    ) -> Any:
        """Detect user language from Telegram.

        Args:
            handler: Next handler.
            event: Telegram update.
            data: Middleware data.

        Returns:
            Handler result.
        """
        if event.message and event.message.from_user:
            # Get language from Telegram user data
            language = event.message.from_user.language_code or "en"
            data["language"] = language

        return await handler(event, data)

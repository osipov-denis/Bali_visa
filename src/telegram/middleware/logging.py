"""Logging middleware for Telegram bot."""
from aiogram import BaseMiddleware
from aiogram.types import Update
from typing import Callable, Dict, Any


class LoggingMiddleware(BaseMiddleware):
    """Middleware to log all message updates."""

    async def __call__(
        self,
        handler: Callable,
        event: Update,
        data: Dict[str, Any]
    ) -> Any:
        """Log message before passing to handler.

        Args:
            handler: Next handler to call.
            event: Telegram update.
            data: Middleware data.

        Returns:
            Handler result.
        """
        # Log the update
        if event.message:
            user = event.message.from_user
            chat = event.message.chat
            print(f"[LOG] User {user.id} in chat {chat.id}: {event.message.text}")

        # Call next handler
        return await handler(event, data)

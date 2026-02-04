"""Auth middleware - check user exists."""
from aiogram import BaseMiddleware
from aiogram.types import Update
from typing import Callable, Dict, Any
from src.models import User
from sqlalchemy import select


class AuthMiddleware(BaseMiddleware):
    """Middleware to check if user exists in database."""

    async def __call__(
        self,
        handler: Callable,
        event: Update,
        data: Dict[str, Any]
    ) -> Any:
        """Check user exists before proceeding.

        Args:
            handler: Next handler.
            event: Telegram update.
            data: Middleware data.

        Returns:
            Handler result.
        """
        if event.message:
            telegram_id = event.message.from_user.id

            # Check if user exists in database
            # For now, just pass through (will implement real check later)
            pass

        return await handler(event, data)

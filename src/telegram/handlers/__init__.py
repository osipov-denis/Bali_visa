"""Telegram bot handlers package."""
from aiogram import Router
from .common import router as common_router
from .onboarding import router as onboarding_router


# Combine all routers
router = Router()
router.include_router(common_router)
router.include_router(onboarding_router)

__all__ = ["router"]

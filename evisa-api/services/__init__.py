"""
External services integration
"""
from .captcha_solver import CaptchaSolver
from .email_service import TempEmailService

__all__ = ["CaptchaSolver", "TempEmailService"]

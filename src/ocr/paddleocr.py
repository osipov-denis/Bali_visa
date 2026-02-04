"""PaddleOCR engine."""
from typing import Optional
from .base import OCREngine, PassportData


class PaddleOCREngine(OCREngine):
    """PaddleOCR engine for passport extraction."""

    def __init__(self, lang: str = 'en'):
        """Initialize PaddleOCR engine.

        Args:
            lang: Language code for OCR (default: 'en').
        """
        self.lang = lang
        # PaddleOCR will be initialized lazily when needed

    async def extract_passport(self, image_bytes: bytes) -> PassportData:
        """Extract passport data using PaddleOCR.

        Args:
            image_bytes: Image file as bytes.

        Returns:
            Extracted passport data.
        """
        # For now, return empty PassportData (will implement actual OCR later)
        return PassportData()

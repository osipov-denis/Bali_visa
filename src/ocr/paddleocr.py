"""PaddleOCR engine."""
from .base import OCREngine, PassportData


class PaddleOCREngine(OCREngine):
    """PaddleOCR engine for passport extraction."""

    async def extract_passport(self, image_bytes: bytes) -> PassportData:
        """Extract passport data using PaddleOCR.

        Args:
            image_bytes: Image file as bytes.

        Returns:
            Extracted passport data.
        """
        # For now, return empty PassportData (will implement actual OCR later)
        return PassportData()

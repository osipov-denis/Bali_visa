"""EasyOCR engine."""
from .base import OCREngine, PassportData


class EasyOCREngine(OCREngine):
    """EasyOCR engine for passport extraction."""

    async def extract_passport(self, image_bytes: bytes) -> PassportData:
        """Extract passport data using EasyOCR.

        Args:
            image_bytes: Image file as bytes.

        Returns:
            Extracted passport data.
        """
        # For now, return empty PassportData (will implement actual OCR later)
        return PassportData()

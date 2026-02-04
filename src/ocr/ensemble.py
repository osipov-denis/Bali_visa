"""OCR ensemble voting system."""
from typing import List
from .base import OCREngine, PassportData


class OCREnsemble(OCREngine):
    """Ensemble of multiple OCR engines with voting."""

    def __init__(self, engines: List[OCREngine]):
        """Initialize ensemble with list of OCR engines.

        Args:
            engines: List of OCR engine instances.
        """
        self.engines = engines

    async def extract_passport(self, image_bytes: bytes) -> PassportData:
        """Extract passport data using ensemble voting.

        Args:
            image_bytes: Image file as bytes.

        Returns:
            Extracted passport data based on ensemble voting.
        """
        # For now, return empty PassportData (will implement voting logic later)
        return PassportData()

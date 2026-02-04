"""OCR engine base class."""
from abc import ABC, abstractmethod
from pydantic import BaseModel
from typing import Optional


class PassportData(BaseModel):
    """Extracted passport data."""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    nationality: Optional[str] = None
    passport_number: Optional[str] = None
    photo_url: Optional[str] = None


class OCREngine(ABC):
    """Base class for OCR engines."""

    @abstractmethod
    async def extract_passport(self, image_bytes: bytes) -> PassportData:
        """Extract passport data from image.

        Args:
            image_bytes: Image file as bytes.

        Returns:
            Extracted passport data.
        """
        pass

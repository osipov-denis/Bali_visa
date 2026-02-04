"""EasyOCR engine."""
import io
import re
from typing import Optional
import numpy as np
from PIL import Image
import easyocr
from .base import OCREngine, PassportData


class EasyOCREngine(OCREngine):
    """EasyOCR engine for passport extraction."""

    def __init__(self, languages: Optional[list[str]] = None):
        """Initialize EasyOCR engine.

        Args:
            languages: List of language codes for OCR. Defaults to ['en', 'ru'].
        """
        self.languages = languages or ['en', 'ru']
        # Initialize reader (lazy loading)
        self._reader = None

    @property
    def reader(self) -> easyocr.Reader:
        """Lazy-load EasyOCR reader."""
        if self._reader is None:
            self._reader = easyocr.Reader(self.languages, gpu=False)
        return self._reader

    async def extract_passport(self, image_bytes: bytes) -> PassportData:
        """Extract passport data using EasyOCR.

        Args:
            image_bytes: Image file as bytes.

        Returns:
            Extracted passport data.
        """
        # Convert bytes to PIL Image
        image = Image.open(io.BytesIO(image_bytes))

        # Convert PIL Image to numpy array
        image_np = np.array(image)

        # Perform OCR
        result = self.reader.readtext(image_np, detail=0)

        # Join all text for pattern matching
        text = ' '.join(result)

        # Extract passport data using regex patterns
        passport_data = self._parse_passport_text(text)

        return passport_data

    def _parse_passport_text(self, text: str) -> PassportData:
        """Parse passport information from OCR text.

        Args:
            text: OCR-extracted text.

        Returns:
            Parsed passport data.
        """
        # Common passport field patterns
        passport_number = self._extract_passport_number(text)
        date_of_birth = self._extract_date_of_birth(text)
        nationality = self._extract_nationality(text)

        # Name extraction (simplified - would need more sophisticated parsing)
        name_parts = self._extract_names(text)

        return PassportData(
            first_name=name_parts.get('first_name'),
            last_name=name_parts.get('last_name'),
            date_of_birth=date_of_birth,
            nationality=nationality,
            passport_number=passport_number,
        )

    def _extract_passport_number(self, text: str) -> Optional[str]:
        """Extract passport number from text."""
        # Match typical passport number patterns (e.g., A1234567, AB1234567)
        patterns = [
            r'[A-Z]{1,2}\d{6,9}',  # Letter(s) followed by 6-9 digits
            r'\d{9}',  # 9-digit passport number
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return None

    def _extract_date_of_birth(self, text: str) -> Optional[str]:
        """Extract date of birth from text."""
        # Match date patterns (DD.MM.YYYY or DD/MM/YYYY or similar)
        patterns = [
            r'(?i)(?:birth|born|dob)[:\s]*(\d{1,2}[\./]\d{1,2}[\./]\d{2,4})',
            r'(\d{2}[\./]\d{2}[\./]\d{2,4})',
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None

    def _extract_nationality(self, text: str) -> Optional[str]:
        """Extract nationality from text."""
        # Match nationality keyword followed by country name
        pattern = r'(?i)(?:nationality|national)[:\s]*([A-Z][A-Za-z]+)'
        match = re.search(pattern, text)
        if match:
            return match.group(1)
        return None

    def _extract_names(self, text: str) -> dict[str, Optional[str]]:
        """Extract first and last name from text."""
        # This is simplified - real implementation would need more sophisticated parsing
        # based on passport layout and MRZ (Machine Readable Zone)

        # Look for "Name" or "Surname" keywords
        surname_match = re.search(r'(?i)(?:surname|last name|family name)[:\s]*([A-Z][A-Za-z]+)', text)
        given_name_match = re.search(r'(?i)(?:given name|first name|forename)[:\s]*([A-Z][A-Za-z]+)', text)

        return {
            'last_name': surname_match.group(1) if surname_match else None,
            'first_name': given_name_match.group(1) if given_name_match else None,
        }

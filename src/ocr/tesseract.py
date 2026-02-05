"""Tesseract OCR engine with passport parsing."""
import io
import re
import asyncio
from typing import Optional
import numpy as np
from PIL import Image
import pytesseract
from .base import OCREngine, PassportData


class TesseractEngine(OCREngine):
    """Tesseract OCR engine for passport extraction."""

    def __init__(self, lang: str = 'eng', timeout: float = 30.0):
        """Initialize Tesseract engine.

        Args:
            lang: Language code for OCR (default: 'eng').
            timeout: Timeout in seconds for OCR processing.
        """
        self.lang = lang
        self.timeout = timeout

    async def extract_passport(self, image_bytes: bytes) -> PassportData:
        """Extract passport data using Tesseract.

        Args:
            image_bytes: Image file as bytes.

        Returns:
            Extracted passport data.
        """
        try:
            # Run OCR in thread pool to avoid blocking
            text = await asyncio.to_thread(
                self._extract_text,
                image_bytes,
                self.timeout
            )

            # Parse passport data from OCR text
            return self._parse_passport_text(text)

        except Exception as e:
            # Log error and return empty PassportData
            print(f"Tesseract OCR error: {e}")
            return PassportData()

    def _extract_text(self, image_bytes: bytes, timeout: float) -> str:
        """Extract text from image using Tesseract.

        Args:
            image_bytes: Image file as bytes.
            timeout: Timeout in seconds.

        Returns:
            Extracted text.
        """
        # Convert bytes to PIL Image
        image = Image.open(io.BytesIO(image_bytes))

        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')

        # Convert to numpy array (Tesseract prefers numpy arrays)
        image_np = np.array(image)

        # Configure Tesseract
        config = f'--psm 6 -l {self.lang}'

        # Extract text with timeout
        try:
            text = pytesseract.image_to_string(
                image_np,
                config=config,
                timeout=timeout
            )
            return text
        except pytesseract.TesseractError as e:
            raise Exception(f"Tesseract error: {e}")

    def _parse_passport_text(self, text: str) -> PassportData:
        """Parse passport information from OCR text.

        Args:
            text: OCR-extracted text.

        Returns:
            Parsed passport data.
        """
        # Clean up text
        text = ' '.join(text.split())

        # Extract fields using regex patterns
        passport_number = self._extract_passport_number(text)
        date_of_birth = self._extract_date_of_birth(text)
        nationality = self._extract_nationality(text)
        names = self._extract_names(text)

        return PassportData(
            first_name=names.get('first_name'),
            last_name=names.get('last_name'),
            date_of_birth=date_of_birth,
            nationality=nationality,
            passport_number=passport_number,
        )

    def _extract_passport_number(self, text: str) -> Optional[str]:
        """Extract passport number from text."""
        # Match typical passport number patterns
        patterns = [
            r'[A-Z]{1,2}\d{6,9}',  # Letter(s) followed by 6-9 digits
            r'\d{9}',  # 9-digit passport number
            r'Passport\s*[Nn]o[:\s]*([A-Z0-9]{6,9})',  # "Passport No: AB1234567"
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                # Extract matched group or entire match
                result = match.group(1) if match.lastindex else match.group(0)
                # Clean up (remove spaces, common OCR errors)
                result = result.replace(' ', '').replace('O', '0')
                if len(result) >= 6:
                    return result.upper()

        return None

    def _extract_date_of_birth(self, text: str) -> Optional[str]:
        """Extract date of birth from text."""
        # Match date patterns (DD.MM.YYYY or similar)
        patterns = [
            r'(?i)(?:birth|born|dob|date\s*of\s*birth)[:\s]*(\d{1,2}[\./]\d{1,2}[\./]\d{2,4})',
            r'(\d{2}[\./]\d{2}[\./]\d{2,4})',
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                date_str = match.group(1)
                # Normalize date separators
                date_str = date_str.replace('.', '.').replace('/', '.')
                return date_str

        return None

    def _extract_nationality(self, text: str) -> Optional[str]:
        """Extract nationality from text."""
        # Match nationality keyword followed by country name
        patterns = [
            r'(?i)(?:nationality|national)[:\s]*([A-Z][A-Za-z]+)',
            r'(?i)(?:Citizen|Citizenship)[:\s]*([A-Z][A-Za-z]+)',
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).capitalize()

        return None

    def _extract_names(self, text: str) -> dict[str, Optional[str]]:
        """Extract first and last name from text."""
        result = {'first_name': None, 'last_name': None}

        # Look for common name patterns
        patterns = [
            # Given Name / Surname
            (r'(?i)(?:given\s*name|first\s*name|forename)[:\s]*([A-Z][A-Za-z]+)', 'first_name'),
            (r'(?i)(?:surname|last\s*name|family\s*name)[:\s]*([A-Z][A-Za-z]+)', 'last_name'),
            # Name / Surname
            (r'(?i)^Name[:\s]*([A-Z][A-Za-z]+)\s+([A-Z][A-Za-z]+)', 'combined'),
        ]

        for pattern, field in patterns:
            match = re.search(pattern, text)
            if match:
                if field == 'combined':
                    # "Name: John Doe" -> first=John, last=Doe
                    result['first_name'] = match.group(1)
                    result['last_name'] = match.group(2)
                else:
                    result[field] = match.group(1)

        # If no explicit name fields found, try to find capitalized words
        if not result['first_name'] and not result['last_name']:
            # Look for sequences of capitalized words (likely names)
            words = text.split()
            cap_words = [w for w in words if w[0].isupper() and len(w) > 2 and w.isalpha()]

            if len(cap_words) >= 2:
                result['first_name'] = cap_words[0]
                result['last_name'] = cap_words[1]

        return result

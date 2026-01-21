"""
Base OCR Engine interface
"""
import logging
import re
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from ..models import PassportData
except ImportError:
    from models import PassportData

logger = logging.getLogger(__name__)


class BaseOCREngine(ABC):
    """Abstract base class for OCR engines"""
    
    name: str = "base"
    
    def __init__(self):
        self.logger = logging.getLogger(f"ocr.{self.name}")
        self._initialized = False
    
    @abstractmethod
    def initialize(self) -> bool:
        """Initialize the OCR engine. Return True if successful."""
        pass
    
    @abstractmethod
    def extract_text(self, image_path: str) -> str:
        """Extract raw text from image. Must be implemented by subclass."""
        pass
    
    def process(self, image_path: str) -> PassportData:
        """Process image and return passport data"""
        import time
        start_time = time.time()
        
        if not self._initialized:
            if not self.initialize():
                return PassportData(engine=self.name, confidence=0.0)
        
        try:
            raw_text = self.extract_text(image_path)
            data = self.parse_passport_data(raw_text)
            data.engine = self.name
            data.raw_text = raw_text
            data.processing_time = time.time() - start_time
            return data
        except Exception as e:
            self.logger.error(f"Error processing with {self.name}: {e}")
            return PassportData(engine=self.name, confidence=0.0, processing_time=time.time() - start_time)
    
    def parse_passport_data(self, text: str) -> PassportData:
        """Parse passport data from OCR text"""
        data = PassportData()
        
        if not text:
            return data
        
        text_upper = text.upper()
        text_clean = ' '.join(text_upper.split())
        
        # Try MRZ parsing first
        mrz_data = self._parse_mrz(text_clean)
        if mrz_data and mrz_data.confidence > 0.5:
            return mrz_data
        
        # Fallback to general text parsing
        data = self._parse_general_text(text_clean)
        return data
    
    def _parse_mrz(self, text: str) -> Optional[PassportData]:
        """Parse MRZ (Machine Readable Zone) from text"""
        data = PassportData()
        
        # Look for P<XXX pattern (passport + country)
        mrz_match = re.search(r'P[<\s]*([A-Z]{3})', text)
        if not mrz_match:
            return None
        
        data.issuing_country = mrz_match.group(1)
        data.nationality = mrz_match.group(1)
        
        # Extract MRZ-like content
        start_pos = mrz_match.start()
        mrz_text = text[start_pos:start_pos+200]
        mrz_clean = re.sub(r'[^A-Z0-9<]', '', mrz_text)
        
        # Parse name (SURNAME<<GIVEN<NAMES)
        name_match = re.search(r'P<[A-Z]{3}([A-Z]+)<<([A-Z<]+)', mrz_clean)
        if name_match:
            data.surname = name_match.group(1)
            data.given_names = name_match.group(2).replace('<', ' ').strip()
            data.full_name = f"{data.surname} {data.given_names}".strip()
            data.confidence = 0.7
        
        # Parse passport number (9 digits)
        passport_match = re.search(r'(\d{9})\d?', mrz_clean)
        if passport_match:
            data.passport_number = passport_match.group(1)
            data.confidence = max(data.confidence, 0.6)
        
        # Parse DOB (YYMMDD before sex marker)
        dob_match = re.search(r'(\d{6})\d?[MF<]', mrz_clean)
        if dob_match:
            data.date_of_birth = self._format_mrz_date(dob_match.group(1))
        
        # Parse expiry (YYMMDD after sex marker)
        expiry_match = re.search(r'[MF](\d{6})\d', mrz_clean)
        if expiry_match:
            data.expiry_date = self._format_mrz_date(expiry_match.group(1))
        
        # Parse sex
        if re.search(r'\d{6}\d?M', mrz_clean):
            data.sex = 'M'
        elif re.search(r'\d{6}\d?F', mrz_clean):
            data.sex = 'F'
        
        return data if data.confidence > 0 else None
    
    def _parse_general_text(self, text: str) -> PassportData:
        """Parse passport data from general OCR text"""
        data = PassportData()
        data.confidence = 0.3
        
        # Passport number patterns
        passport_patterns = [
            r'\b(\d{2}\s?\d{7})\b',  # Russian: 76 8965251
            r'\b(\d{9,10})\b',  # 9-10 digits
            r'\b([A-Z]{1,2}\d{6,9})\b',  # Letters + digits
        ]
        
        for pattern in passport_patterns:
            match = re.search(pattern, text)
            if match:
                number = re.sub(r'\s', '', match.group(1))
                if len(number) >= 7:
                    data.passport_number = number
                    data.confidence = 0.5
                    break
        
        # Date patterns
        dates = re.findall(r'\b(\d{2}[/.\-]\d{2}[/.\-]\d{4})\b', text)
        if len(dates) >= 1:
            data.date_of_birth = dates[0]
        if len(dates) >= 2:
            data.expiry_date = dates[-1]
        
        # Nationality
        nationalities = {
            'RUSSIAN': 'RUS', 'RUSSIA': 'RUS', 'RUS': 'RUS',
            'INDONESIA': 'IDN', 'IDN': 'IDN',
            'USA': 'USA', 'AMERICAN': 'USA',
            'FEDERATION': 'RUS',
        }
        for nat, code in nationalities.items():
            if nat in text:
                data.nationality = code
                break
        
        # Sex
        if ' M ' in text or '/M/' in text:
            data.sex = 'M'
        elif ' F ' in text or '/F/' in text:
            data.sex = 'F'
        
        return data
    
    def _format_mrz_date(self, date_str: str) -> str:
        """Format MRZ date (YYMMDD) to DD/MM/YYYY"""
        if len(date_str) != 6:
            return date_str
        try:
            yy = int(date_str[0:2])
            mm = date_str[2:4]
            dd = date_str[4:6]
            year = 2000 + yy if yy < 50 else 1900 + yy
            return f"{dd}/{mm}/{year}"
        except:
            return date_str

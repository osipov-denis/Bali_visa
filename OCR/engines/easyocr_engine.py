"""
EasyOCR Engine - PyTorch based, no system dependencies
"""
import logging
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from .base import BaseOCREngine
    from ..models import PassportData
except ImportError:
    from base import BaseOCREngine
    from models import PassportData

logger = logging.getLogger(__name__)

# Lazy loading for EasyOCR
_reader = None


def get_reader():
    global _reader
    if _reader is None:
        try:
            import easyocr
            logger.info("Initializing EasyOCR (first run downloads models ~100MB)...")
            _reader = easyocr.Reader(['en'], gpu=False, verbose=False)
            logger.info("EasyOCR initialized successfully")
        except ImportError:
            logger.error("EasyOCR not installed. Install with: pip install easyocr")
            return None
        except Exception as e:
            logger.error(f"Failed to initialize EasyOCR: {e}")
            return None
    return _reader


class EasyOCREngine(BaseOCREngine):
    """EasyOCR based recognition engine"""
    
    name = "easyocr"
    
    def initialize(self) -> bool:
        reader = get_reader()
        self._initialized = reader is not None
        return self._initialized
    
    def extract_text(self, image_path: str) -> str:
        reader = get_reader()
        if not reader:
            return ""
        
        try:
            self.logger.info(f"Processing with EasyOCR: {image_path}")
            results = reader.readtext(image_path)
            
            # Combine all detected text
            text_parts = []
            for bbox, text, conf in results:
                text_parts.append(text)
            
            combined = '\n'.join(text_parts)
            self.logger.debug(f"EasyOCR extracted {len(text_parts)} text blocks")
            return combined
        except Exception as e:
            self.logger.error(f"EasyOCR extraction error: {e}")
            return ""

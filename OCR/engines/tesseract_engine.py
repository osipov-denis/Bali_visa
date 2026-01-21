"""
Tesseract OCR Engine - Industry standard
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


class TesseractEngine(BaseOCREngine):
    """Tesseract OCR based recognition engine"""
    
    name = "tesseract"
    
    def __init__(self):
        super().__init__()
        self._pytesseract = None
        self._Image = None
    
    def initialize(self) -> bool:
        try:
            import pytesseract
            from PIL import Image, ImageEnhance
            
            # Test if tesseract is installed
            pytesseract.get_tesseract_version()
            
            self._pytesseract = pytesseract
            self._Image = Image
            self._ImageEnhance = ImageEnhance
            self._initialized = True
            logger.info("Tesseract initialized successfully")
            return True
        except ImportError:
            logger.error("pytesseract not installed. Install with: pip install pytesseract Pillow")
            return False
        except Exception as e:
            logger.warning(f"Tesseract not available (system install required): {e}")
            return False
    
    def extract_text(self, image_path: str) -> str:
        if not self._initialized:
            return ""
        
        try:
            self.logger.info(f"Processing with Tesseract: {image_path}")
            
            # Open and enhance image
            img = self._Image.open(image_path)
            
            # Enhance contrast for better OCR
            enhancer = self._ImageEnhance.Contrast(img)
            img = enhancer.enhance(2.0)
            
            # OCR with Tesseract
            text = self._pytesseract.image_to_string(img, lang='eng')
            
            self.logger.debug(f"Tesseract extracted {len(text)} characters")
            return text
        except Exception as e:
            self.logger.error(f"Tesseract extraction error: {e}")
            return ""

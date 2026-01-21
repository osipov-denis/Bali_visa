"""
PaddleOCR Engine - High accuracy, from Baidu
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

# Lazy loading for PaddleOCR
_ocr = None


def get_paddle_ocr():
    global _ocr
    if _ocr is None:
        try:
            from paddleocr import PaddleOCR
            logger.info("Initializing PaddleOCR (first run downloads models)...")
            _ocr = PaddleOCR(
                use_angle_cls=True,
                lang='en',
                use_gpu=False,
                show_log=False,
                rec_algorithm='SVTR_LCNet'  # Latest algorithm
            )
            logger.info("PaddleOCR initialized successfully")
        except ImportError:
            logger.error("PaddleOCR not installed. Install with: pip install paddleocr paddlepaddle")
            return None
        except Exception as e:
            logger.error(f"Failed to initialize PaddleOCR: {e}")
            return None
    return _ocr


class PaddleOCREngine(BaseOCREngine):
    """PaddleOCR based recognition engine"""
    
    name = "paddleocr"
    
    def initialize(self) -> bool:
        ocr = get_paddle_ocr()
        self._initialized = ocr is not None
        return self._initialized
    
    def extract_text(self, image_path: str) -> str:
        ocr = get_paddle_ocr()
        if not ocr:
            return ""
        
        try:
            self.logger.info(f"Processing with PaddleOCR: {image_path}")
            result = ocr.ocr(image_path, cls=True)
            
            if not result or not result[0]:
                return ""
            
            # Combine all detected text
            text_parts = []
            for line in result[0]:
                if line and len(line) >= 2:
                    text = line[1][0]  # Text content
                    text_parts.append(text)
            
            combined = '\n'.join(text_parts)
            self.logger.debug(f"PaddleOCR extracted {len(text_parts)} text blocks")
            return combined
        except Exception as e:
            self.logger.error(f"PaddleOCR extraction error: {e}")
            return ""

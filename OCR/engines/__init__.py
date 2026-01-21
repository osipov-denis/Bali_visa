"""OCR Engines"""
try:
    from .base import BaseOCREngine
    from .easyocr_engine import EasyOCREngine
    from .paddle_engine import PaddleOCREngine
    from .tesseract_engine import TesseractEngine
except ImportError:
    from base import BaseOCREngine
    from easyocr_engine import EasyOCREngine
    from paddle_engine import PaddleOCREngine
    from tesseract_engine import TesseractEngine

__all__ = ['BaseOCREngine', 'EasyOCREngine', 'PaddleOCREngine', 'TesseractEngine']

"""OCR engines for passport processing."""
from .base import OCREngine, PassportData
from .tesseract import TesseractEngine
from .easyocr import EasyOCREngine
from .paddleocr import PaddleOCREngine
from .ensemble import OCREnsemble

__all__ = ['OCREngine', 'PassportData', 'TesseractEngine', 'EasyOCREngine', 'PaddleOCREngine', 'OCREnsemble']

"""OCR engines for passport processing."""
from .base import OCREngine, PassportData
from .tesseract import TesseractEngine
from .paddleocr import PaddleOCREngine

__all__ = ['OCREngine', 'PassportData', 'TesseractEngine', 'PaddleOCREngine']

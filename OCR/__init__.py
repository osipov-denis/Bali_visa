"""
OCR Module - Multi-engine passport recognition with majority voting
"""
from .ocr_manager import OCRManager, extract_passport_data
from .models import PassportData, OCRResult

__all__ = ['OCRManager', 'extract_passport_data', 'PassportData', 'OCRResult']

"""Test OCR engine base class"""
import pytest
from src.ocr.base import OCREngine


def test_ocr_engine_interface():
    """Test that OCR engine has required interface"""
    # Test OCREngine is abstract
    with pytest.raises(TypeError):
        OCREngine()

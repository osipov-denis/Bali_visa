"""Test PaddleOCR engine"""
import pytest
from src.ocr.paddleocr import PaddleOCREngine
from src.ocr.base import PassportData


@pytest.mark.asyncio
async def test_paddleocr_engine_exists():
    """Test that PaddleOCREngine can be instantiated"""
    engine = PaddleOCREngine()

    assert engine is not None
    assert hasattr(engine, 'extract_passport')

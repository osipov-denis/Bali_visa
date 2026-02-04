"""Test EasyOCR engine"""
import pytest
from src.ocr.easyocr import EasyOCREngine
from src.ocr.base import PassportData


@pytest.mark.asyncio
async def test_easyocr_engine_exists():
    """Test that EasyOCREngine can be instantiated"""
    engine = EasyOCREngine()

    assert engine is not None
    assert hasattr(engine, 'extract_passport')


@pytest.mark.asyncio
async def test_easyocr_engine_returns_passport_data():
    """Test that extract_passport returns PassportData"""
    # Create minimal mock image (1x1 pixel PNG)
    # For now, test that it returns right type
    engine = EasyOCREngine()

    # Mock image bytes
    image_bytes = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIEND\xaeB`\x60\x82'

    # Should return PassportData (even if mostly empty)
    result = await engine.extract_passport(image_bytes)

    assert isinstance(result, PassportData)

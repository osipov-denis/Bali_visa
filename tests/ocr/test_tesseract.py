"""Test Tesseract OCR engine"""
import pytest
from src.ocr.tesseract import TesseractEngine
from src.ocr.base import PassportData


@pytest.mark.asyncio
async def test_tesseract_engine_exists():
    """Test that TesseractEngine can be instantiated"""
    engine = TesseractEngine()

    assert engine is not None
    assert hasattr(engine, 'extract_passport')


@pytest.mark.asyncio
async def test_tesseract_engine_returns_passport_data():
    """Test that extract_passport returns PassportData"""
    # Create minimal mock image (1x1 pixel PNG)
    # For now, test that it returns right type
    engine = TesseractEngine()

    # Mock image bytes
    image_bytes = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIEND\xaeB`\x60\x82'

    # Should return PassportData (even if mostly empty)
    result = await engine.extract_passport(image_bytes)

    assert isinstance(result, PassportData)

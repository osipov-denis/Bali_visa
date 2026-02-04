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
    # Create a minimal valid PNG image (1x1 red pixel)
    engine = EasyOCREngine()

    # Create a minimal valid 1x1 PNG image
    image_bytes = (
        b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
        b'\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0'
        b'\x00\x00\x00\x03\x00\x01\x00\x00\x00\x00IEND\xaeB`\x82'
    )

    # Should return PassportData (even if mostly empty)
    result = await engine.extract_passport(image_bytes)

    assert isinstance(result, PassportData)

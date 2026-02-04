"""Test EasyOCR engine"""
import pytest
import io
from PIL import Image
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
    engine = EasyOCREngine()

    # Create a minimal valid 1x1 PNG image using PIL
    img = Image.new('RGB', (1, 1), color='white')
    img_bytes_io = io.BytesIO()
    img.save(img_bytes_io, format='PNG')
    image_bytes = img_bytes_io.getvalue()

    # Should return PassportData (even if mostly empty)
    result = await engine.extract_passport(image_bytes)

    assert isinstance(result, PassportData)

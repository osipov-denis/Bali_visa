"""Test PaddleOCR engine"""
import pytest
from src.ocr.paddleocr import PaddleOCREngine
from src.ocr.base import PassportData


def test_paddleocr_engine_importable_from_module():
    """Test that PaddleOCREngine can be imported from src.ocr module"""
    from src.ocr import PaddleOCREngine as PaddleOCRFromModule

    assert PaddleOCREngine is PaddleOCRFromModule


@pytest.mark.asyncio
async def test_paddleocr_engine_exists():
    """Test that PaddleOCREngine can be instantiated"""
    engine = PaddleOCREngine()

    assert engine is not None
    assert hasattr(engine, 'extract_passport')


@pytest.mark.asyncio
async def test_paddleocr_engine_returns_passport_data():
    """Test that extract_passport returns PassportData"""
    engine = PaddleOCREngine()

    # Mock image bytes
    image_bytes = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIEND\xaeB`\x60\x82'

    # Should return PassportData (even if mostly empty)
    result = await engine.extract_passport(image_bytes)

    assert isinstance(result, PassportData)


@pytest.mark.asyncio
async def test_paddleocr_engine_supports_languages():
    """Test that PaddleOCREngine can be initialized with language parameter"""
    engine = PaddleOCREngine(lang='en')

    assert engine is not None
    assert hasattr(engine, 'extract_passport')
    assert engine.lang == 'en'


@pytest.mark.asyncio
async def test_paddleocr_engine_stores_language():
    """Test that PaddleOCREngine stores language parameter"""
    engine = PaddleOCREngine(lang='es')

    assert engine.lang == 'es'


@pytest.mark.asyncio
async def test_paddleocr_engine_supports_angle_classification():
    """Test that PaddleOCREngine supports angle classification parameter"""
    engine = PaddleOCREngine(lang='en', use_angle_cls=True)

    assert engine.use_angle_cls is True


@pytest.mark.asyncio
async def test_paddleocr_engine_default_angle_classification():
    """Test that PaddleOCREngine has default angle classification disabled"""
    engine = PaddleOCREngine()

    assert engine.use_angle_cls is False

"""Test OCR ensemble voting system"""
import pytest
import io
from PIL import Image
from unittest.mock import Mock, AsyncMock
from src.ocr.ensemble import OCREnsemble
from src.ocr.base import OCREngine, PassportData
from src.ocr.tesseract import TesseractEngine
from src.ocr.easyocr import EasyOCREngine
from src.ocr.paddleocr import PaddleOCREngine


def create_test_image() -> bytes:
    """Create a minimal valid test image."""
    img = Image.new('RGB', (100, 100), color='white')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    return img_bytes.read()


@pytest.mark.asyncio
async def test_ensemble_can_be_instantiated():
    """Test that OCREnsemble can be created with list of engines"""
    # Create mock engines
    mock_engine1 = Mock()
    mock_engine2 = Mock()
    mock_engine3 = Mock()

    ensemble = OCREnsemble([mock_engine1, mock_engine2, mock_engine3])

    assert ensemble is not None
    assert len(ensemble.engines) == 3


@pytest.mark.asyncio
async def test_ensemble_calls_all_engines():
    """Test that ensemble calls extract_passport on all engines"""
    # Create mock engines with async methods
    mock_engine1 = Mock()
    mock_engine1.extract_passport = AsyncMock(return_value=PassportData())

    mock_engine2 = Mock()
    mock_engine2.extract_passport = AsyncMock(return_value=PassportData())

    mock_engine3 = Mock()
    mock_engine3.extract_passport = AsyncMock(return_value=PassportData())

    ensemble = OCREnsemble([mock_engine1, mock_engine2, mock_engine3])

    # Call extract_passport
    image_bytes = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIEND\xaeB`\x60'
    await ensemble.extract_passport(image_bytes)

    # Verify all engines were called
    mock_engine1.extract_passport.assert_called_once_with(image_bytes)
    mock_engine2.extract_passport.assert_called_once_with(image_bytes)
    mock_engine3.extract_passport.assert_called_once_with(image_bytes)


@pytest.mark.asyncio
async def test_ensemble_majority_voting():
    """Test that ensemble uses majority voting for field values"""
    # Create mock engines with different results
    # Engine order: 2nd engine should win on first_name, 1st on others
    mock_engine1 = Mock()
    mock_engine1.extract_passport = AsyncMock(
        return_value=PassportData(
            first_name="Alice",
            last_name="Doe",
            passport_number="A1234567"
        )
    )

    mock_engine2 = Mock()
    mock_engine2.extract_passport = AsyncMock(
        return_value=PassportData(
            first_name="Bob",  # Different
            last_name="Smith",  # Different
            passport_number="A1234567"  # Same as engine 1
        )
    )

    mock_engine3 = Mock()
    mock_engine3.extract_passport = AsyncMock(
        return_value=PassportData(
            first_name="Bob",  # Same as engine 2 - MAJORITY
            last_name="Doe",  # Same as engine 1 - MAJORITY
            passport_number="A1234567"  # Same as engine 1 and 2 - MAJORITY
        )
    )

    ensemble = OCREnsemble([mock_engine1, mock_engine2, mock_engine3])

    # Call extract_passport
    image_bytes = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIEND\xaeB`\x60'
    result = await ensemble.extract_passport(image_bytes)

    # Verify majority voting results
    assert result.first_name == "Bob"  # Engine 2 and 3 agree
    assert result.last_name == "Doe"  # Engine 1 and 3 agree
    assert result.passport_number == "A1234567"  # All 3 agree


@pytest.mark.asyncio
async def test_ensemble_handles_none_values():
    """Test that ensemble handles None values correctly"""
    # Create mock engines with some None values
    mock_engine1 = Mock()
    mock_engine1.extract_passport = AsyncMock(
        return_value=PassportData(
            first_name="John",
            last_name=None,  # None
            passport_number="A1234567"
        )
    )

    mock_engine2 = Mock()
    mock_engine2.extract_passport = AsyncMock(
        return_value=PassportData(
            first_name=None,  # None
            last_name="Doe",
            passport_number="A1234567"
        )
    )

    mock_engine3 = Mock()
    mock_engine3.extract_passport = AsyncMock(
        return_value=PassportData(
            first_name="John",
            last_name="Doe",
            passport_number=None  # None
        )
    )

    ensemble = OCREnsemble([mock_engine1, mock_engine2, mock_engine3])

    # Call extract_passport
    image_bytes = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIEND\xaeB`\x60'
    result = await ensemble.extract_passport(image_bytes)

    # Verify results - non-None values should be selected
    assert result.first_name == "John"  # Engine 1 and 3 agree
    assert result.last_name == "Doe"  # Engine 2 and 3 agree
    assert result.passport_number == "A1234567"  # Engine 1 and 2 agree


@pytest.mark.asyncio
async def test_ensemble_handles_all_none_values():
    """Test that ensemble handles when all engines return None for a field"""
    # Create mock engines with all None values for some fields
    mock_engine1 = Mock()
    mock_engine1.extract_passport = AsyncMock(
        return_value=PassportData(
            first_name=None,
            last_name=None,
            passport_number=None
        )
    )

    mock_engine2 = Mock()
    mock_engine2.extract_passport = AsyncMock(
        return_value=PassportData(
            first_name=None,
            last_name=None,
            passport_number=None
        )
    )

    mock_engine3 = Mock()
    mock_engine3.extract_passport = AsyncMock(
        return_value=PassportData(
            first_name=None,
            last_name=None,
            passport_number=None
        )
    )

    ensemble = OCREnsemble([mock_engine1, mock_engine2, mock_engine3])

    # Call extract_passport
    image_bytes = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIEND\xaeB`\x60'
    result = await ensemble.extract_passport(image_bytes)

    # Verify all fields are None
    assert result.first_name is None
    assert result.last_name is None
    assert result.passport_number is None


@pytest.mark.asyncio
async def test_ensemble_with_real_engines():
    """Test that ensemble can be instantiated with real OCR engines"""
    # Create ensemble with real OCR engines
    engines = [
        TesseractEngine(),
        EasyOCREngine(),
        PaddleOCREngine()
    ]

    ensemble = OCREnsemble(engines)

    assert ensemble is not None
    assert len(ensemble.engines) == 3
    assert all(isinstance(engine, OCREngine) for engine in ensemble.engines)

    # Test that it can process an image (even if results are empty)
    image_bytes = create_test_image()
    result = await ensemble.extract_passport(image_bytes)

    # Should return PassportData (even if mostly empty for now)
    assert isinstance(result, PassportData)

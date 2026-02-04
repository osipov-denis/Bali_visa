"""Test OCR ensemble voting system"""
import pytest
from unittest.mock import Mock, AsyncMock
from src.ocr.ensemble import OCREnsemble
from src.ocr.base import PassportData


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

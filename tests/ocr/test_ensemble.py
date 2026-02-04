"""Test OCR ensemble voting system"""
import pytest
from src.ocr.ensemble import OCREnsemble
from src.ocr.base import PassportData


@pytest.mark.asyncio
async def test_ensemble_can_be_instantiated():
    """Test that OCREnsemble can be created with list of engines"""
    # Create mock engines
    from unittest.mock import Mock

    mock_engine1 = Mock()
    mock_engine2 = Mock()
    mock_engine3 = Mock()

    ensemble = OCREnsemble([mock_engine1, mock_engine2, mock_engine3])

    assert ensemble is not None
    assert len(ensemble.engines) == 3

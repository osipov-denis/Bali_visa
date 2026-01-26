"""
Unit tests for OCR service.

Tests async wrapper, caching, and error handling.
"""
import pytest
from unittest.mock import Mock, patch, AsyncMock
from pathlib import Path


@pytest.mark.unit
@pytest.mark.asyncio
class TestOCRService:
    """Test suite for OCR service."""

    @patch('services.ocr_service.extract_passport_data')
    async def test_scan_passport_returns_result(self, mock_extract, temp_test_dir):
        """Test that OCR service returns results."""
        from services.ocr_service import scan_passport_async

        # Create a test file
        test_file = temp_test_dir / "passport.jpg"
        test_file.write_bytes(b"fake image data")

        # Mock OCR result
        mock_result = Mock()
        mock_result.success = True
        mock_result.confidence = 0.95
        mock_result.data = {
            "passport_number": "123456789",
            "full_name": "IVANOV IVAN",
            "nationality": "RUS"
        }
        mock_extract.return_value = mock_result

        # Call service
        result = await scan_passport_async(str(test_file), file_id="test_123")

        assert result is not None
        assert "final" in result
        assert result["final"]["passport_number"] == "123456789"

    @patch('services.ocr_service.redis')
    @patch('services.ocr_service.extract_passport_data')
    async def test_ocr_cache_hit(self, mock_extract, mock_redis, temp_test_dir):
        """Test that cached results are returned."""
        from services.ocr_service import scan_passport_async

        test_file = temp_test_dir / "passport.jpg"
        test_file.write_bytes(b"fake image data")

        # Mock Redis with cached data
        cached_data = {
            "final": {
                "passport_number": "CACHED123",
                "full_name": "CACHED NAME"
            }
        }
        mock_redis_client = AsyncMock()
        mock_redis_client.get.return_value = str(cached_data).encode()
        mock_redis.from_url.return_value = mock_redis_client

        result = await scan_passport_async(str(test_file), file_id="test_123")

        # Extract should not be called due to cache hit
        mock_extract.assert_not_called()

    async def test_scan_passport_with_invalid_file(self):
        """Test OCR service with invalid file path."""
        from services.ocr_service import scan_passport_async

        with pytest.raises((FileNotFoundError, Exception)):
            await scan_passport_async("/nonexistent/file.jpg", file_id="test")

    @patch('services.ocr_service.extract_passport_data')
    async def test_scan_passport_with_pdf(self, mock_extract, temp_test_dir):
        """Test OCR service with PDF file."""
        from services.ocr_service import scan_passport_async

        test_file = temp_test_dir / "passport.pdf"
        test_file.write_bytes(b"%PDF-1.4 fake pdf data")

        mock_result = Mock()
        mock_result.success = True
        mock_result.confidence = 0.90
        mock_result.data = {"passport_number": "PDF123"}
        mock_extract.return_value = mock_result

        result = await scan_passport_async(str(test_file), file_id="test_pdf")

        assert result is not None
        mock_extract.assert_called_once()

    @patch('services.ocr_service.extract_passport_data')
    async def test_scan_passport_low_confidence(self, mock_extract, temp_test_dir):
        """Test OCR service with low confidence result."""
        from services.ocr_service import scan_passport_async

        test_file = temp_test_dir / "passport.jpg"
        test_file.write_bytes(b"fake image data")

        mock_result = Mock()
        mock_result.success = True
        mock_result.confidence = 0.40  # Low confidence
        mock_result.data = {"passport_number": "UNCLEAR"}
        mock_extract.return_value = mock_result

        result = await scan_passport_async(str(test_file), file_id="low_conf")

        assert result is not None
        # Service should still return result even with low confidence


@pytest.mark.unit
class TestOCRCacheKey:
    """Test cache key generation."""

    def test_cache_key_generation(self):
        """Test that cache keys are generated consistently."""
        from services.ocr_service import _generate_cache_key

        file_id = "test_file_123"
        key1 = _generate_cache_key(file_id)
        key2 = _generate_cache_key(file_id)

        assert key1 == key2
        assert "ocr:passport:" in key1

    def test_cache_key_different_for_different_files(self):
        """Test that different files get different cache keys."""
        from services.ocr_service import _generate_cache_key

        key1 = _generate_cache_key("file_1")
        key2 = _generate_cache_key("file_2")

        assert key1 != key2


@pytest.mark.unit
class TestOCRMetrics:
    """Test Prometheus metrics integration."""

    @patch('services.ocr_service.METRICS_ENABLED', True)
    @patch('services.ocr_service.ocr_processing_time')
    @patch('services.ocr_service.extract_passport_data')
    async def test_metrics_recorded(self, mock_extract, mock_metric, temp_test_dir):
        """Test that metrics are recorded during OCR."""
        from services.ocr_service import scan_passport_async

        test_file = temp_test_dir / "passport.jpg"
        test_file.write_bytes(b"fake image data")

        mock_result = Mock()
        mock_result.success = True
        mock_result.confidence = 0.95
        mock_result.data = {"passport_number": "123"}
        mock_extract.return_value = mock_result

        await scan_passport_async(str(test_file), file_id="metrics_test")

        # Verify histogram was called (time tracking)
        assert mock_metric.time.called or mock_metric.observe.called

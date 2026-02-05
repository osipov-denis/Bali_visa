"""Test API performance requirements"""
import pytest
import time
import io
from fastapi.testclient import TestClient
from src.api.app import app
from PIL import Image


def create_test_passport_image(size=(1000, 1500)) -> bytes:
    """Create a larger test image to simulate passport photo."""
    img = Image.new('RGB', size, color='white')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    return img_bytes.read()


@pytest.mark.asyncio
async def test_ocr_extraction_performance_under_60_seconds():
    """Test that OCR extraction completes in under 60 seconds"""
    with TestClient(app) as client:
        # Create test image
        image_bytes = create_test_passport_image()

        # Measure time
        start_time = time.time()

        files = {"file": ("passport.png", io.BytesIO(image_bytes), "image/png")}
        response = client.post("/api/v1/ocr/extract-passport", files=files)

        end_time = time.time()
        elapsed_time = end_time - start_time

        # Should complete within 60 seconds
        assert elapsed_time < 60.0, f"OCR extraction took {elapsed_time:.2f}s, expected < 60s"

        # Should return valid response
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_ocr_ensemble_performance_under_60_seconds():
    """Test that ensemble OCR processing completes in under 60 seconds"""
    # This tests the full ensemble with all 3 engines
    from src.ocr.ensemble import OCREnsemble
    from src.ocr.tesseract import TesseractEngine
    from src.ocr.easyocr import EasyOCREngine
    from src.ocr.paddleocr import PaddleOCREngine

    # Create ensemble with all 3 engines
    engines = [
        TesseractEngine(),
        EasyOCREngine(),
        PaddleOCREngine()
    ]
    ensemble = OCREnsemble(engines)

    # Create test image
    image_bytes = create_test_passport_image()

    # Measure time
    start_time = time.time()

    # Process with ensemble
    result = await ensemble.extract_passport(image_bytes)

    end_time = time.time()
    elapsed_time = end_time - start_time

    # Should complete within 60 seconds even with 3 engines
    assert elapsed_time < 60.0, f"Ensemble OCR took {elapsed_time:.2f}s, expected < 60s"

    # Should return valid result
    assert result is not None


@pytest.mark.asyncio
async def test_visa_check_performance_under_10_seconds():
    """Test that visa status check completes in under 10 seconds"""
    with TestClient(app) as client:
        # Login first
        login_response = client.post("/api/v1/auth/login", json={
            "username": "admin",
            "password": "admin123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Measure time
        start_time = time.time()

        response = client.post("/api/v1/visa/check", json={
            "passport_number": "AB1234567",
            "email": "test@example.com"
        }, headers=headers)

        end_time = time.time()
        elapsed_time = end_time - start_time

        # Should complete within 10 seconds (includes auth overhead)
        assert elapsed_time < 10.0, f"Visa check took {elapsed_time:.2f}s, expected < 10s"

        # Should return valid response
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_concurrent_ocr_requests_performance():
    """Test that multiple concurrent OCR requests complete in reasonable time"""
    import asyncio

    async def process_single_image():
        """Process a single OCR request."""
        with TestClient(app) as client:
            image_bytes = create_test_passport_image()
            files = {"file": ("passport.png", io.BytesIO(image_bytes), "image/png")}
            start = time.time()
            response = client.post("/api/v1/ocr/extract-passport", files=files)
            elapsed = time.time() - start
            return response.status_code == 200, elapsed

    # Process 3 images concurrently
    start_time = time.time()

    results = await asyncio.gather(
        process_single_image(),
        process_single_image(),
        process_single_image()
    )

    end_time = time.time()
    total_elapsed = end_time - start_time

    # All requests should succeed
    success_times = [elapsed for success, elapsed in results if success]
    assert len(success_times) == 3, "Not all OCR requests succeeded"

    # Total time should be less than 3x single request time (concurrent processing)
    # but we allow some overhead, so check it's under 90 seconds total
    assert total_elapsed < 90.0, f"Concurrent OCR took {total_elapsed:.2f}s, expected < 90s"

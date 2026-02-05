"""Test OCR API endpoints"""
import pytest
from fastapi.testclient import TestClient
from src.api.app import app
from unittest.mock import AsyncMock, patch


def test_ocr_endpoint_exists():
    """Test that OCR endpoint is registered"""
    with TestClient(app) as client:
        # Get OpenAPI schema to check registered routes
        response = client.get("/openapi.json")

        assert response.status_code == 200
        openapi_schema = response.json()

        # Check that OCR endpoint is registered
        assert "/api/v1/ocr/extract-passport" in openapi_schema["paths"]


def test_ocr_endpoint_accepts_file_upload():
    """Test that OCR endpoint accepts multipart file uploads"""
    from io import BytesIO

    with TestClient(app) as client:
        # Create a minimal PNG image (1x1 pixel)
        image_content = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0\x00\x00\x00\x03\x00\x01\x00\x00\x00\x00IEND\xaeB`\x60'

        files = {"file": ("test.png", BytesIO(image_content), "image/png")}
        response = client.post("/api/v1/ocr/extract-passport", files=files)

        # Should accept the request and return 200
        assert response.status_code == 200


def test_ocr_endpoint_returns_passport_data_structure():
    """Test that OCR endpoint returns valid PassportData structure"""
    from io import BytesIO

    with TestClient(app) as client:
        # Create a minimal PNG image
        image_content = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0\x00\x00\x00\x03\x00\x01\x00\x00\x00\x00IEND\xaeB`\x60'

        files = {"file": ("test.png", BytesIO(image_content), "image/png")}
        response = client.post("/api/v1/ocr/extract-passport", files=files)

        assert response.status_code == 200
        data = response.json()

        # Verify response has PassportData fields
        assert "first_name" in data
        assert "last_name" in data
        assert "date_of_birth" in data
        assert "nationality" in data
        assert "passport_number" in data
        assert "photo_url" in data


@pytest.mark.asyncio
async def test_ocr_endpoint_processes_image_with_ocr_engine():
    """Test that OCR endpoint uses OCR engine to process image"""
    from io import BytesIO
    from src.ocr.base import PassportData
    from src.ocr.tesseract import TesseractEngine

    with TestClient(app) as client:
        # Create a minimal PNG image
        image_content = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0\x00\x00\x00\x03\x00\x01\x00\x00\x00\x00IEND\xaeB`\x60'

        # Mock the OCR engine to return known data
        mock_passport_data = PassportData(
            first_name="John",
            last_name="Doe",
            passport_number="AB1234567"
        )

        with patch.object(TesseractEngine, 'extract_passport', new_callable=AsyncMock) as mock_extract:
            mock_extract.return_value = mock_passport_data

            files = {"file": ("test.png", BytesIO(image_content), "image/png")}
            response = client.post("/api/v1/ocr/extract-passport", files=files)

            assert response.status_code == 200
            data = response.json()

            # Verify the OCR engine was called and its data returned
            mock_extract.assert_called_once()
            assert data["first_name"] == "John"
            assert data["last_name"] == "Doe"
            assert data["passport_number"] == "AB1234567"


def test_ocr_endpoint_returns_400_for_missing_file():
    """Test that OCR endpoint returns 400 when no file is provided"""
    with TestClient(app) as client:
        # Send request without file
        response = client.post("/api/v1/ocr/extract-passport")

        # FastAPI automatically validates required UploadFile
        assert response.status_code == 422  # Unprocessable Entity for missing required field


def test_ocr_endpoint_handles_empty_file():
    """Test that OCR endpoint handles empty file gracefully"""
    from io import BytesIO

    with TestClient(app) as client:
        # Send empty file
        files = {"file": ("empty.png", BytesIO(b""), "image/png")}
        response = client.post("/api/v1/ocr/extract-passport", files=files)

        # Should return 400 for empty file
        assert response.status_code == 400
        assert "Empty file" in response.json()["detail"]


def test_ocr_endpoint_handles_non_image_file():
    """Test that OCR endpoint handles non-image files"""
    from io import BytesIO

    with TestClient(app) as client:
        # Send text file instead of image
        files = {"file": ("test.txt", BytesIO(b"not an image"), "text/plain")}
        response = client.post("/api/v1/ocr/extract-passport", files=files)

        # Should attempt to process (may fail later in OCR pipeline)
        # For now, just verify it doesn't crash
        assert response.status_code in [200, 400, 422]


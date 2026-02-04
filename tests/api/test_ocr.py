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


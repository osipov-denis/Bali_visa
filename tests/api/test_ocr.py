"""Test OCR API endpoints"""
import pytest
from fastapi.testclient import TestClient
from src.api.app import app


def test_ocr_endpoint_exists():
    """Test that OCR endpoint is registered"""
    with TestClient(app) as client:
        # Get OpenAPI schema to check registered routes
        response = client.get("/openapi.json")

        assert response.status_code == 200
        openapi_schema = response.json()

        # Check that OCR endpoint is registered
        assert "/api/v1/ocr/extract-passport" in openapi_schema["paths"]

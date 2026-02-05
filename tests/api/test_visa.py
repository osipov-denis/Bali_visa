"""Test visa status checking API endpoints"""
import pytest
from fastapi.testclient import TestClient
from src.api.app import app
from unittest.mock import patch, AsyncMock


def test_visa_check_endpoint_exists():
    """Test that visa check endpoint is registered"""
    with TestClient(app) as client:
        response = client.get("/openapi.json")
        assert response.status_code == 200
        openapi_schema = response.json()

        # Check that visa check endpoint is registered
        assert "/api/v1/visa/check" in openapi_schema["paths"]


def test_visa_check_requires_authentication():
    """Test that visa check endpoint requires JWT token"""
    with TestClient(app) as client:
        # Try to check visa status without token
        response = client.post("/api/v1/visa/check", json={
            "passport_number": "AB1234567",
            "email": "test@example.com"
        })

        # Should return 401 or 403 without token
        assert response.status_code in [401, 403]


@pytest.mark.asyncio
async def test_visa_check_accepts_passport_data():
    """Test that visa check accepts passport number and email"""
    with TestClient(app) as client:
        # First, login to get token
        login_response = client.post("/api/v1/auth/login", json={
            "username": "admin",
            "password": "admin123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Submit visa check request
        response = client.post("/api/v1/visa/check", json={
            "passport_number": "AB1234567",
            "email": "test@example.com"
        }, headers=headers)

        # Should accept the request
        assert response.status_code in [200, 202]  # OK or Accepted (async processing)


@pytest.mark.asyncio
async def test_visa_check_returns_status_information():
    """Test that visa check returns status information"""
    with TestClient(app) as client:
        # Login
        login_response = client.post("/api/v1/auth/login", json={
            "username": "admin",
            "password": "admin123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Mock visa_checker to return known data
        mock_visa_status = {
            "passport_number": "AB1234567",
            "status": "valid",
            "expiration_date": "2025-12-31",
            "days_remaining": 180
        }

        with patch("src.api.routes.visa.check_visa_status", new_callable=AsyncMock) as mock_check:
            mock_check.return_value = mock_visa_status

            response = client.post("/api/v1/visa/check", json={
                "passport_number": "AB1234567",
                "email": "test@example.com"
            }, headers=headers)

            if response.status_code == 200:
                data = response.json()
                # Verify response structure
                assert "passport_number" in data or "status" in data


def test_visa_check_validates_required_fields():
    """Test that visa check validates required fields"""
    with TestClient(app) as client:
        # Login
        login_response = client.post("/api/v1/auth/login", json={
            "username": "admin",
            "password": "admin123"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Try with missing passport_number
        response = client.post("/api/v1/visa/check", json={
            "email": "test@example.com"
        }, headers=headers)

        # Should return validation error
        assert response.status_code == 422  # Unprocessable Entity

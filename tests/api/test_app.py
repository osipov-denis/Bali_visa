"""Test FastAPI application setup"""


def test_root_endpoint_returns_welcome():
    """Test that root endpoint returns welcome message"""
    from fastapi.testclient import TestClient
    from src.api.app import app

    with TestClient(app) as client:
        response = client.get("/")

        assert response.status_code == 200
        assert "Bali Visa API" in response.json()["message"]

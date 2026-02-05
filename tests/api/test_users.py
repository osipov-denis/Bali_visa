"""Test user API endpoints"""
import pytest
from fastapi.testclient import TestClient
from src.api.app import app


def test_get_users_empty_list():
    """Test GET /users returns empty list initially"""
    client = TestClient(app)

    # First, login to get JWT token
    login_response = client.post("/api/v1/auth/login", json={
        "username": "admin",
        "password": "admin123"
    })
    assert login_response.status_code == 200

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Now access protected endpoint
    response = client.get("/api/v1/users", headers=headers)

    assert response.status_code == 200
    assert response.json() == []

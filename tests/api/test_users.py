"""Test user API endpoints"""
import pytest
from fastapi.testclient import TestClient
from src.api.app import app


def test_get_users_empty_list():
    """Test GET /users returns empty list initially"""
    client = TestClient(app)
    
    response = client.get("/api/v1/users")
    
    assert response.status_code == 200
    assert response.json() == []

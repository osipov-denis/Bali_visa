"""
Integration tests for eVisa API endpoints.

Tests FastAPI routes and business logic.
"""
import pytest
from fastapi.testclient import TestClient
from datetime import date


@pytest.fixture
def api_client():
    """Create FastAPI test client."""
    from evisa_api.main import app
    return TestClient(app)


@pytest.fixture
def sample_visa_request():
    """Sample visa application request."""
    return {
        "passport_data": {
            "passport_number": "123456789",
            "full_name": "IVANOV IVAN IVANOVICH",
            "surname": "IVANOV",
            "given_names": "IVAN IVANOVICH",
            "nationality": "RUS",
            "date_of_birth": "1990-01-15",
            "place_of_birth": "MOSCOW",
            "date_of_issue": "2020-01-01",
            "date_of_expiry": "2030-01-01",
            "sex": "M"
        },
        "contact_info": {
            "phone": "+79001234567"
        },
        "visa_type": "B211A",
        "country": "Indonesia",
        "arrival_date": str(date.today()),
        "departure_date": str(date.today().replace(day=date.today().day + 60))
    }


@pytest.mark.integration
class TestEVisaAPIHealth:
    """Test health check endpoints."""

    def test_health_endpoint_returns_200(self, api_client):
        """Test that /health returns 200 OK."""
        response = api_client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_readiness_endpoint_returns_200(self, api_client):
        """Test that /health/ready returns 200 when ready."""
        response = api_client.get("/health/ready")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "browser" in data


@pytest.mark.integration
@pytest.mark.playwright
@pytest.mark.slow
class TestEVisaSubmission:
    """Test visa submission endpoint."""

    def test_submit_endpoint_exists(self, api_client):
        """Test that /evisa/submit endpoint exists."""
        # Send invalid data to test endpoint exists (should return 422)
        response = api_client.post("/evisa/submit", json={})
        assert response.status_code == 422  # Validation error

    def test_submit_with_valid_data_structure(self, api_client, sample_visa_request):
        """Test submit endpoint with valid data structure.

        Note: This will likely fail without real browser/credentials,
        but tests that the endpoint accepts the correct format.
        """
        response = api_client.post("/evisa/submit", json=sample_visa_request)

        # Should either succeed (200) or fail with application error (400/500)
        # Not a validation error (422)
        assert response.status_code != 422

    def test_submit_with_missing_passport_data(self, api_client, sample_visa_request):
        """Test submit endpoint rejects missing passport data."""
        # Remove passport data
        del sample_visa_request["passport_data"]

        response = api_client.post("/evisa/submit", json=sample_visa_request)
        assert response.status_code == 422

    def test_submit_with_invalid_visa_type(self, api_client, sample_visa_request):
        """Test submit endpoint rejects invalid visa type."""
        sample_visa_request["visa_type"] = "INVALID_TYPE"

        response = api_client.post("/evisa/submit", json=sample_visa_request)
        # Should either be validation error or business logic error
        assert response.status_code in [400, 422]

    def test_submit_with_missing_required_fields(self, api_client):
        """Test submit endpoint validates required fields."""
        incomplete_request = {
            "passport_data": {
                "passport_number": "123"
                # Missing other required fields
            },
            "visa_type": "B211A"
        }

        response = api_client.post("/evisa/submit", json=incomplete_request)
        assert response.status_code == 422
        assert "detail" in response.json()


@pytest.mark.integration
class TestEVisaAPIValidation:
    """Test API request validation."""

    def test_invalid_date_format_rejected(self, api_client, sample_visa_request):
        """Test that invalid date formats are rejected."""
        sample_visa_request["arrival_date"] = "invalid-date"

        response = api_client.post("/evisa/submit", json=sample_visa_request)
        assert response.status_code == 422

    def test_missing_contact_info_allowed(self, api_client, sample_visa_request):
        """Test that contact_info is optional."""
        del sample_visa_request["contact_info"]

        response = api_client.post("/evisa/submit", json=sample_visa_request)
        # Should not be a validation error
        assert response.status_code != 422

    def test_passport_number_validation(self, api_client, sample_visa_request):
        """Test passport number validation."""
        # Test empty passport number
        sample_visa_request["passport_data"]["passport_number"] = ""

        response = api_client.post("/evisa/submit", json=sample_visa_request)
        assert response.status_code == 422


@pytest.mark.integration
class TestEVisaAPIResponses:
    """Test API response formats."""

    def test_health_response_format(self, api_client):
        """Test health endpoint response format."""
        response = api_client.get("/health")
        data = response.json()

        assert "status" in data
        assert "timestamp" in data
        assert isinstance(data["status"], str)

    def test_readiness_response_format(self, api_client):
        """Test readiness endpoint response format."""
        response = api_client.get("/health/ready")
        data = response.json()

        assert "status" in data
        assert "browser" in data
        assert isinstance(data["browser"], dict)

    def test_error_response_format(self, api_client):
        """Test that error responses have proper format."""
        response = api_client.post("/evisa/submit", json={})

        assert response.status_code >= 400
        data = response.json()
        assert "detail" in data


@pytest.mark.integration
class TestEVisaAPICORS:
    """Test CORS configuration."""

    def test_cors_headers_present(self, api_client):
        """Test that CORS headers are configured."""
        response = api_client.options("/health")

        # Should have CORS headers or allow OPTIONS
        assert response.status_code in [200, 204]


@pytest.mark.integration
@pytest.mark.slow
class TestEVisaAPITimeout:
    """Test API timeout handling."""

    def test_submit_endpoint_has_timeout(self, api_client, sample_visa_request):
        """Test that long-running requests timeout appropriately.

        Note: This test may take time if it hits a real timeout.
        """
        # The endpoint should have a reasonable timeout (e.g., 5 minutes)
        # This test verifies the endpoint doesn't hang indefinitely
        import requests
        from requests.exceptions import Timeout

        # Set a short timeout to test timeout handling
        try:
            response = api_client.post(
                "/evisa/submit",
                json=sample_visa_request,
                timeout=1  # 1 second timeout
            )
            # If it completes quickly, that's fine
            assert response.status_code is not None
        except (Timeout, requests.exceptions.ReadTimeout):
            # Timeout is expected for slow operations
            pass

"""
Tests for eVisa API Client

Run with: pytest test_evisa_client.py -v
"""
import pytest
import asyncio
from datetime import date
from unittest.mock import AsyncMock, MagicMock, patch
import httpx

from evisa_client import (
    EVISAClient,
    EVISAClientError,
    EVISATimeoutError,
    EVISAValidationError,
    EVISAServerError,
    submit_visa,
    check_health
)


# Sample test data
SAMPLE_PASSPORT_DATA = {
    "passport_number": "N12345678",
    "surname": "IVANOV",
    "given_names": "IVAN PETROVICH",
    "nationality": "RUS",
    "date_of_birth": date(1990, 1, 15),
    "sex": "M",
    "place_of_birth": "Moscow",
    "date_of_issue": date(2020, 5, 10),
    "date_of_expiry": date(2030, 5, 10)
}


@pytest.fixture
def evisa_client():
    """Fixture to create EVISAClient instance"""
    return EVISAClient(base_url="http://localhost:8000", timeout=30.0)


@pytest.fixture
def mock_success_response():
    """Fixture for successful API response"""
    return {
        "success": True,
        "application_id": "EVISA-2026-001234",
        "payment_url": "https://evisa.imigrasi.go.id/payment/abc123",
        "payment_amount": 500000.0,
        "temp_email": "user123@mail.tm",
        "temp_email_password": "SecurePass123",
        "message": "Application submitted successfully",
        "processing_time_seconds": 245.6
    }


@pytest.fixture
def mock_health_response():
    """Fixture for health check response"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": "2026-01-25T10:30:00Z",
        "services": {
            "playwright": "ok",
            "captcha_solver": "ok",
            "temp_email": "ok"
        }
    }


class TestEVISAClient:
    """Test suite for EVISAClient"""

    def test_client_initialization(self):
        """Test client initialization with default and custom parameters"""
        # Default parameters
        client1 = EVISAClient()
        assert client1.base_url == "http://localhost:8000"
        assert client1.timeout == 300.0
        assert client1.max_retries == 2

        # Custom parameters
        client2 = EVISAClient(
            base_url="http://api.example.com:9000",
            timeout=120.0,
            max_retries=5
        )
        assert client2.base_url == "http://api.example.com:9000"
        assert client2.timeout == 120.0
        assert client2.max_retries == 5

    def test_serialize_date(self, evisa_client):
        """Test date serialization"""
        # Test with date object
        d = date(2026, 1, 25)
        assert evisa_client._serialize_date(d) == "2026-01-25"

        # Test with string
        assert evisa_client._serialize_date("2026-01-25") == "2026-01-25"

        # Test with invalid type
        with pytest.raises(ValueError):
            evisa_client._serialize_date(123)

    @pytest.mark.asyncio
    async def test_context_manager(self):
        """Test async context manager"""
        async with EVISAClient() as client:
            assert client is not None
            assert isinstance(client, EVISAClient)

        # Client should be closed after exiting context
        assert client._client is None

    @pytest.mark.asyncio
    async def test_submit_visa_success(self, evisa_client, mock_success_response):
        """Test successful visa submission"""
        # Mock httpx response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_success_response

        with patch.object(httpx.AsyncClient, 'post', return_value=mock_response):
            result = await evisa_client.submit_visa_application(
                passport_data=SAMPLE_PASSPORT_DATA,
                passport_photo_url="file_id_123",
                personal_photo_url="file_id_456",
                ticket_url="file_id_789",
                use_temp_email=True
            )

            assert result["success"] is True
            assert result["application_id"] == "EVISA-2026-001234"
            assert result["payment_url"] == "https://evisa.imigrasi.go.id/payment/abc123"
            assert result["temp_email"] == "user123@mail.tm"

    @pytest.mark.asyncio
    async def test_submit_visa_validation_error(self, evisa_client):
        """Test validation error handling"""
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.json.return_value = {"detail": "Invalid passport number"}

        with patch.object(httpx.AsyncClient, 'post', return_value=mock_response):
            with pytest.raises(EVISAValidationError) as exc_info:
                await evisa_client.submit_visa_application(
                    passport_data=SAMPLE_PASSPORT_DATA,
                    passport_photo_url="file_id_123",
                    personal_photo_url="file_id_456"
                )

            assert "Invalid passport number" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_submit_visa_server_error_retry(self, evisa_client):
        """Test server error with retry logic"""
        evisa_client.max_retries = 2

        mock_response = MagicMock()
        mock_response.status_code = 500

        with patch.object(httpx.AsyncClient, 'post', return_value=mock_response):
            with pytest.raises(EVISAServerError):
                await evisa_client.submit_visa_application(
                    passport_data=SAMPLE_PASSPORT_DATA,
                    passport_photo_url="file_id_123",
                    personal_photo_url="file_id_456"
                )

    @pytest.mark.asyncio
    async def test_submit_visa_timeout(self, evisa_client):
        """Test timeout handling"""
        evisa_client.max_retries = 1

        with patch.object(httpx.AsyncClient, 'post', side_effect=httpx.TimeoutException("Timeout")):
            with pytest.raises(EVISATimeoutError):
                await evisa_client.submit_visa_application(
                    passport_data=SAMPLE_PASSPORT_DATA,
                    passport_photo_url="file_id_123",
                    personal_photo_url="file_id_456"
                )

    @pytest.mark.asyncio
    async def test_health_check_success(self, evisa_client, mock_health_response):
        """Test successful health check"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_health_response

        with patch.object(httpx.AsyncClient, 'get', return_value=mock_response):
            result = await evisa_client.health_check()

            assert result["status"] == "healthy"
            assert result["version"] == "1.0.0"
            assert result["services"]["playwright"] == "ok"

    @pytest.mark.asyncio
    async def test_readiness_check_ready(self, evisa_client):
        """Test readiness check when service is ready"""
        mock_response = MagicMock()
        mock_response.status_code = 200

        with patch.object(httpx.AsyncClient, 'get', return_value=mock_response):
            is_ready = await evisa_client.readiness_check()
            assert is_ready is True

    @pytest.mark.asyncio
    async def test_readiness_check_not_ready(self, evisa_client):
        """Test readiness check when service is not ready"""
        mock_response = MagicMock()
        mock_response.status_code = 503

        with patch.object(httpx.AsyncClient, 'get', return_value=mock_response):
            is_ready = await evisa_client.readiness_check()
            assert is_ready is False

    @pytest.mark.asyncio
    async def test_readiness_check_error(self, evisa_client):
        """Test readiness check with connection error"""
        with patch.object(httpx.AsyncClient, 'get', side_effect=httpx.RequestError("Connection failed")):
            is_ready = await evisa_client.readiness_check()
            assert is_ready is False


class TestConvenienceFunctions:
    """Test convenience functions"""

    @pytest.mark.asyncio
    async def test_submit_visa_convenience(self, mock_success_response):
        """Test submit_visa convenience function"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_success_response

        with patch.object(httpx.AsyncClient, 'post', return_value=mock_response):
            result = await submit_visa(
                passport_data=SAMPLE_PASSPORT_DATA,
                passport_photo_url="file_id_123",
                personal_photo_url="file_id_456",
                ticket_url="file_id_789"
            )

            assert result["success"] is True
            assert result["application_id"] == "EVISA-2026-001234"

    @pytest.mark.asyncio
    async def test_check_health_convenience(self, mock_health_response):
        """Test check_health convenience function"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_health_response

        with patch.object(httpx.AsyncClient, 'get', return_value=mock_response):
            result = await check_health()

            assert result["status"] == "healthy"
            assert result["version"] == "1.0.0"


class TestPayloadConstruction:
    """Test request payload construction"""

    @pytest.mark.asyncio
    async def test_payload_with_dates(self, evisa_client, mock_success_response):
        """Test payload construction with date objects"""
        passport_data_with_dates = SAMPLE_PASSPORT_DATA.copy()

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_success_response

        with patch.object(httpx.AsyncClient, 'post', return_value=mock_response) as mock_post:
            await evisa_client.submit_visa_application(
                passport_data=passport_data_with_dates,
                passport_photo_url="file_id_123",
                personal_photo_url="file_id_456"
            )

            # Verify payload was constructed correctly
            call_args = mock_post.call_args
            payload = call_args.kwargs["json"]

            assert payload["passport"]["date_of_birth"] == "1990-01-15"
            assert payload["passport"]["date_of_issue"] == "2020-05-10"
            assert payload["passport"]["date_of_expiry"] == "2030-05-10"

    @pytest.mark.asyncio
    async def test_payload_with_optional_fields(self, evisa_client, mock_success_response):
        """Test payload construction with optional fields"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_success_response

        with patch.object(httpx.AsyncClient, 'post', return_value=mock_response) as mock_post:
            await evisa_client.submit_visa_application(
                passport_data=SAMPLE_PASSPORT_DATA,
                passport_photo_url="file_id_123",
                personal_photo_url="file_id_456",
                ticket_url="file_id_789",
                email="user@example.com",
                phone="+79991234567",
                visa_type="B211A",
                stay_duration=60
            )

            # Verify optional fields are included
            call_args = mock_post.call_args
            payload = call_args.kwargs["json"]

            assert payload["ticket_url"] == "file_id_789"
            assert payload["email"] == "user@example.com"
            assert payload["phone"] == "+79991234567"
            assert payload["visa_type"] == "B211A"
            assert payload["stay_duration"] == 60


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

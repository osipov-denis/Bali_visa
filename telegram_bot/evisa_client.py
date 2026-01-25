"""
eVisa API Client

HTTP client for communicating with the evisa-api FastAPI service.
Uses httpx for async requests with timeout handling and retries.

Usage:
    client = EVISAClient(base_url="http://localhost:8000")

    # Submit visa application
    response = await client.submit_visa_application(
        passport_data=passport_dict,
        passport_photo_url="file_id_123",
        personal_photo_url="file_id_456",
        ticket_url="file_id_789",
        use_temp_email=True
    )

    # Check health
    health = await client.health_check()
"""
import httpx
import logging
from typing import Dict, Any, Optional
from datetime import date
import asyncio

logger = logging.getLogger(__name__)


class EVISAClientError(Exception):
    """Base exception for eVISA API client errors"""
    pass


class EVISATimeoutError(EVISAClientError):
    """Raised when API request times out"""
    pass


class EVISAValidationError(EVISAClientError):
    """Raised when request validation fails"""
    pass


class EVISAServerError(EVISAClientError):
    """Raised when API returns 5xx error"""
    pass


class EVISAClient:
    """
    Async HTTP client for eVisa API

    Handles:
    - Request/response serialization
    - Timeout management (5 min default for submissions)
    - Error handling and retries
    - Health checks

    Attributes:
        base_url: Base URL of evisa-api service (e.g., http://localhost:8000)
        timeout: Default timeout in seconds (default: 300s = 5 min)
        max_retries: Maximum retry attempts for failed requests (default: 2)
    """

    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        timeout: float = 300.0,  # 5 minutes for visa submission
        max_retries: int = 2
    ):
        """
        Initialize eVISA API client

        Args:
            base_url: Base URL of evisa-api service
            timeout: Default timeout in seconds
            max_retries: Maximum retry attempts
        """
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries

        # httpx client will be created per request to avoid event loop issues
        self._client: Optional[httpx.AsyncClient] = None

        logger.info(f"EVISAClient initialized with base_url={self.base_url}, timeout={timeout}s")

    async def _get_client(self) -> httpx.AsyncClient:
        """
        Get or create httpx async client

        Returns:
            Configured httpx.AsyncClient instance
        """
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=httpx.Timeout(self.timeout, connect=10.0),
                follow_redirects=True
            )
        return self._client

    async def close(self):
        """Close the HTTP client and cleanup resources"""
        if self._client:
            await self._client.aclose()
            self._client = None
            logger.debug("EVISAClient closed")

    async def __aenter__(self):
        """Async context manager entry"""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()

    def _serialize_date(self, d: Any) -> str:
        """
        Serialize date to ISO format string

        Args:
            d: date object or ISO string

        Returns:
            ISO formatted date string (YYYY-MM-DD)
        """
        if isinstance(d, date):
            return d.isoformat()
        elif isinstance(d, str):
            return d
        else:
            raise ValueError(f"Invalid date type: {type(d)}")

    async def submit_visa_application(
        self,
        passport_data: Dict[str, Any],
        passport_photo_url: str,
        personal_photo_url: str,
        ticket_url: Optional[str] = None,
        visa_type: str = "B211A",
        stay_duration: int = 60,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        use_temp_email: bool = True,
        auto_generate_ticket: bool = False
    ) -> Dict[str, Any]:
        """
        Submit visa application to evisa-api

        Args:
            passport_data: Dictionary with passport fields:
                - passport_number (str)
                - surname (str)
                - given_names (str)
                - nationality (str): ISO 3166-1 alpha-3 code (e.g., "RUS")
                - date_of_birth (date or str): YYYY-MM-DD
                - sex (str): "M" or "F"
                - place_of_birth (str)
                - date_of_issue (date or str)
                - date_of_expiry (date or str)
            passport_photo_url: URL or Telegram file_id of passport photo page
            personal_photo_url: URL or Telegram file_id of personal photo (4x6cm, white bg)
            ticket_url: URL or Telegram file_id of return ticket (optional)
            visa_type: Visa type code (default: "B211A" for Indonesia)
            stay_duration: Stay duration in days (default: 60)
            email: User email (optional if use_temp_email=True)
            phone: Phone number (optional)
            use_temp_email: Use temporary email via mail.tm (default: True)
            auto_generate_ticket: Auto-generate dummy ticket (default: False)

        Returns:
            Response dictionary with fields:
                - success (bool): Whether submission succeeded
                - application_id (str): Application ID from eVisa system
                - payment_url (str): URL to complete payment
                - payment_amount (float): Payment amount
                - temp_email (str): Temporary email if created
                - temp_email_password (str): Password for temp email
                - message (str): Status message
                - error (str): Error details if failed
                - processing_time_seconds (float): Processing time

        Raises:
            EVISAValidationError: If request data is invalid
            EVISATimeoutError: If request times out
            EVISAServerError: If API returns 5xx error
            EVISAClientError: For other errors
        """
        # Prepare passport data with date serialization
        passport_payload = {
            "passport_number": passport_data["passport_number"],
            "surname": passport_data["surname"],
            "given_names": passport_data["given_names"],
            "nationality": passport_data["nationality"],
            "date_of_birth": self._serialize_date(passport_data["date_of_birth"]),
            "sex": passport_data["sex"],
            "place_of_birth": passport_data["place_of_birth"],
            "date_of_issue": self._serialize_date(passport_data["date_of_issue"]),
            "date_of_expiry": self._serialize_date(passport_data["date_of_expiry"])
        }

        # Build request payload
        payload = {
            "passport": passport_payload,
            "visa_type": visa_type,
            "stay_duration": stay_duration,
            "passport_photo_url": passport_photo_url,
            "personal_photo_url": personal_photo_url,
            "use_temp_email": use_temp_email,
            "auto_generate_ticket": auto_generate_ticket
        }

        # Add optional fields
        if ticket_url:
            payload["ticket_url"] = ticket_url
        if email:
            payload["email"] = email
        if phone:
            payload["phone"] = phone

        logger.info(f"Submitting visa application for passport {passport_data['passport_number']}")

        # Make request with retries
        for attempt in range(self.max_retries + 1):
            try:
                client = await self._get_client()
                response = await client.post("/evisa/submit", json=payload)

                # Handle response
                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"Visa application submitted: success={result.get('success')}")
                    return result
                elif response.status_code == 400:
                    error_detail = response.json().get("detail", "Validation error")
                    logger.error(f"Validation error: {error_detail}")
                    raise EVISAValidationError(f"Validation error: {error_detail}")
                elif response.status_code >= 500:
                    error_msg = f"Server error: {response.status_code}"
                    logger.error(error_msg)
                    if attempt < self.max_retries:
                        wait_time = 2 ** attempt  # Exponential backoff
                        logger.info(f"Retrying in {wait_time}s... (attempt {attempt + 1}/{self.max_retries})")
                        await asyncio.sleep(wait_time)
                        continue
                    raise EVISAServerError(error_msg)
                else:
                    error_msg = f"Unexpected status code: {response.status_code}"
                    logger.error(error_msg)
                    raise EVISAClientError(error_msg)

            except httpx.TimeoutException as e:
                logger.error(f"Request timeout: {e}")
                if attempt < self.max_retries:
                    wait_time = 2 ** attempt
                    logger.info(f"Retrying in {wait_time}s... (attempt {attempt + 1}/{self.max_retries})")
                    await asyncio.sleep(wait_time)
                    continue
                raise EVISATimeoutError(f"Request timed out after {self.timeout}s")
            except httpx.RequestError as e:
                logger.error(f"Request error: {e}")
                if attempt < self.max_retries:
                    wait_time = 2 ** attempt
                    logger.info(f"Retrying in {wait_time}s... (attempt {attempt + 1}/{self.max_retries})")
                    await asyncio.sleep(wait_time)
                    continue
                raise EVISAClientError(f"Request failed: {str(e)}")

        raise EVISAClientError("Max retries exceeded")

    async def health_check(self) -> Dict[str, Any]:
        """
        Check health of evisa-api service

        Returns:
            Health status dictionary with fields:
                - status (str): "healthy", "degraded", or "unhealthy"
                - version (str): API version
                - timestamp (str): ISO timestamp
                - services (dict): Status of dependent services

        Raises:
            EVISAClientError: If health check fails
        """
        try:
            client = await self._get_client()
            response = await client.get("/health", timeout=10.0)

            if response.status_code == 200:
                result = response.json()
                logger.debug(f"Health check: {result.get('status')}")
                return result
            else:
                logger.warning(f"Health check returned status {response.status_code}")
                raise EVISAClientError(f"Health check failed: {response.status_code}")

        except httpx.TimeoutException:
            logger.error("Health check timeout")
            raise EVISATimeoutError("Health check timed out")
        except httpx.RequestError as e:
            logger.error(f"Health check request error: {e}")
            raise EVISAClientError(f"Health check failed: {str(e)}")

    async def readiness_check(self) -> bool:
        """
        Check if evisa-api service is ready to accept requests

        Returns:
            True if service is ready, False otherwise
        """
        try:
            client = await self._get_client()
            response = await client.get("/health/ready", timeout=5.0)

            is_ready = response.status_code == 200
            logger.debug(f"Readiness check: {is_ready}")
            return is_ready

        except (httpx.TimeoutException, httpx.RequestError) as e:
            logger.warning(f"Readiness check failed: {e}")
            return False


# Convenience functions for one-off requests

async def submit_visa(
    passport_data: Dict[str, Any],
    passport_photo_url: str,
    personal_photo_url: str,
    ticket_url: Optional[str] = None,
    base_url: str = "http://localhost:8000",
    **kwargs
) -> Dict[str, Any]:
    """
    Convenience function to submit visa application

    Creates client, submits application, and closes client.
    For multiple requests, use EVISAClient context manager instead.

    Args:
        passport_data: Passport data dictionary
        passport_photo_url: Passport photo URL or file_id
        personal_photo_url: Personal photo URL or file_id
        ticket_url: Ticket URL or file_id (optional)
        base_url: API base URL
        **kwargs: Additional arguments for submit_visa_application()

    Returns:
        Application response dictionary
    """
    async with EVISAClient(base_url=base_url) as client:
        return await client.submit_visa_application(
            passport_data=passport_data,
            passport_photo_url=passport_photo_url,
            personal_photo_url=personal_photo_url,
            ticket_url=ticket_url,
            **kwargs
        )


async def check_health(base_url: str = "http://localhost:8000") -> Dict[str, Any]:
    """
    Convenience function to check API health

    Args:
        base_url: API base URL

    Returns:
        Health status dictionary
    """
    async with EVISAClient(base_url=base_url) as client:
        return await client.health_check()

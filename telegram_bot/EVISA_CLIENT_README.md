# eVisa API Client Documentation

## Overview

The `evisa_client.py` module provides an async HTTP client for communicating with the eVisa API FastAPI service. It handles request/response serialization, timeout management, error handling, and automatic retries.

## Features

- ✅ Async/await support (compatible with Telegram bot event loop)
- ✅ Automatic retries with exponential backoff
- ✅ Configurable timeout (default: 5 minutes for submissions)
- ✅ Comprehensive error handling with custom exceptions
- ✅ Date serialization for passport data
- ✅ Health check and readiness endpoints
- ✅ Context manager support for resource cleanup
- ✅ Convenience functions for one-off requests

## Installation

Add to `requirements.txt`:
```
httpx==0.27.0
```

Install dependencies:
```bash
pip install -r requirements.txt
```

## Quick Start

### Basic Usage

```python
from evisa_client import EVISAClient

# Initialize client
client = EVISAClient(
    base_url="http://localhost:8000",
    timeout=300.0,  # 5 minutes
    max_retries=2
)

# Submit visa application
response = await client.submit_visa_application(
    passport_data={
        "passport_number": "N12345678",
        "surname": "IVANOV",
        "given_names": "IVAN PETROVICH",
        "nationality": "RUS",
        "date_of_birth": date(1990, 1, 15),
        "sex": "M",
        "place_of_birth": "Moscow",
        "date_of_issue": date(2020, 5, 10),
        "date_of_expiry": date(2030, 5, 10)
    },
    passport_photo_url="file_id_123",
    personal_photo_url="file_id_456",
    ticket_url="file_id_789",
    use_temp_email=True
)

# Check result
if response["success"]:
    print(f"Application ID: {response['application_id']}")
    print(f"Payment URL: {response['payment_url']}")
    print(f"Temp email: {response['temp_email']}")
else:
    print(f"Error: {response['error']}")

# Close client
await client.close()
```

### Using Context Manager (Recommended)

```python
async with EVISAClient(base_url="http://localhost:8000") as client:
    response = await client.submit_visa_application(
        passport_data=passport_dict,
        passport_photo_url="file_id_123",
        personal_photo_url="file_id_456"
    )
    # Client automatically closed when exiting context
```

### Convenience Functions

For one-off requests, use convenience functions:

```python
from evisa_client import submit_visa, check_health

# Submit visa
response = await submit_visa(
    passport_data=passport_dict,
    passport_photo_url="file_id_123",
    personal_photo_url="file_id_456",
    base_url="http://localhost:8000"
)

# Check health
health = await check_health(base_url="http://localhost:8000")
print(f"API status: {health['status']}")
```

## API Reference

### EVISAClient Class

#### Initialization

```python
EVISAClient(
    base_url: str = "http://localhost:8000",
    timeout: float = 300.0,
    max_retries: int = 2
)
```

**Parameters:**
- `base_url` (str): Base URL of evisa-api service
- `timeout` (float): Default timeout in seconds (default: 300s = 5 min)
- `max_retries` (int): Maximum retry attempts for failed requests (default: 2)

#### Methods

##### submit_visa_application()

```python
async def submit_visa_application(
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
) -> Dict[str, Any]
```

**Parameters:**
- `passport_data` (Dict): Passport data with required fields:
  - `passport_number` (str): Passport number
  - `surname` (str): Surname (as in passport)
  - `given_names` (str): Given names (as in passport)
  - `nationality` (str): ISO 3166-1 alpha-3 country code (e.g., "RUS")
  - `date_of_birth` (date | str): Date of birth (YYYY-MM-DD)
  - `sex` (str): "M" or "F"
  - `place_of_birth` (str): Place of birth
  - `date_of_issue` (date | str): Passport issue date
  - `date_of_expiry` (date | str): Passport expiry date

- `passport_photo_url` (str): URL or Telegram file_id of passport photo page
- `personal_photo_url` (str): URL or Telegram file_id of personal photo (4x6cm, white background)
- `ticket_url` (Optional[str]): URL or Telegram file_id of return ticket
- `visa_type` (str): Visa type code (default: "B211A" for Indonesia)
- `stay_duration` (int): Stay duration in days (default: 60)
- `email` (Optional[str]): User email (optional if use_temp_email=True)
- `phone` (Optional[str]): Phone number (optional)
- `use_temp_email` (bool): Use temporary email via mail.tm (default: True)
- `auto_generate_ticket` (bool): Auto-generate dummy ticket (default: False)

**Returns:**
Dictionary with fields:
- `success` (bool): Whether submission succeeded
- `application_id` (str): Application ID from eVisa system
- `payment_url` (str): URL to complete payment
- `payment_amount` (float): Payment amount
- `temp_email` (str): Temporary email if created
- `temp_email_password` (str): Password for temp email
- `message` (str): Status message
- `error` (str): Error details if failed
- `processing_time_seconds` (float): Processing time

**Raises:**
- `EVISAValidationError`: If request data is invalid
- `EVISATimeoutError`: If request times out
- `EVISAServerError`: If API returns 5xx error
- `EVISAClientError`: For other errors

**Example:**
```python
try:
    response = await client.submit_visa_application(
        passport_data=passport_dict,
        passport_photo_url="AgACAgIAAxkBAAIC...",
        personal_photo_url="AgACAgIAAxkBAAID...",
        ticket_url="AgACAgIAAxkBAAIE...",
        use_temp_email=True
    )

    if response["success"]:
        # Show payment link to user
        await update.message.reply_text(
            f"✅ Application submitted!\n"
            f"Application ID: {response['application_id']}\n"
            f"Payment URL: {response['payment_url']}\n\n"
            f"📧 Temp Email: {response['temp_email']}\n"
            f"🔑 Password: {response['temp_email_password']}"
        )
    else:
        await update.message.reply_text(f"❌ Error: {response['error']}")

except EVISATimeoutError:
    await update.message.reply_text("⏱️ Request timed out. Please try again.")
except EVISAValidationError as e:
    await update.message.reply_text(f"❌ Validation error: {e}")
except EVISAClientError as e:
    await update.message.reply_text(f"❌ Error: {e}")
```

##### health_check()

```python
async def health_check() -> Dict[str, Any]
```

Check health of evisa-api service.

**Returns:**
Dictionary with fields:
- `status` (str): "healthy", "degraded", or "unhealthy"
- `version` (str): API version
- `timestamp` (str): ISO timestamp
- `services` (dict): Status of dependent services

**Example:**
```python
health = await client.health_check()
if health["status"] == "healthy":
    print("API is healthy")
else:
    print(f"API is {health['status']}")
    print(f"Services: {health['services']}")
```

##### readiness_check()

```python
async def readiness_check() -> bool
```

Check if evisa-api service is ready to accept requests.

**Returns:**
- `True` if service is ready
- `False` otherwise

**Example:**
```python
if await client.readiness_check():
    # Proceed with submission
    response = await client.submit_visa_application(...)
else:
    # API not ready, show error
    await update.message.reply_text("⚠️ Service temporarily unavailable")
```

##### close()

```python
async def close()
```

Close the HTTP client and cleanup resources.

**Example:**
```python
client = EVISAClient()
try:
    response = await client.submit_visa_application(...)
finally:
    await client.close()
```

## Error Handling

### Exception Hierarchy

```
EVISAClientError (base)
├── EVISATimeoutError (request timeout)
├── EVISAValidationError (400 validation error)
└── EVISAServerError (5xx server error)
```

### Error Handling Best Practices

```python
from evisa_client import (
    EVISAClient,
    EVISAClientError,
    EVISATimeoutError,
    EVISAValidationError,
    EVISAServerError
)

async def submit_visa_safe(passport_data, photo_ids):
    """Submit visa with comprehensive error handling"""
    try:
        async with EVISAClient() as client:
            response = await client.submit_visa_application(
                passport_data=passport_data,
                passport_photo_url=photo_ids["passport"],
                personal_photo_url=photo_ids["personal"],
                ticket_url=photo_ids.get("ticket")
            )

            return response

    except EVISATimeoutError:
        # Request timed out (>5 minutes)
        return {"success": False, "error": "Request timed out. Try again later."}

    except EVISAValidationError as e:
        # Invalid passport data or missing fields
        return {"success": False, "error": f"Validation error: {e}"}

    except EVISAServerError:
        # API server error (retries exhausted)
        return {"success": False, "error": "Server error. Please try again later."}

    except EVISAClientError as e:
        # Other client errors (network issues, etc.)
        return {"success": False, "error": f"Request failed: {e}"}
```

## Integration with Telegram Bot

### Example Integration in handlers.py

```python
from telegram import Update
from telegram.ext import ContextTypes
from evisa_client import EVISAClient, EVISAClientError

async def submit_visa_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle visa submission in Telegram bot"""

    # Get user data from context
    passport_data = context.user_data.get("passport_data")
    file_ids = context.user_data.get("file_ids")

    # Show processing message
    status_msg = await update.message.reply_text(
        "⏳ Submitting your visa application...\n"
        "This may take 2-5 minutes. Please wait."
    )

    try:
        # Submit visa using API client
        async with EVISAClient(base_url="http://evisa-api:8000") as client:
            response = await client.submit_visa_application(
                passport_data=passport_data,
                passport_photo_url=file_ids["passport_photo"],
                personal_photo_url=file_ids["personal_photo"],
                ticket_url=file_ids.get("ticket"),
                use_temp_email=True
            )

        # Update status message with result
        if response["success"]:
            await status_msg.edit_text(
                f"✅ <b>Application Submitted!</b>\n\n"
                f"📋 Application ID: <code>{response['application_id']}</code>\n"
                f"💳 Payment: {response['payment_amount']} IDR\n"
                f"🔗 Payment URL: {response['payment_url']}\n\n"
                f"📧 Temp Email: <code>{response['temp_email']}</code>\n"
                f"🔑 Password: <code>{response['temp_email_password']}</code>\n\n"
                f"⏱️ Processing time: {response['processing_time_seconds']:.1f}s",
                parse_mode="HTML"
            )

            # Save to database
            db.create_visa(
                user_id=update.effective_user.id,
                application_id=response["application_id"],
                email=response["temp_email"],
                password_encrypted=encrypt_password(response["temp_email_password"]),
                payment_url=response["payment_url"]
            )

        else:
            await status_msg.edit_text(
                f"❌ <b>Submission Failed</b>\n\n"
                f"Error: {response.get('error', 'Unknown error')}\n\n"
                f"Please try again or contact support.",
                parse_mode="HTML"
            )

    except EVISAClientError as e:
        await status_msg.edit_text(
            f"❌ <b>Error</b>\n\n"
            f"Could not submit application: {e}\n\n"
            f"Please try again later.",
            parse_mode="HTML"
        )
```

## Configuration

### Environment Variables

Set the API base URL in your bot's `.env` file:

```env
# eVisa API Configuration
EVISA_API_URL=http://localhost:8000
EVISA_API_TIMEOUT=300
EVISA_API_MAX_RETRIES=2
```

### config.py

```python
import os
from dotenv import load_dotenv

load_dotenv()

# eVisa API settings
EVISA_API_URL = os.getenv("EVISA_API_URL", "http://localhost:8000")
EVISA_API_TIMEOUT = float(os.getenv("EVISA_API_TIMEOUT", "300.0"))
EVISA_API_MAX_RETRIES = int(os.getenv("EVISA_API_MAX_RETRIES", "2"))
```

### Using config in bot

```python
from config import EVISA_API_URL, EVISA_API_TIMEOUT, EVISA_API_MAX_RETRIES
from evisa_client import EVISAClient

client = EVISAClient(
    base_url=EVISA_API_URL,
    timeout=EVISA_API_TIMEOUT,
    max_retries=EVISA_API_MAX_RETRIES
)
```

## Testing

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run all tests
pytest test_evisa_client.py -v

# Run specific test
pytest test_evisa_client.py::TestEVISAClient::test_submit_visa_success -v

# Run with coverage
pytest test_evisa_client.py --cov=evisa_client --cov-report=html
```

### Mock Testing in Bot Handlers

```python
from unittest.mock import AsyncMock, patch
import pytest

@pytest.mark.asyncio
async def test_visa_submission_handler():
    """Test visa submission handler with mocked API client"""

    # Mock API response
    mock_response = {
        "success": True,
        "application_id": "EVISA-TEST-001",
        "payment_url": "https://example.com/pay",
        "temp_email": "test@mail.tm",
        "temp_email_password": "pass123"
    }

    with patch('evisa_client.EVISAClient.submit_visa_application',
               return_value=mock_response):
        # Test handler
        await submit_visa_handler(update, context)

        # Verify message sent
        update.message.reply_text.assert_called_once()
```

## Performance Considerations

### Timeouts

- **Default timeout**: 300s (5 minutes) for visa submission
- **Health check timeout**: 10s
- **Readiness check timeout**: 5s

Adjust timeouts based on your infrastructure:
```python
# For faster local testing
client = EVISAClient(timeout=60.0)

# For production with slow network
client = EVISAClient(timeout=600.0)  # 10 minutes
```

### Retries

Automatic retries with exponential backoff:
- Attempt 1: Immediate
- Attempt 2: Wait 2s
- Attempt 3: Wait 4s

Configure retries:
```python
# No retries (fail fast)
client = EVISAClient(max_retries=0)

# More retries (patient)
client = EVISAClient(max_retries=5)
```

### Resource Cleanup

Always close the client to prevent resource leaks:
```python
# Manual cleanup
client = EVISAClient()
try:
    response = await client.submit_visa_application(...)
finally:
    await client.close()

# OR use context manager (automatic cleanup)
async with EVISAClient() as client:
    response = await client.submit_visa_application(...)
```

## Troubleshooting

### Common Issues

#### 1. Connection Refused
```
EVISAClientError: Request failed: Connection refused
```
**Solution:** Ensure evisa-api service is running:
```bash
cd evisa-api
uvicorn main:app --reload
```

#### 2. Timeout Errors
```
EVISATimeoutError: Request timed out after 300s
```
**Solutions:**
- Increase timeout: `EVISAClient(timeout=600.0)`
- Check evisa-api logs for slow operations
- Verify CAPTCHA solver is working

#### 3. Validation Errors
```
EVISAValidationError: Validation error: Invalid passport number
```
**Solution:** Verify passport data format matches schema:
- `nationality`: Must be 3-letter code (e.g., "RUS", not "Russia")
- `sex`: Must be "M" or "F"
- Dates: Use `date` objects or "YYYY-MM-DD" strings

#### 4. Server Errors
```
EVISAServerError: Server error: 500
```
**Solution:** Check evisa-api logs:
```bash
docker logs evisa-api
# or
tail -f evisa-api/logs/app.log
```

## Best Practices

1. **Use context manager** for automatic cleanup
2. **Handle all error types** explicitly
3. **Set appropriate timeouts** for your use case
4. **Use convenience functions** for one-off requests
5. **Monitor API health** before submitting applications
6. **Save temp email credentials** to database immediately
7. **Show progress updates** to users during long operations
8. **Implement retry logic** in bot handlers for transient errors

## Changelog

### v1.0.0 (2026-01-25)
- Initial release
- Async/await support
- Automatic retries with exponential backoff
- Custom exceptions for error handling
- Date serialization
- Health and readiness checks
- Context manager support
- Comprehensive test suite

## Support

For issues or questions:
1. Check evisa-api logs
2. Verify network connectivity
3. Test with `/health` endpoint
4. Review API documentation in evisa-api/README.md

## License

MIT License - See project LICENSE file

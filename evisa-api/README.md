# eVisa API Service

FastAPI service for automated visa application submission to evisa.imigrasi.go.id

## Features

- **Automated form filling** with passport data (OCR-extracted or manual)
- **Automatic CAPTCHA solving** using 2captcha integration
- **Temporary email creation** using mail.tm
- **Document upload** support
- **Payment URL extraction** for completing visa payment
- **Health checks** for monitoring and Kubernetes readiness

## Architecture

```
evisa-api/
├── api/
│   ├── routes.py       # FastAPI endpoints
│   └── schemas.py      # Pydantic models
├── parsers/
│   ├── base_parser.py  # Base Playwright automation
│   └── evisa_parser.py # eVisa-specific logic
├── services/
│   ├── captcha_solver.py  # 2captcha integration
│   └── email_service.py   # mail.tm integration
├── main.py             # FastAPI app
├── requirements.txt    # Dependencies
└── Dockerfile          # Container image
```

## Installation

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Set environment variables
export CAPTCHA_API_KEY=your_2captcha_key

# Run service
python main.py
```

Service will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

### Docker

```bash
# Build image
docker build -t evisa-api:latest .

# Run container
docker run -d \
  -p 8000:8000 \
  -e CAPTCHA_API_KEY=your_key \
  --name evisa-api \
  evisa-api:latest
```

## API Endpoints

### POST /evisa/submit

Submit visa application

**Request:**
```json
{
  "passport": {
    "passport_number": "N12345678",
    "surname": "IVANOV",
    "given_names": "IVAN PETROVICH",
    "nationality": "RUS",
    "date_of_birth": "1990-01-15",
    "sex": "M",
    "place_of_birth": "Moscow",
    "date_of_issue": "2020-05-10",
    "date_of_expiry": "2030-05-10"
  },
  "visa_type": "B211A",
  "stay_duration": 60,
  "passport_photo_url": "https://example.com/passport.jpg",
  "personal_photo_url": "https://example.com/photo.jpg",
  "use_temp_email": true,
  "auto_generate_ticket": false
}
```

**Response:**
```json
{
  "success": true,
  "application_id": "EVISA-2026-001234",
  "payment_url": "https://evisa.imigrasi.go.id/payment/abc123",
  "payment_amount": 500000.0,
  "temp_email": "user123@mail.tm",
  "temp_email_password": "SecurePass123",
  "message": "Application submitted successfully",
  "processing_time_seconds": 245.6
}
```

### GET /health

Health check with service status

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2026-01-25T10:30:00Z",
  "services": {
    "playwright": "ok",
    "captcha_solver": "ok",
    "temp_email": "ok"
  }
}
```

### GET /health/ready

Kubernetes readiness probe

Returns 200 if ready, 503 if not ready.

## Configuration

### Environment Variables

- `CAPTCHA_API_KEY` - 2captcha API key (required for automatic CAPTCHA solving)
- `LOG_LEVEL` - Logging level (default: INFO)

### 2captcha Setup

1. Sign up at https://2captcha.com
2. Get API key from dashboard
3. Set `CAPTCHA_API_KEY` environment variable
4. Test with: `python -m services.captcha_solver`

### Temporary Email

Uses mail.tm public API (no configuration needed).

Test with: `python -m services.email_service`

## Testing

```bash
# Test CAPTCHA solver
python -m services.captcha_solver

# Test email service
python -m services.email_service

# Test full API
curl -X POST http://localhost:8000/evisa/submit \
  -H "Content-Type: application/json" \
  -d @sample_request.json
```

## Integration with Telegram Bot

The Telegram bot calls this API to submit visa applications:

```python
import httpx

async def submit_visa(passport_data, documents):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://evisa-api:8000/evisa/submit",
            json={
                "passport": passport_data,
                "passport_photo_url": documents["passport"],
                "personal_photo_url": documents["photo"],
                "use_temp_email": True
            }
        )
        return response.json()
```

## Performance

- **Target:** <5 min per application (P95)
- **CAPTCHA solving:** 30-60s average
- **Form filling:** 60-90s
- **Document upload:** 30-60s
- **Total:** 2-4 minutes typical

## Error Handling

All errors return:
```json
{
  "success": false,
  "error": "Error description",
  "processing_time_seconds": 120.5
}
```

Common errors:
- CAPTCHA solving timeout (120s)
- Form validation errors
- Document upload failures
- Network errors

## Monitoring

Logs are written to:
- stdout (for Docker/Kubernetes)
- `evisa-api.log` (local file)

Health checks:
- `/health` - Detailed service status
- `/health/ready` - Simple readiness check

## Security

- No credentials stored (uses temporary emails)
- CAPTCHA key stored in environment only
- Browser runs in sandboxed container
- All API calls over HTTPS

## Future Improvements

- [ ] Document upload from URLs
- [ ] Support for more visa types
- [ ] Retry logic for failed submissions
- [ ] Prometheus metrics export
- [ ] Rate limiting
- [ ] Request authentication

## License

Internal use only - Visa Assistant Bot project

## Support

See main project documentation: `../PRD.md`

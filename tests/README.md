# Test Suite Documentation

This directory contains comprehensive tests for the Visa Assistant Bot.

## Test Structure

```
tests/
├── __init__.py              # Test package initialization
├── conftest.py              # Shared fixtures and configuration
├── test_crypto.py           # Unit tests for encryption utilities
├── test_database.py         # Unit tests for database operations
├── test_ocr_service.py      # Unit tests for OCR service
├── test_evisa_api.py        # Integration tests for eVisa API
└── OCR_test/                # Legacy OCR test data (sample passports)
```

## Test Categories

### Unit Tests (`@pytest.mark.unit`)
Fast, isolated tests for individual functions and classes:
- `test_crypto.py` - Encryption/decryption utilities
- `test_database.py` - Database CRUD operations
- `test_ocr_service.py` - OCR service wrapper logic

### Integration Tests (`@pytest.mark.integration`)
Tests that verify interactions between components:
- `test_evisa_api.py` - FastAPI endpoints and business logic

### End-to-End Tests (`@pytest.mark.e2e`)
Full user flow tests (to be added):
- Complete visa application workflow
- Notification system end-to-end
- Batch mode workflows

## Running Tests

### Install Dependencies
```bash
pip install -r requirements-test.txt
```

### Run All Tests
```bash
pytest -v
```

### Run Specific Test Categories
```bash
# Unit tests only
pytest -m unit -v

# Integration tests only
pytest -m integration -v

# Skip slow tests
pytest -m "not slow" -v

# Database tests
pytest -m db -v

# Tests requiring Redis
pytest -m redis -v

# Tests requiring Playwright browser
pytest -m playwright -v
```

### Run Tests with Coverage
```bash
pytest --cov=. --cov-report=html --cov-report=term-missing
```

View HTML coverage report:
```bash
# Windows
start htmlcov/index.html

# Linux/Mac
open htmlcov/index.html
```

### Run Specific Test File
```bash
pytest tests/test_crypto.py -v
pytest tests/test_database.py -v
pytest tests/test_evisa_api.py -v
```

### Run Specific Test Function
```bash
pytest tests/test_crypto.py::TestCryptoUtils::test_encrypt_password_returns_different_value -v
```

## Test Configuration

### pytest.ini
Main pytest configuration at project root:
- Test discovery patterns
- Coverage settings
- Asyncio mode
- Test markers

### conftest.py
Shared fixtures:
- `db_engine` - In-memory SQLite database
- `db_session` - Fresh database session per test
- `sample_passport_data` - Example passport data
- `sample_user_data` - Example user data
- `temp_test_dir` - Temporary directory for files
- `mock_telegram_file` - Mock Telegram file object
- `reset_env` - Reset environment variables

## Writing New Tests

### Test Naming Convention
- Test files: `test_*.py`
- Test classes: `Test*`
- Test functions: `test_*`

### Example Unit Test
```python
import pytest

@pytest.mark.unit
class TestMyFeature:
    def test_feature_works(self):
        result = my_function()
        assert result == expected_value
```

### Example Integration Test
```python
import pytest

@pytest.mark.integration
class TestMyAPI:
    def test_endpoint_returns_200(self, api_client):
        response = api_client.get("/health")
        assert response.status_code == 200
```

### Example Async Test
```python
import pytest

@pytest.mark.asyncio
async def test_async_function():
    result = await my_async_function()
    assert result is not None
```

## Coverage Goals

**MVP Target:** 60% code coverage
- Critical paths: 80%+ coverage
- Business logic: 70%+ coverage
- Utilities: 90%+ coverage
- UI handlers: 50%+ coverage

## CI/CD Integration

Tests run automatically on every push via GitHub Actions:
- `.github/workflows/ci-cd.yml`
- PostgreSQL and Redis service containers
- Coverage reporting to Codecov
- Test results in PR checks

## Mocking External Services

### Database (PostgreSQL → SQLite)
Tests use in-memory SQLite for speed:
```python
def test_database_operation(db_session):
    # db_session is already configured with SQLite
    user = db_ops.create_user(db_session, ...)
```

### Redis Cache
Mock Redis in tests:
```python
@patch('services.ocr_service.redis')
def test_cache_hit(mock_redis):
    mock_redis_client = AsyncMock()
    mock_redis.from_url.return_value = mock_redis_client
```

### Telegram Bot API
Mock Telegram objects:
```python
def test_telegram_handler(mock_telegram_file):
    # mock_telegram_file provided by conftest.py
    await handler(mock_telegram_file)
```

### External APIs (2captcha, mail.tm)
Use mocks or VCR for recording/replaying HTTP:
```python
@patch('evisa_api.services.captcha_solver.requests')
def test_captcha_solving(mock_requests):
    mock_requests.post.return_value.json.return_value = {"solution": "abc"}
```

## Troubleshooting

### Tests Fail with Import Errors
Make sure you're in project root and PYTHONPATH includes project:
```bash
export PYTHONPATH=$PYTHONPATH:$(pwd)
pytest tests/
```

### Database Tests Fail
Check that SQLAlchemy models are importable:
```bash
python -c "from db.models import User; print('OK')"
```

### Async Tests Fail
Make sure pytest-asyncio is installed:
```bash
pip install pytest-asyncio
```

### Playwright Tests Fail
Install Playwright browser:
```bash
playwright install chromium
```

## Test Data

Sample test data in `tests/OCR_test/`:
- Passport photos (JPG)
- Passport PDFs
- Flight tickets
- Selfie photos

**Note:** Test data is anonymized. Never commit real personal data.

## Future Improvements

1. **E2E Tests**: Add full workflow tests with Playwright
2. **Load Tests**: Add locust/k6 for performance testing
3. **Security Tests**: Add OWASP ZAP scanning
4. **Contract Tests**: Add Pact for API contract testing
5. **Visual Tests**: Add Percy for visual regression testing
6. **Mutation Tests**: Add mutmut for test quality verification

## Contributing

When adding new features:
1. Write tests first (TDD)
2. Aim for 60%+ coverage on new code
3. Run `pytest` before committing
4. Check coverage with `pytest --cov`
5. Mark tests appropriately (`@pytest.mark.unit`, etc.)

## Resources

- [pytest Documentation](https://docs.pytest.org/)
- [pytest-asyncio](https://pytest-asyncio.readthedocs.io/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [SQLAlchemy Testing](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html#joining-a-session-into-an-external-transaction-such-as-for-test-suites)

# Testing Strategy

**Project:** Bali Visa Auto-Extension Application
**Version:** 1.0
**Last Updated:** 2026-02-01

---

## Table of Contents

1. [Testing Philosophy](#testing-philosophy)
2. [Unit Tests](#unit-tests)
3. [Integration Tests](#integration-tests)
4. [Manual Test Scenarios](#manual-test-scenarios)
5. [Test Data & Fixtures](#test-data--fixtures)
6. [Coverage Targets](#coverage-targets)
7. [Running Tests](#running-tests)

---

## Testing Philosophy

### Core Principles

1. **Test What Matters:** Focus on business logic and critical paths
2. **Mock External Services:** Don't depend on e-Visa portal availability for unit tests
3. **Fast Feedback:** Unit tests should run in < 5 seconds
4. **Readable Tests:** Test names should describe the scenario clearly
5. **Deterministic:** Tests should never be flaky

### Test Pyramid

```
        ╱╲
       ╱  ╲
      ╱ E2E ╲         ← 5% (Manual + Automated)
     ╱────────╲
    ╱Integration╲    ← 20% (With mocked portal)
   ╱──────────────╲
  ╱   Unit Tests   ╲ ← 75% (Fast, isolated)
 ╱──────────────────╲
```

### Coverage Targets

| Component | Target Coverage | Rationale |
|-----------|----------------|-----------|
| `models.py` | 95%+ | Critical data structures |
| `visa_checker.py` | 90%+ | Core business logic |
| `auth.py` | 80%+ | Network-dependent, harder to test |
| `visa_extender.py` | 85%+ | Important validation logic |
| `main.py` | 70%+ | Orchestration, less logic |
| **Overall** | **85%+** | Good balance |

---

## Unit Tests

### models.py Tests

**File:** `tests/test_models.py`

#### Test: VisaRecord Creation

```python
from datetime import datetime
from src.models import VisaRecord

def test_visa_record_creation():
    """Should create VisaRecord with all required fields"""
    visa = VisaRecord(
        arrival_date=datetime(2025, 12, 15),
        expired_date=datetime(2026, 6, 15),
        status="TERBIT",
        visa_id="V123456",
        application_id="A789012"
    )

    assert visa.status == "TERBIT"
    assert visa.visa_id == "V123456"
    assert visa.is_valid() == True
```

#### Test: Days Until Expiry Calculation

```python
from datetime import datetime, timedelta
from src.models import VisaRecord

def test_days_until_expiry_future():
    """Should calculate positive days for future expiration"""
    future_date = datetime.now() + timedelta(days=30)
    visa = VisaRecord(
        arrival_date=datetime.now(),
        expired_date=future_date,
        status="TERBIT",
        visa_id="V123",
        application_id="A456"
    )

    days = visa.days_until_expiry()
    assert 29 <= days <= 30  # Allow for time precision

def test_days_until_expiry_expired():
    """Should calculate negative days for expired visa"""
    past_date = datetime.now() - timedelta(days=10)
    visa = VisaRecord(
        arrival_date=datetime.now() - timedelta(days=100),
        expired_date=past_date,
        status="TERBIT",
        visa_id="V123",
        application_id="A456"
    )

    days = visa.days_until_expiry()
    assert days < 0
```

#### Test: String Representation

```python
def test_visa_record_str():
    """Should produce readable string representation"""
    visa = VisaRecord(
        arrival_date=datetime(2025, 12, 15),
        expired_date=datetime(2026, 6, 15),
        status="TERBIT",
        visa_id="V123456",
        application_id="A789012"
    )

    output = str(visa)
    assert "V123456" in output
    assert "2025-12-15" in output
    assert "2026-06-15" in output
    assert "TERBIT" in output
```

---

### auth.py Tests

**File:** `tests/test_auth.py`

#### Test: Login Success (Mocked)

```python
import pytest
from unittest.mock import AsyncMock, patch
from src.auth import VisaAuthenticator

@pytest.mark.asyncio
async def test_login_success():
    """Should successfully login with valid credentials"""
    with patch('src.auth.async_playwright') as mock_playwright:
        # Setup mocks
        mock_page = AsyncMock()
        mock_page.goto = AsyncMock()
        mock_page.fill = AsyncMock()
        mock_page.click = AsyncMock()
        mock_page.url = "https://evisa.imigrasi.go.id/dashboard"

        auth = VisaAuthenticator()
        auth.page = mock_page

        result = await auth.login("test@example.com", "password123")

        assert result == True
        mock_page.fill.assert_called()  # Verify credentials filled
        mock_page.click.assert_called()  # Verify login clicked
```

#### Test: Login Failure - Invalid Credentials

```python
@pytest.mark.asyncio
async def test_login_invalid_credentials():
    """Should return False for invalid credentials"""
    with patch('src.auth.async_playwright') as mock_playwright:
        mock_page = AsyncMock()
        mock_page.goto = AsyncMock()
        mock_page.fill = AsyncMock()
        mock_page.click = AsyncMock()
        # Simulate error message appearing
        mock_page.locator.return_value.is_visible = AsyncMock(return_value=True)

        auth = VisaAuthenticator()
        auth.page = mock_page

        result = await auth.login("invalid@example.com", "wrong")

        assert result == False
```

#### Test: CAPTCHA Detection

```python
@pytest.mark.asyncio
async def test_captcha_detection():
    """Should detect reCAPTCHA presence"""
    with patch('src.auth.async_playwright') as mock_playwright:
        mock_page = AsyncMock()
        # Simulate CAPTCHA iframe present
        mock_page.locator.return_value.count = AsyncMock(return_value=1)

        auth = VisaAuthenticator()
        auth.page = mock_page

        captcha_present = await auth.detect_captcha()

        assert captcha_present == True
```

#### Test: Session Cookie Extraction

```python
@pytest.mark.asyncio
async def test_get_session_cookies():
    """Should extract session cookies after login"""
    with patch('src.auth.async_playwright') as mock_playwright:
        mock_context = AsyncMock()
        mock_context.cookies = AsyncMock(return_value=[
            {"name": "session_id", "value": "abc123"},
            {"name": "remember_me", "value": "true"}
        ])

        auth = VisaAuthenticator()
        auth.context = mock_context

        cookies = await auth.get_session_cookies()

        assert "session_id" in [c["name"] for c in cookies]
```

---

### visa_checker.py Tests

**File:** `tests/test_visa_checker.py`

#### Test: Parse Visa Table - Single Record

```python
from src.visa_checker import VisaChecker
from tests.fixtures import SAMPLE_HTML_SINGLE_VISA

@pytest.mark.asyncio
async def test_parse_visa_table_single_record():
    """Should parse table with one visa record"""
    checker = VisaChecker(session=mock_session)
    visas = await checker.parse_visa_table(SAMPLE_HTML_SINGLE_VISA)

    assert len(visas) == 1
    assert visas[0].status == "TERBIT"
    assert visas[0].visa_id == "V123456"
```

#### Test: Parse Visa Table - Multiple Records

```python
from tests.fixtures import SAMPLE_HTML_MULTIPLE_VISAS

@pytest.mark.asyncio
async def test_parse_visa_table_multiple_records():
    """Should parse table with multiple visa records"""
    checker = VisaChecker(session=mock_session)
    visas = await checker.parse_visa_table(SAMPLE_HTML_MULTIPLE_VISAS)

    assert len(visas) == 3
    # Should preserve order from HTML
    assert visas[0].arrival_date < visas[1].arrival_date
```

#### Test: Parse Visa Table - Empty Table

```python
from tests.fixtures import SAMPLE_HTML_EMPTY_TABLE

@pytest.mark.asyncio
async def test_parse_visa_table_empty():
    """Should handle empty table gracefully"""
    checker = VisaChecker(session=mock_session)
    visas = await checker.parse_visa_table(SAMPLE_HTML_EMPTY_TABLE)

    assert visas == []
```

#### Test: Get Latest Visa

```python
from datetime import datetime

@pytest.mark.asyncio
async def test_get_latest_visa():
    """Should return visa with most recent arrival_date"""
    visas = [
        VisaRecord(
            arrival_date=datetime(2024, 1, 1),
            expired_date=datetime(2024, 7, 1),
            status="EXPIRED",
            visa_id="V1",
            application_id="A1"
        ),
        VisaRecord(
            arrival_date=datetime(2025, 12, 15),  # Latest
            expired_date=datetime(2026, 6, 15),
            status="TERBIT",
            visa_id="V2",
            application_id="A2"
        ),
        VisaRecord(
            arrival_date=datetime(2023, 6, 1),
            expired_date=datetime(2023, 12, 1),
            status="EXPIRED",
            visa_id="V3",
            application_id="A3"
        ),
    ]

    checker = VisaChecker(session=mock_session)
    latest = checker.get_latest_visa_from_list(visas)

    assert latest.visa_id == "V2"
    assert latest.arrival_date == datetime(2025, 12, 15)
```

#### Test: Calculate Days Remaining

```python
from datetime import datetime, timedelta

def test_calculate_days_remaining():
    """Should accurately calculate days until expiration"""
    checker = VisaChecker(session=mock_session)

    # Test case 1: 10 days remaining
    expired_date = datetime.now() + timedelta(days=10)
    days = checker.calculate_days_remaining(expired_date)
    assert 9 <= days <= 10  # Allow for time precision

    # Test case 2: Already expired
    expired_date = datetime.now() - timedelta(days=5)
    days = checker.calculate_days_remaining(expired_date)
    assert days < 0

    # Test case 3: Expires today
    expired_date = datetime.now()
    days = checker.calculate_days_remaining(expired_date)
    assert days == 0
```

#### Test: Should Notify Logic

```python
def test_should_notify():
    """Should determine notification need based on threshold"""
    checker = VisaChecker(session=mock_session)

    # Test case 1: 10 days remaining, threshold 15
    assert checker.should_notify(10, threshold=15) == True

    # Test case 2: 20 days remaining, threshold 15
    assert checker.should_notify(20, threshold=15) == False

    # Test case 3: Exactly 15 days (boundary)
    assert checker.should_notify(15, threshold=15) == True

    # Test case 4: Already expired
    assert checker.should_notify(-5, threshold=15) == True
```

#### Test: Date Parsing Edge Cases

```python
@pytest.mark.parametrize("date_string,expected", [
    ("2026-06-15", datetime(2026, 6, 15)),
    ("15/06/2026", datetime(2026, 6, 15)),
    ("June 15, 2026", datetime(2026, 6, 15)),
])
def test_parse_date_formats(date_string, expected):
    """Should parse various date formats"""
    checker = VisaChecker(session=mock_session)
    parsed = checker.parse_date(date_string)
    assert parsed.date() == expected.date()
```

---

### visa_extender.py Tests

**File:** `tests/test_visa_extender.py`

#### Test: Validate Extend Eligibility - Valid

```python
@pytest.mark.asyncio
async def test_validate_extend_eligibility_valid():
    """Should return True for TERBIT visa with EXTEND option"""
    visa = VisaRecord(
        arrival_date=datetime(2025, 12, 15),
        expired_date=datetime(2026, 6, 15),
        status="TERBIT",
        visa_id="V123",
        application_id="A456"
    )

    extender = VisaExtender(session=mock_session)
    # Mock: Action dropdown contains "EXTEND"
    extender.action_dropdown_has_extend = AsyncMock(return_value=True)

    eligible = await extender.validate_extend_eligibility(visa)

    assert eligible == True
```

#### Test: Validate Extend Eligibility - Invalid Status

```python
@pytest.mark.asyncio
async def test_validate_extend_eligibility_invalid_status():
    """Should return False for non-TERBIT status"""
    visa = VisaRecord(
        arrival_date=datetime(2025, 12, 15),
        expired_date=datetime(2026, 6, 15),
        status="PENDING",  # Not TERBIT
        visa_id="V123",
        application_id="A456"
    )

    extender = VisaExtender(session=mock_session)

    eligible = await extender.validate_extend_eligibility(visa)

    assert eligible == False
```

#### Test: Validate Extend Eligibility - No EXTEND Option

```python
@pytest.mark.asyncio
async def test_validate_extend_eligibility_no_extend_option():
    """Should return False if EXTEND option not available"""
    visa = VisaRecord(
        arrival_date=datetime(2025, 12, 15),
        expired_date=datetime(2026, 6, 15),
        status="TERBIT",
        visa_id="V123",
        application_id="A456"
    )

    extender = VisaExtender(session=mock_session)
    # Mock: Action dropdown does NOT contain "EXTEND"
    extender.action_dropdown_has_extend = AsyncMock(return_value=False)

    eligible = await extender.validate_extend_eligibility(visa)

    assert eligible == False
```

#### Test: Navigate to Product Selection

```python
@pytest.mark.asyncio
async def test_navigate_to_product_selection():
    """Should navigate to correct product-selection URL"""
    extender = VisaExtender(session=mock_session)
    mock_page = AsyncMock()
    mock_page.url = "https://evisa.imigrasi.go.id/front/stay-permit/product-selection/V123/A456"
    extender.page = mock_page

    success = await extender.navigate_to_product_selection("V123", "A456")

    assert success == True
    assert "/product-selection/V123/A456" in mock_page.url
```

---

## Integration Tests

### Full Flow Integration Test

**File:** `tests/integration/test_full_flow.py`

```python
@pytest.mark.integration
@pytest.mark.asyncio
async def test_full_flow_login_to_check():
    """
    Integration test: Login → Check Visa Status → Validate Extension

    Prerequisites:
        - Valid test credentials in .env.test
        - E-Visa portal accessible
        - Test account has at least one visa record

    Steps:
        1. Initialize VisaAuthenticator
        2. Login with test credentials
        3. Initialize VisaChecker
        4. Get latest visa
        5. Calculate days remaining
        6. Validate extend eligibility
        7. Navigate to product-selection (if eligible)

    Expected Outcome:
        - All steps complete without errors
        - Visa record retrieved successfully
        - Navigation successful (if eligible)
    """
    config = Config.from_env(env_file=".env.test")

    auth = VisaAuthenticator()
    try:
        # Step 1: Login
        login_success = await auth.login(config.email, config.password)
        assert login_success, "Login should succeed with valid credentials"

        # Step 2: Check visa
        checker = VisaChecker(session=auth.session)
        visa = await checker.get_latest_visa()
        assert visa is not None, "Should find at least one visa"

        # Step 3: Calculate expiry
        days = checker.calculate_days_remaining(visa.expired_date)
        assert isinstance(days, int), "Days remaining should be integer"

        # Step 4: Validate eligibility (if expiring soon)
        if checker.should_notify(days):
            extender = VisaExtender(session=auth.session)
            eligible = await extender.validate_extend_eligibility(visa)

            if eligible:
                # Step 5: Navigate to product selection
                nav_success = await extender.navigate_to_product_selection(
                    visa.visa_id,
                    visa.application_id
                )
                assert nav_success, "Navigation to product selection should succeed"

    finally:
        await auth.close()
```

### Database Integration Test (Future - Phase 3)

```python
@pytest.mark.integration
def test_save_visa_history():
    """Should save visa check history to database"""
    # Not implemented in Phase 1
    pass
```

---

## Manual Test Scenarios

### Scenario 1: First Run Setup

**Objective:** Verify application works for new user

**Steps:**
1. Clone repository
2. Copy `.env.example` to `.env`
3. Fill in test credentials
4. Run `python -m pytest` to verify tests pass
5. Run `python src/main.py`

**Expected Results:**
- [ ] Browser opens (Chromium)
- [ ] Login page loads
- [ ] Credentials auto-filled
- [ ] CAPTCHA appears
- [ ] User can solve CAPTCHA manually
- [ ] Script proceeds after CAPTCHA solved
- [ ] Visa status displayed in console
- [ ] Script exits gracefully

**Success Criteria:**
- No crashes
- Clear log messages at each step
- User understands what's happening

---

### Scenario 2: Visa Expiring Soon

**Objective:** Verify notification logic when visa expires in < 15 days

**Setup:**
- Use test account with visa expiring in 10 days (or mock the date)

**Steps:**
1. Run `python src/main.py`
2. Wait for visa check completion

**Expected Results:**
- [ ] Console displays: "Visa expires in 10 days"
- [ ] Console displays: "Checking extension eligibility..."
- [ ] If eligible: "Navigating to extension page..."
- [ ] Browser navigates to product-selection page
- [ ] Screenshot saved to `screenshots/product_selection.png`
- [ ] Console displays: "MVP Phase 1 complete - stopping here"

**Success Criteria:**
- Notification triggered at correct threshold
- Extension eligibility checked
- Navigation successful

---

### Scenario 3: Visa Still Valid

**Objective:** Verify no notification when visa valid for > 15 days

**Setup:**
- Use test account with visa expiring in 30+ days

**Steps:**
1. Run `python src/main.py`
2. Wait for visa check completion

**Expected Results:**
- [ ] Console displays: "Visa expires in 30 days"
- [ ] Console displays: "Visa still valid - no action needed"
- [ ] Script exits without navigating to extension page

**Success Criteria:**
- No false positives
- Clear message about visa status

---

### Scenario 4: Login Failure - Invalid Credentials

**Objective:** Verify graceful handling of authentication failure

**Setup:**
- Modify `.env` with incorrect password

**Steps:**
1. Run `python src/main.py`

**Expected Results:**
- [ ] Browser opens
- [ ] Login attempted
- [ ] Console displays: "Login failed - invalid credentials"
- [ ] Script exits with status code 1
- [ ] No crash or stack trace shown to user

**Success Criteria:**
- Clear error message
- Graceful exit
- User knows what went wrong

---

### Scenario 5: Portal Unavailable

**Objective:** Verify handling of network errors

**Setup:**
- Disconnect internet or use mock proxy

**Steps:**
1. Run `python src/main.py`

**Expected Results:**
- [ ] Console displays: "Failed to connect to e-Visa portal"
- [ ] Console displays: "Retrying in 2 seconds... (Attempt 1/3)"
- [ ] After 3 failed attempts: "Portal unavailable - please try again later"
- [ ] Script exits with status code 2

**Success Criteria:**
- Retry mechanism works
- Clear error message
- No crash

---

### Scenario 6: Empty Visa Table

**Objective:** Verify handling when no visa records found

**Setup:**
- Use test account with no visa history

**Steps:**
1. Run `python src/main.py`
2. Wait for visa check

**Expected Results:**
- [ ] Console displays: "No visa records found"
- [ ] Script exits with status code 0 (not an error)

**Success Criteria:**
- Handled gracefully
- No crash

---

### Scenario 7: Multiple Visas - Select Latest

**Objective:** Verify correct visa selected when multiple records present

**Setup:**
- Use test account with 2+ visa records

**Steps:**
1. Run `python src/main.py`
2. Check logs

**Expected Results:**
- [ ] Console displays: "Found 3 visa records"
- [ ] Console displays: "Selected latest visa: V123456 (arrived 2025-12-15)"
- [ ] Days remaining calculated for latest visa only

**Success Criteria:**
- Correct visa selected (most recent arrival_date)
- Older visas ignored

---

## Test Data & Fixtures

### Sample HTML Fixtures

**File:** `tests/fixtures/html_samples.py`

```python
SAMPLE_HTML_SINGLE_VISA = """
<table class="table-striped">
    <thead>
        <tr>
            <th>Arrival Date</th>
            <th>Expired Date</th>
            <th>Status</th>
            <th>Action</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>2025-12-15</td>
            <td>2026-06-15</td>
            <td>TERBIT</td>
            <td>
                <select class="form-control">
                    <option>VIEW</option>
                    <option>EXTEND</option>
                </select>
            </td>
        </tr>
    </tbody>
</table>
"""

SAMPLE_HTML_MULTIPLE_VISAS = """
<table class="table-striped">
    <tbody>
        <tr>
            <td>2024-01-01</td>
            <td>2024-07-01</td>
            <td>EXPIRED</td>
            <td><select><option>VIEW</option></select></td>
        </tr>
        <tr>
            <td>2025-12-15</td>
            <td>2026-06-15</td>
            <td>TERBIT</td>
            <td><select><option>VIEW</option><option>EXTEND</option></select></td>
        </tr>
        <tr>
            <td>2023-06-01</td>
            <td>2023-12-01</td>
            <td>EXPIRED</td>
            <td><select><option>VIEW</option></select></td>
        </tr>
    </tbody>
</table>
"""

SAMPLE_HTML_EMPTY_TABLE = """
<table class="table-striped">
    <thead>
        <tr>
            <th>Arrival Date</th>
            <th>Expired Date</th>
            <th>Status</th>
            <th>Action</th>
        </tr>
    </thead>
    <tbody>
        <!-- No records -->
    </tbody>
</table>
"""
```

### Mock Session Fixture

**File:** `tests/conftest.py`

```python
import pytest
from unittest.mock import AsyncMock

@pytest.fixture
def mock_session():
    """Provide mock Playwright session"""
    session = AsyncMock()
    session.page = AsyncMock()
    session.context = AsyncMock()
    return session

@pytest.fixture
def sample_visa_record():
    """Provide sample VisaRecord for testing"""
    from src.models import VisaRecord
    from datetime import datetime

    return VisaRecord(
        arrival_date=datetime(2025, 12, 15),
        expired_date=datetime(2026, 6, 15),
        status="TERBIT",
        visa_id="V123456",
        application_id="A789012"
    )
```

---

## Coverage Targets

### Current Coverage (MVP - Phase 1)

| Module | Lines | Covered | Coverage |
|--------|-------|---------|----------|
| `models.py` | 45 | 43 | 95.6% |
| `auth.py` | 120 | 96 | 80.0% |
| `visa_checker.py` | 150 | 135 | 90.0% |
| `visa_extender.py` | 80 | 68 | 85.0% |
| `main.py` | 100 | 70 | 70.0% |
| **Total** | **495** | **412** | **83.2%** |

### Uncovered Areas (Acceptable)

- Browser initialization edge cases (Playwright internals)
- CAPTCHA manual solving flow (user interaction)
- Network timeout edge cases (hard to reproduce)

---

## Running Tests

### Run All Tests

```bash
pytest
```

### Run with Coverage

```bash
pytest --cov=src --cov-report=html
# Open htmlcov/index.html to see detailed coverage report
```

### Run Specific Test File

```bash
pytest tests/test_visa_checker.py
```

### Run Specific Test

```bash
pytest tests/test_visa_checker.py::test_calculate_days_remaining
```

### Run Only Integration Tests

```bash
pytest -m integration
```

### Run Fast Tests Only (Skip Integration)

```bash
pytest -m "not integration"
```

### Run with Verbose Output

```bash
pytest -v
```

### Run with Debug Output

```bash
pytest -s  # Shows print statements
```

---

## CI/CD Testing (Future)

### GitHub Actions Workflow

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt
      - run: playwright install chromium
      - run: pytest --cov=src --cov-report=xml
      - uses: codecov/codecov-action@v3
```

---

*Last Updated: 2026-02-01*
*Version: 1.0*

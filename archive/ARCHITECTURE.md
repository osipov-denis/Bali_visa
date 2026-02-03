# Architecture Overview

**Project:** Bali Visa Auto-Extension Application
**Version:** 1.0
**Last Updated:** 2026-02-01

---

## Table of Contents

1. [System Components](#system-components)
2. [Data Models](#data-models)
3. [Module Dependencies](#module-dependencies)
4. [Error Handling Strategy](#error-handling-strategy)
5. [Concurrency & Async Patterns](#concurrency--async-patterns)
6. [Security Architecture](#security-architecture)
7. [External Dependencies](#external-dependencies)

---

## System Components

### 1. Authentication Layer (`src/auth.py`)

**Responsibility:** Handle login, session management, and CAPTCHA challenges

**Class:** `VisaAuthenticator`

**Key Functions:**

```python
class VisaAuthenticator:
    async def __init__(self):
        """Initialize Playwright browser instance"""

    async def login(email: str, password: str) -> bool:
        """
        Authenticate user on e-Visa portal

        Args:
            email: User's email address
            password: User's password

        Returns:
            bool: True if login successful, False otherwise

        Raises:
            LoginError: If authentication fails after retries
            TimeoutError: If page load exceeds 30 seconds
        """

    async def handle_captcha() -> CaptchaResult:
        """
        Detect and handle reCAPTCHA challenge

        Returns:
            CaptchaResult: SOLVED, PENDING, or FAILED

        Strategy:
            - Detect CAPTCHA iframe presence
            - Pause execution
            - Display message: "Please solve CAPTCHA manually"
            - Wait for user to complete
            - Resume after successful solve
        """

    async def get_session_cookies() -> dict:
        """Extract session cookies for reuse"""

    async def close(self):
        """Cleanup browser resources"""
```

**Dependencies:**
- Playwright (browser automation)
- `config.yaml` (timeout settings)
- `.env` (credentials)

**Error Handling:**
- Retry login up to 3 times with exponential backoff (2s, 4s, 8s)
- Log all attempts with timestamps
- Clear error messages for common failures (invalid credentials, network issues)

---

### 2. Visa Status Checker (`src/visa_checker.py`)

**Responsibility:** Parse visa data, calculate expiration, determine notification need

**Class:** `VisaChecker`

**Key Functions:**

```python
class VisaChecker:
    async def __init__(self, session: PlaywrightSession):
        """Initialize with authenticated session"""

    async def get_latest_visa() -> Optional[VisaRecord]:
        """
        Retrieve and parse latest visa from stay-permit table

        Returns:
            VisaRecord: Most recent visa record (sorted by arrival_date)
            None: If no visas found

        Steps:
            1. Navigate to /front/applications/stay-permit
            2. Locate table element
            3. Parse all rows
            4. Convert to VisaRecord objects
            5. Sort by arrival_date descending
            6. Return first (latest) record
        """

    def calculate_days_remaining(self, expired_date: datetime) -> int:
        """
        Calculate days until visa expiration

        Args:
            expired_date: Visa expiration date

        Returns:
            int: Days remaining (negative if expired)
        """

    def should_notify(self, days_remaining: int, threshold: int = 15) -> bool:
        """
        Determine if user should be notified

        Args:
            days_remaining: Days until expiration
            threshold: Notification threshold in days (default: 15)

        Returns:
            bool: True if notification needed
        """

    async def parse_visa_table(self, html: str) -> list[VisaRecord]:
        """
        Parse HTML table into VisaRecord objects

        Args:
            html: Raw HTML of stay-permit page

        Returns:
            list[VisaRecord]: All visa records found

        Raises:
            ParseError: If table structure unexpected
        """
```

**Dependencies:**
- `auth.py` (requires authenticated session)
- `models.py` (VisaRecord dataclass)
- BeautifulSoup / lxml (HTML parsing)

**DOM Selectors (Fragile - May Change!):**

```python
SELECTORS = {
    'visa_table': 'table.table-striped',  # Main visa table
    'table_rows': 'tbody tr',
    'arrival_date': 'td:nth-child(1)',
    'expired_date': 'td:nth-child(2)',
    'status': 'td:nth-child(3)',
    'action_dropdown': 'select.form-control',
}
```

**Date Parsing:**
- Expected format: `YYYY-MM-DD` or `DD/MM/YYYY`
- Fallback parsing using `dateutil.parser`
- Timezone: UTC+8 (WITA - Indonesia Central Time)

---

### 3. Visa Extension Handler (`src/visa_extender.py`)

**Responsibility:** Validate eligibility and navigate to extension page

**Class:** `VisaExtender`

**Key Functions:**

```python
class VisaExtender:
    async def __init__(self, session: PlaywrightSession):
        """Initialize with authenticated session"""

    async def validate_extend_eligibility(self, visa: VisaRecord) -> bool:
        """
        Check if visa is eligible for extension

        Args:
            visa: VisaRecord to validate

        Returns:
            bool: True if eligible for extension

        Validation Rules:
            1. Status must be "TERBIT" (issued)
            2. Action dropdown must contain "EXTEND" option
            3. Expired date must be >= today (not already expired)
        """

    async def navigate_to_product_selection(
        self,
        visa_id: str,
        application_id: str
    ) -> bool:
        """
        Navigate to product selection page

        Args:
            visa_id: Visa ID from VisaRecord
            application_id: Application ID from VisaRecord

        Returns:
            bool: True if navigation successful

        URL Pattern:
            /front/stay-permit/product-selection/{visa_id}/{application_id}

        Verification:
            - Check URL matches expected pattern
            - Verify page title contains "Product Selection"
            - Take screenshot for debugging
            - Log success
            - STOP EXECUTION (MVP boundary)
        """

    async def take_screenshot(self, filename: str = "product_selection.png"):
        """Capture screenshot for verification"""
```

**Dependencies:**
- `visa_checker.py` (VisaRecord)
- `models.py`

**MVP Boundary:**
- Phase 1 stops at product-selection page navigation
- No form filling or payment processing in MVP

---

### 4. Notification System (`src/notifications.py`)

**Responsibility:** Send notifications to user (Future - Phase 3)

**Class:** `NotificationManager`

**Key Functions:**

```python
class NotificationManager:
    async def send_telegram(
        self,
        message: str,
        bot_token: str,
        chat_id: str
    ) -> bool:
        """Send Telegram notification"""

    async def send_email(
        self,
        subject: str,
        body: str,
        recipient: str,
        smtp_config: dict
    ) -> bool:
        """Send email notification"""

    def format_expiry_message(
        self,
        visa: VisaRecord,
        days_remaining: int
    ) -> str:
        """
        Format notification message

        Example:
            🚨 Visa Expiration Alert

            Your Indonesia visa expires in 10 days!
            Expiry Date: 2026-06-15

            Please extend your visa as soon as possible.

            Visa ID: V123456
            Application ID: A789012
        """
```

**Dependencies:**
- `requests` (Telegram Bot API)
- `smtplib` (Email)
- `.env` (notification credentials)

**Status:** Not implemented in Phase 1 (MVP)

---

### 5. Main Orchestrator (`src/main.py`)

**Responsibility:** Entry point, workflow orchestration, error handling

**Main Flow:**

```python
async def main():
    """
    Main execution flow

    Steps:
        1. Load configuration from .env and config.yaml
        2. Initialize VisaAuthenticator
        3. Attempt login (with retry logic)
        4. Initialize VisaChecker
        5. Get latest visa record
        6. Calculate days remaining
        7. Determine if notification needed
        8. If eligible, initialize VisaExtender
        9. Validate extend eligibility
        10. Navigate to product-selection page
        11. Log completion and exit

    Error Handling:
        - Catch all exceptions at top level
        - Log errors with stack trace
        - Send error notification (if configured)
        - Exit with appropriate status code
            - 0: Success
            - 1: Login failed
            - 2: Visa check failed
            - 3: Extension navigation failed
    """

    logger = setup_logging()
    config = load_config()

    try:
        # Authentication
        auth = VisaAuthenticator()
        success = await auth.login(
            email=config.email,
            password=config.password
        )
        if not success:
            logger.error("Login failed")
            sys.exit(1)

        # Visa checking
        checker = VisaChecker(session=auth.session)
        visa = await checker.get_latest_visa()

        if visa is None:
            logger.warning("No visa records found")
            sys.exit(0)

        days = checker.calculate_days_remaining(visa.expired_date)
        logger.info(f"Visa expires in {days} days")

        # Extension flow (if needed)
        if checker.should_notify(days):
            logger.info("Visa expiring soon - checking extension eligibility")
            extender = VisaExtender(session=auth.session)

            if await extender.validate_extend_eligibility(visa):
                await extender.navigate_to_product_selection(
                    visa.visa_id,
                    visa.application_id
                )
                logger.info("MVP Phase 1 complete - stopped at product selection")
            else:
                logger.warning("Visa not eligible for extension")
        else:
            logger.info("Visa still valid - no action needed")

    except Exception as e:
        logger.exception("Unexpected error occurred")
        sys.exit(255)

    finally:
        await auth.close()
```

---

## Data Models

### VisaRecord

```python
from dataclasses import dataclass
from datetime import datetime

@dataclass
class VisaRecord:
    """Represents a visa record from e-Visa portal"""

    arrival_date: datetime
    expired_date: datetime
    status: str  # "TERBIT", "PENDING", "REJECTED", etc.
    visa_id: str
    application_id: str

    def __str__(self) -> str:
        return (
            f"Visa {self.visa_id}: "
            f"Arrived {self.arrival_date.strftime('%Y-%m-%d')}, "
            f"Expires {self.expired_date.strftime('%Y-%m-%d')}, "
            f"Status: {self.status}"
        )

    def is_valid(self) -> bool:
        """Check if visa is currently valid"""
        return self.expired_date > datetime.now()

    def days_until_expiry(self) -> int:
        """Calculate days until expiration"""
        delta = self.expired_date - datetime.now()
        return delta.days
```

### Config

```python
from dataclasses import dataclass
from typing import Optional

@dataclass
class Config:
    """Application configuration"""

    # E-Visa credentials
    email: str
    password: str

    # Application settings
    check_interval_hours: int = 24
    expiry_warning_days: int = 15
    log_level: str = "INFO"

    # Browser settings
    headless: bool = False  # Set to True for cron jobs
    timeout_seconds: int = 30

    # Notification settings (optional)
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    smtp_server: Optional[str] = None
    smtp_port: Optional[int] = None
    smtp_email: Optional[str] = None
    smtp_password: Optional[str] = None
    notification_recipient: Optional[str] = None

    @classmethod
    def from_env(cls) -> 'Config':
        """Load configuration from environment variables"""
        from os import getenv
        from dotenv import load_dotenv

        load_dotenv()

        return cls(
            email=getenv('EVISA_EMAIL'),
            password=getenv('EVISA_PASSWORD'),
            check_interval_hours=int(getenv('CHECK_INTERVAL_HOURS', 24)),
            expiry_warning_days=int(getenv('EXPIRY_WARNING_DAYS', 15)),
            log_level=getenv('LOG_LEVEL', 'INFO'),
            # ... other fields
        )
```

### CaptchaResult (Enum)

```python
from enum import Enum

class CaptchaResult(Enum):
    """Result of CAPTCHA handling"""
    SOLVED = "solved"
    PENDING = "pending"
    FAILED = "failed"
    NOT_PRESENT = "not_present"
```

---

## Module Dependencies

```
main.py
  │
  ├─── auth.py
  │      └─── Playwright
  │      └─── .env (credentials)
  │
  ├─── visa_checker.py
  │      ├─── auth.py (session)
  │      ├─── models.py (VisaRecord)
  │      └─── BeautifulSoup (HTML parsing)
  │
  ├─── visa_extender.py
  │      ├─── auth.py (session)
  │      └─── models.py (VisaRecord)
  │
  ├─── notifications.py (Phase 3)
  │      ├─── models.py
  │      └─── .env (notification credentials)
  │
  └─── models.py
         └─── dataclasses (standard library)
```

**Import Order (to avoid circular dependencies):**

1. `models.py` (no internal dependencies)
2. `auth.py` (depends on models)
3. `visa_checker.py` (depends on auth, models)
4. `visa_extender.py` (depends on auth, models)
5. `notifications.py` (depends on models)
6. `main.py` (orchestrates all modules)

---

## Error Handling Strategy

### Retry Policy

**Network Operations:**
- Max retries: 3
- Backoff strategy: Exponential (2^n seconds)
- Retry on: `TimeoutError`, `NetworkError`, `502/503/504 HTTP errors`
- Do not retry on: `401/403 Unauthorized`, `400 Bad Request`

**Example:**

```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=2, min=2, max=10)
)
async def login_with_retry(email, password):
    return await auth.login(email, password)
```

### Timeout Configuration

| Operation | Timeout | Rationale |
|-----------|---------|-----------|
| Page load | 30s | Portal can be slow |
| Login | 60s | Includes CAPTCHA wait |
| Table parsing | 10s | Should be fast |
| Navigation | 15s | Page transitions |
| API calls | 5s | Notifications |

### Graceful Degradation

1. **CAPTCHA Challenge:** Fall back to manual mode
2. **Portal Unavailable:** Log error, schedule retry
3. **Parse Failure:** Log raw HTML, send error notification
4. **Notification Failure:** Log locally, continue execution

### Logging Levels

```python
# ERROR: Critical failures requiring immediate attention
logger.error("Login failed after 3 attempts")

# WARNING: Unexpected but handled situations
logger.warning("No visa records found in table")

# INFO: Normal operation milestones
logger.info("Successfully logged in")

# DEBUG: Detailed diagnostic information
logger.debug(f"Parsed {len(visas)} visa records")
```

**Log Format:**

```
2026-02-01 10:30:45 [INFO] src.auth - Login successful
2026-02-01 10:30:47 [DEBUG] src.visa_checker - Found 3 visa records
2026-02-01 10:30:48 [WARNING] src.visa_checker - Multiple active visas, using latest
```

---

## Concurrency & Async Patterns

### Why Async?

- Browser automation (Playwright) is inherently async
- I/O-bound operations (network requests, page loads)
- Future: Parallel notification sending (Telegram + Email)

### Async Best Practices

```python
# ✅ Good: Await all async calls
async def check_visa():
    visa = await checker.get_latest_visa()
    return visa

# ❌ Bad: Forgetting await
async def check_visa_bad():
    visa = checker.get_latest_visa()  # Returns coroutine, not VisaRecord!
    return visa
```

### Context Managers

```python
# Browser lifecycle management
async with VisaAuthenticator() as auth:
    await auth.login(email, password)
    # Browser automatically closed on exit
```

---

## Security Architecture

### Credential Storage

**NEVER store credentials in:**
- Source code
- Git repository
- Logs
- Screenshots

**ALWAYS store credentials in:**
- `.env` file (gitignored)
- Environment variables (for production)
- Encrypted secrets manager (future)

### Sensitive Data Handling

```python
# ✅ Good: Mask password in logs
logger.info(f"Logging in as {email}")

# ❌ Bad: Expose password
logger.debug(f"Login with {email}:{password}")  # NEVER DO THIS
```

### Session Security

- Session cookies stored in memory only
- No persistent cookie storage
- Session expires after browser close
- Re-authenticate for each run (no session reuse in MVP)

### HTTPS Enforcement

```python
# Verify all portal URLs use HTTPS
assert url.startswith('https://'), "Insecure URL detected"
```

---

## External Dependencies

### Production Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| playwright | ^1.40.0 | Browser automation |
| python-dotenv | ^1.0.0 | Environment variable management |
| beautifulsoup4 | ^4.12.0 | HTML parsing |
| lxml | ^5.0.0 | XML/HTML parser (faster) |
| pyyaml | ^6.0.0 | Config file parsing |
| python-dateutil | ^2.8.0 | Flexible date parsing |
| tenacity | ^8.2.0 | Retry logic |

### Development Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| pytest | ^8.0.0 | Testing framework |
| pytest-asyncio | ^0.23.0 | Async test support |
| mypy | ^1.8.0 | Static type checking |
| black | ^24.0.0 | Code formatting |
| ruff | ^0.1.0 | Fast linting |

### Future Dependencies (Phase 2+)

- `python-telegram-bot` (Telegram notifications)
- `aiosmtplib` (Async email)
- `APScheduler` (Cron jobs)
- `sqlalchemy` (Database logging)
- `flask` (Web dashboard)

---

## Performance Considerations

### Bottlenecks

1. **Browser startup:** ~2-3 seconds (Chromium launch)
2. **Page loads:** 5-10 seconds per page (network dependent)
3. **CAPTCHA:** Unbounded (manual solving)

### Optimizations (Future)

- [ ] Reuse browser instance across runs (session persistence)
- [ ] Headless mode for scheduled checks (faster)
- [ ] Cache DOM selectors after first successful parse
- [ ] Parallel notification sending (Telegram + Email)

### Expected Runtime (MVP)

```
Browser startup:     2-3s
Login page load:     5s
Login submission:    3s
CAPTCHA (manual):    30-60s
Stay-permit page:    5s
Table parsing:       <1s
Extension nav:       3s
------------------------------
Total (no CAPTCHA):  ~20s
Total (w/ CAPTCHA):  ~90s
```

---

## Testing Strategy

See [TESTING.md](TESTING.md) for detailed test specifications.

**Key Principles:**
- Unit tests for all parsing logic
- Mock Playwright for fast tests
- Integration tests with real portal (nightly)
- Manual verification for critical paths

---

## Future Architecture Changes (Post-MVP)

### Phase 2: Form Automation
- Add `FormFiller` class for product selection
- Document upload handler
- Payment flow coordinator

### Phase 3: Monitoring
- Add `Scheduler` class (APScheduler)
- Persistent storage (SQLite)
- Notification queue system

### Phase 4: Scalability
- Multi-user support (database per user)
- Docker containerization
- Cloud deployment (AWS Lambda + EventBridge)
- Web dashboard (Flask/FastAPI + React)

---

*Last Updated: 2026-02-01*
*Version: 1.0*

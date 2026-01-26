# Project Context for Claude

## Project Overview

**Name:** Visa Assistant Bot v2.0
**Purpose:** Automate Indonesian visa applications via Telegram
**Status:** MVP Complete, Production Ready
**Stack:** Python 3.12, Telegram PTB 21.0, FastAPI, PostgreSQL 16, Redis 7, Docker
**Last Updated:** 2026-01-26

## High-Level Architecture

```
┌─────────────────┐
│  Telegram User  │
└────────┬────────┘
         │
    ┌────▼─────┐
    │   Bot    │◄────┐
    └────┬─────┘     │
         │           │
    ┌────▼─────┐     │
    │PostgreSQL│     │
    └────┬─────┘     │
         │           │
┌────────▼────────┐  │
│   Scheduler     │  │
│ (Daily 9AM UTC) │──┘
└────────┬────────┘
         │
    ┌────▼─────┐
    │  Redis   │
    └──────────┘
         │
    ┌────▼─────┐
    │eVisa API │
    └──────────┘
```

## Key Components

### telegram_bot/ (Main Bot)
- **Purpose:** User interaction layer
- **Key Files:**
  - `bot.py` - Entry point, conversation handler (200 lines)
  - `handlers.py` - 29 user stories implementation (1,465 lines)
  - `database.py` - PostgreSQL wrapper (250 lines)
  - `evisa_client.py` - HTTP client for eVisa API (420 lines)
- **Database:** Uses 7-table schema from `db/models.py`
- **Features:** OCR, visa submission, batch mode, notifications

### scheduler/ (Background Jobs)
- **Purpose:** Daily visa monitoring and notifications
- **Key Files:**
  - `visa_monitor.py` - Check expiring visas (395 lines)
  - `cron_scheduler.py` - APScheduler wrapper (220 lines)
- **Schedule:** Daily at 9:00 AM UTC
- **Notifications:** 15/7/3 days before expiry

### evisa-api/ (Automation Service)
- **Purpose:** Automate eVisa portal interactions
- **Key Files:**
  - `main.py` - FastAPI app (120 lines)
  - `parsers/evisa_parser.py` - Playwright automation (470 lines)
  - `services/captcha_solver.py` - 2captcha integration (280 lines)
  - `services/email_service.py` - mail.tm integration (350 lines)
- **Tech:** FastAPI, Playwright, async/await
- **API:** POST /evisa/submit, GET /health

### db/ (Database Layer)
- **Purpose:** PostgreSQL schema and operations
- **Key Files:**
  - `models.py` - SQLAlchemy models (7 tables, 382 lines)
  - `operations.py` - CRUD functions (679 lines)
  - `migrations/` - Alembic migrations
- **Tables:** users, passport_data, visas, visa_extensions, visa_documents, group_applications, group_participants, notifications

### services/ (Shared Services)
- **Purpose:** Reusable services across components
- **Key Files:**
  - `ocr_service.py` - Async OCR wrapper with Redis cache (650 lines)
  - `dummy_ticket_service.py` - Dummy ticket integration (430 lines)

## Key Decisions & Rationale

### Decision 001: PostgreSQL over MongoDB
- **Reason:** ACID guarantees for financial data (visa payments)
- **Trade-off:** Less flexible schema, but more reliable
- **Status:** Implemented ✅

### Decision 002: 3 OCR Engines (EasyOCR, Surya, Tesseract)
- **Reason:** Majority voting increases accuracy from 70% → 85%+
- **Trade-off:** Slower (15-20s), but acceptable for visa use case
- **Status:** Implemented ✅

### Decision 003: Redis for OCR Caching
- **Reason:** 50%+ cache hit rate, 15s → 100ms for repeated scans
- **Trade-off:** Additional dependency, but massive UX improvement
- **Status:** Implemented ✅

### Decision 004: FastAPI Microservice for eVisa Automation
- **Reason:** Separation of concerns, independent scaling
- **Trade-off:** More complex deployment, but better maintainability
- **Status:** Implemented ✅

### Decision 005: Manual Dummy Ticket Orders (No API)
- **Reason:** API costs $50-100/month, manual is $0 (MVP phase)
- **Trade-off:** Less automation, but validates demand first
- **Status:** Implemented ✅

## Database Schema (7 Tables)

```sql
users
  ├── telegram_id (PK)
  ├── username
  ├── language (ru/en)
  └── created_at

passport_data
  ├── id (PK)
  ├── user_id (FK → users)
  ├── full_name, passport_number, nationality, ...
  ├── ocr_confidence
  └── passport_photo_file_id

visas
  ├── id (PK)
  ├── user_id (FK → users)
  ├── passport_id (FK → passport_data)
  ├── status (pending/active/expired)
  ├── expiry_date
  ├── email, password_encrypted (Fernet)
  └── payment_url

visa_extensions
  ├── id (PK)
  ├── visa_id (FK → visas)
  ├── extension_number (1-4)
  └── new_expiry_date

visa_documents
  ├── id (PK)
  ├── visa_id (FK → visas)
  ├── document_type (photo/ticket)
  └── file_id

group_applications
  ├── group_id (UUID, PK)
  ├── admin_user_id (FK → users)
  ├── participant_count
  └── payment_url

group_participants
  ├── id (PK)
  ├── group_id (FK → group_applications)
  ├── passport_id (FK → passport_data)
  └── visa_id (FK → visas)

notifications
  ├── id (PK)
  ├── user_id (FK → users)
  ├── visa_id (FK → visas)
  ├── notification_type (15_day/7_day/3_day)
  ├── sent_at
  └── acknowledged
```

## Common Tasks

### Add New Bot Handler

```python
# 1. Add handler function in telegram_bot/handlers.py
async def my_new_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle [purpose]."""
    user_id = update.effective_user.id
    lang = (await get_user(user_id) or {}).get('language', 'en')

    # Implementation
    await update.message.reply_text(
        "Response text",
        reply_markup=get_some_keyboard(lang)
    )

    return NEXT_STATE

# 2. Register in telegram_bot/bot.py conversation handler
conv_handler.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, my_new_handler),
    state=MY_STATE
)

# 3. Add test in tests/test_handlers.py
async def test_my_new_handler():
    update = create_mock_update(text="test input")
    result = await my_new_handler(update, context)
    assert result == NEXT_STATE
```

### Add Database Migration

```bash
cd db
alembic revision -m "add new column to users"
# Edit generated file in db/migrations/versions/
nano db/migrations/versions/xxx_add_new_column.py
# Apply migration
alembic upgrade head
```

### Add New eVisa API Endpoint

```python
# 1. Define Pydantic schemas in evisa-api/api/schemas.py
class MyRequest(BaseModel):
    field1: str
    field2: int

class MyResponse(BaseModel):
    result: str

# 2. Add route in evisa-api/api/routes.py
@router.post("/my-endpoint", response_model=MyResponse)
async def my_endpoint(request: MyRequest):
    # Implementation
    return MyResponse(result="success")

# 3. Add test in tests/test_evisa_api.py
async def test_my_endpoint():
    response = await client.post("/my-endpoint", json={"field1": "test", "field2": 123})
    assert response.status_code == 200
```

## Code Conventions

### Python Style
- **Standard:** PEP 8
- **Line length:** 100 characters (Black default)
- **Type hints:** All public functions
- **Docstrings:** Google style for public APIs
- **Async/await:** Use for all I/O operations (DB, HTTP, file reads)

### Naming Conventions
- **Functions/variables:** snake_case
- **Classes:** PascalCase
- **Constants:** UPPER_SNAKE_CASE
- **Private methods:** _leading_underscore

### Error Handling
- Catch specific exceptions (not bare `except:`)
- Log errors with context (user_id, request_id, stack trace)
- Return user-friendly messages in Telegram bot

### Testing
- **Framework:** pytest
- **Style:** Arrange-Act-Assert
- **Mocking:** Use pytest fixtures from conftest.py
- **Coverage:** Target 60%+ (current: 65-70%)

## Current Issues & TODO

### High Priority
- [ ] Add Prometheus dashboards (Grafana)
- [ ] Implement rate limiting for eVisa API
- [ ] Add E2E tests for Telegram bot flows
- [ ] Disaster recovery plan

### Medium Priority
- [ ] Feature flags system (LaunchDarkly/Unleash)
- [ ] Automated dependency updates (Dependabot)
- [ ] Performance budgets in CI/CD

### Low Priority
- [ ] Multi-country support (Thailand, Vietnam)
- [ ] White-label API for travel agencies
- [ ] AI visa consultant (GPT-4 integration)

### Completed ✅
- [x] Database migrations (Alembic)
- [x] CI/CD pipeline (GitHub Actions)
- [x] Docker Compose setup
- [x] 60%+ test coverage
- [x] Comprehensive documentation

## Useful Context for AI

### When editing telegram_bot/handlers.py:
- Remember: 29 user stories (US-001 to US-029)
- All handlers are async
- Use i18n for RU/EN support (see `keyboard_builders.py`)
- State machine: 24 conversation states defined
- Always reply to user (never leave hanging)

### When editing database.py:
- Wraps db/operations.py (don't duplicate logic)
- Always use transactions for multi-table updates
- Encrypt passwords with `utils/crypto.py`
- Use synchronous operations (bot uses run_in_executor)

### When editing evisa-api/:
- All endpoints are async
- Use Pydantic for validation
- Playwright browser is headless by default
- 2captcha has 60s timeout (configurable)
- Always close browser in finally block

### When writing tests:
- Use pytest fixtures from conftest.py
- Mock external services (OCR, eVisa API, Telegram)
- Aim for 60%+ coverage
- Test happy path + edge cases + error cases

## Project Metrics

### Code Statistics
- **Total Lines:** ~15,000
- **Languages:** Python (100%)
- **Tests:** 90+ test cases
- **Coverage:** 65-70%

### Development Timeline
- **Start Date:** 2026-01-24
- **MVP Complete:** 2026-01-26
- **Duration:** ~2 days (with AI automation)
- **Original Estimate:** 4 weeks
- **Speed-up:** 14x faster

### Quality Metrics
- **OCR Accuracy:** 85%+ (with 3-engine voting)
- **Test Coverage:** 65-70% (exceeds 60% target)
- **CI/CD:** Full automation (test, lint, build, deploy)
- **Documentation:** Comprehensive (5 docs, 25k words)

## Environment Variables

### Required (Minimum)
```bash
BOT_TOKEN=                # Telegram bot token
DATABASE_URL=             # PostgreSQL connection
REDIS_URL=                # Redis connection
CAPTCHA_API_KEY=          # 2captcha API key
ENCRYPTION_KEY=           # Fernet encryption key
```

### Optional (Advanced)
```bash
EVISA_API_URL=            # Default: http://evisa-api:8000
EVISA_API_TIMEOUT=        # Default: 300 (5 minutes)
SCHEDULER_CRON_HOUR=      # Default: 9 (9:00 AM UTC)
OCR_CONFIDENCE_THRESHOLD= # Default: 0.70
```

## Deployment

### Local Development
```bash
docker-compose up -d
```

### Production
```bash
# Via GitHub Actions (auto-deploy on push to main)
git push origin main

# Or manually via SSH
ssh user@server
cd Bali_visa
git pull
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## Related Documentation

- **README.md** - Project overview
- **docs/01_DEVELOPMENT_ANALYSIS.md** - Quality analysis + recommendations
- **docs/02_QUICK_START_GUIDE.md** - Setup and deployment guide
- **docs/03_MARKET_RESEARCH.md** - Market analysis and growth strategy
- **docs/04_DOCUMENTATION_STRATEGY.md** - Documentation best practices
- **docs/05_TOKEN_OPTIMIZATION.md** - AI token optimization guide

## Support & Resources

- **Issues:** GitHub Issues
- **Telegram:** @your_support_bot
- **Email:** support@yourdomain.com
- **Documentation:** docs/ folder
- **API Docs:** evisa-api/README.md, services/README.md

---

**For Claude Code Users:**

This file is your primary context. Always read this first when starting new tasks on this project. It contains:
- Architecture overview
- Key decisions and rationale
- Common task templates
- Code conventions
- Current priorities

Update this file after significant architectural changes.

**Last Updated:** 2026-01-26

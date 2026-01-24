# Code Inventory: Existing Components

**Date:** 2026-01-24
**Purpose:** Clarify what's already built and ready to reuse for unified Visa Assistant Bot

---

## 📊 Component Readiness Matrix

| Component | Status | Quality | Tests | Reusability | Action Required |
|-----------|--------|---------|-------|-------------|-----------------|
| **Auth (Playwright)** | ✅ 95% | 🟢 High | ❌ None | 🟢 Direct | API wrapper |
| **Visa Status Checker** | ✅ 90% | 🟢 High | ❌ None | 🟢 Direct | Integrate to scheduler |
| **Visa Extender** | ✅ 85% | 🟡 Medium | ❌ None | 🟡 Partial | Complete extension flow |
| **OCR (3 engines)** | ✅ 90% | 🟢 High | ✅ Auto-test | 🟢 Direct | Async wrapper |
| **Telegram Bot** | ✅ 85% | 🟡 Medium | ❌ None | 🟡 Refactor | Update to new user flows |
| **Database (SQLite)** | ✅ 50% | 🔴 Low | ❌ None | ❌ Replace | Migrate to PostgreSQL |
| **File Storage** | ✅ 70% | 🟡 Medium | ❌ None | 🟢 Direct | Keep Telegram file_ids |

**Legend:**
- ✅ Built | ⚠️ Partial | ❌ Missing
- 🟢 Ready | 🟡 Needs work | 🔴 Replace

---

## 📁 File Structure Analysis

```
Bali_visa/
├── src/
│   ├── auth.py              ✅ 95% ready - Playwright login automation
│   ├── visa_checker.py      ✅ 90% ready - Status checking & date parsing
│   ├── visa_extender.py     ✅ 85% ready - Extension flow (incomplete)
│   ├── notifications.py     ⚠️ 40% ready - Basic notifications
│   └── main.py              ⚠️ 60% ready - CLI interface (needs refactor)
│
├── telegram_bot/
│   ├── bot.py               ✅ 85% ready - Bot scaffold with PTB v21
│   ├── handlers.py          ⚠️ 70% ready - Basic conversation flow
│   ├── database.py          ⚠️ 50% ready - SQLite ORM (REPLACE with PostgreSQL)
│   ├── storage.py           ✅ 80% ready - File upload management
│   ├── passport_ocr.py      ✅ 90% ready - OCR integration in bot
│   └── config.py            ✅ 90% ready - Bot configuration
│
├── OCR/
│   └── passport_ocr.py      ✅ 90% ready - 3 engines with fallback
│       - EasyOCR (primary, 90% accuracy)
│       - Surya (fallback)
│       - Tesseract (fallback)
│       - MRZ parsing (ICAO Doc 9303)
│       - PDF support (PyMuPDF)
│       - Preprocessing (OpenCV)
│
├── config/
│   └── config.yaml          ✅ 90% ready - App configuration
│
├── tests/
│   └── OCR_test/            ✅ Auto-test files (10 samples, 80% success)
│
└── .env                     ✅ Configuration ready
```

---

## 🔍 Detailed Component Analysis

### 1. Authentication Module (`src/auth.py`)

**Status:** ✅ **95% Ready**

**What it does:**
- Automated login to evisa.imigrasi.go.id
- Email/password form filling
- "Remember me" checkbox handling
- reCAPTCHA manual solving (waits 3 minutes for user)
- URL change verification after login
- Comprehensive logging

**Code Quality:** 🟢 High
- Clean async/await
- Good error handling
- Configurable browser options (headless mode)
- Proper logging with levels

**Reusability:** 🟢 Direct reuse in `evisa-api` service

**What's needed:**
- Wrap in FastAPI endpoint
- Add 2captcha integration for automatic CAPTCHA solving
- Return credentials to caller
- Health check endpoint

**Estimated integration effort:** 1 day

---

### 2. Visa Status Checker (`src/visa_checker.py`)

**Status:** ✅ **90% Ready**

**What it does:**
- Navigate to MY APPLICATION → Stay Permit page
- Parse HTML table with visa records
- Extract: Arrival Date, Expired Date, Status, Action dropdown
- Sort by Arrival Date (find latest visa)
- Calculate days until expiration
- Return structured data

**Features:**
- Multiple date format support (DD-MM-YYYY, YYYY-MM-DD, etc.)
- Retry logic (10s, 30s, 60s delays) for data loading
- Configurable threshold (default 15 days)
- Warning messages when extension needed

**Reusability:** 🟢 Direct reuse in `scheduler` service

**What's needed:**
- Database integration (save visa status)
- Trigger notifications (call bot API)
- Cron job wrapper

**Estimated integration effort:** 0.5 days

---

### 3. Visa Extender (`src/visa_extender.py`)

**Status:** ✅ **85% Ready** (INCOMPLETE)

**What it does:**
- Check Status = "TERBIT" (issued)
- Search for "EXTEND" action in dropdown
- Click EXTEND link
- Navigate to product-selection page
- **STOPS HERE** (per old PRD requirement)

**What's missing:**
- Complete extension form filling
- Document upload (new return ticket)
- Payment flow
- Confirmation handling

**Reusability:** 🟡 Partial - needs completion

**What's needed:**
- Complete extension flow (2-3 days)
- Form automation
- Document upload
- Integration with new DB schema (extensions table)

**Estimated completion effort:** 2-3 days

---

### 4. OCR Module (`OCR/passport_ocr.py`)

**Status:** ✅ **90% Ready** 🌟 **BEST COMPONENT**

**What it does:**
```python
from OCR.passport_ocr import extract_passport_data

result = extract_passport_data("passport.pdf")
# {
#   "success": True,
#   "data": {
#     "passport_number": "123456789",
#     "full_name": "IVANOV IVAN PETROVICH",
#     "date_of_birth": "1990-03-15",
#     "expiry_date": "2030-05-20",
#     "nationality": "RUS",
#     "sex": "M"
#   },
#   "confidence": 0.94
# }
```

**Features:**
- 3 OCR engines with fallback:
  1. **EasyOCR** (PyTorch, no system deps) - PRIMARY, 90% accuracy
  2. **Surya** (modern ML OCR) - fallback
  3. **Tesseract** (classic, requires system install) - fallback
- **MRZ parsing** (Machine Readable Zone) per ICAO Doc 9303
- **PDF support** (PyMuPDF conversion)
- **Preprocessing** (OpenCV: contrast enhancement, denoising, deskew)
- **Majority voting** for result verification

**Test Results:**
- 80% success rate on 10 diverse passport samples
- Best: 90% confidence with full data extraction
- Handles: Russian, European, Asian passports

**Reusability:** 🟢 Direct reuse - PRODUCTION READY

**What's needed:**
- Async wrapper (run in thread pool for Telegram bot)
- Redis caching (cache results for 24h)
- Prometheus metrics (processing time, confidence distribution)

**Estimated integration effort:** 0.5 days

---

### 5. Telegram Bot (`telegram_bot/`)

**Status:** ✅ **85% Ready** (needs refactoring)

**What it has:**

**bot.py:**
- python-telegram-bot v21 (async)
- ConversationHandler scaffold
- /start, /status, /help commands
- Bot token configured (@iozik_killer_bot)

**handlers.py:**
- Registration flow:
  1. Email input
  2. Password input
  3. Passport upload → OCR
  4. User photo upload
  5. Return ticket upload
  6. Confirmation
- Shows OCR results to user
- Saves to database

**database.py:**
- SQLAlchemy async ORM
- User model with fields:
  - telegram_id, username
  - evisa_email, evisa_password
  - passport data (name, number, expiry, etc.)
  - file paths (passport, photo, ticket)
  - registration status

**storage.py:**
- File download from Telegram
- Local file storage management

**Issues:**
- ❌ Uses SQLite (must migrate to PostgreSQL)
- ❌ Schema doesn't match new PRD (missing visas, extensions tables)
- ❌ No API integration with evisa-api
- ❌ No batch mode
- ❌ No visa status display
- ❌ No notifications implementation

**Reusability:** 🟡 Partial - good foundation, needs significant refactor

**What's needed:**
- Migrate database.py to PostgreSQL with new schema
- Update handlers.py to new user flows (29 user stories)
- Add API client for evisa-api (HTTP client)
- Implement batch mode
- Add visa status dashboard
- Integrate scheduler for notifications

**Estimated refactor effort:** 5-7 days

---

### 6. Database (`telegram_bot/database.py`)

**Status:** ⚠️ **50% Ready** (NEEDS REPLACEMENT)

**Current:**
- SQLAlchemy async
- SQLite database
- Single User model
- No migrations (Alembic)

**Issues:**
- ❌ SQLite (not suitable for production)
- ❌ Flat schema (no relations)
- ❌ Missing tables: visas, extensions, groups, documents
- ❌ No indexes
- ❌ No encryption for passwords

**What's needed:**
- **Complete rewrite** to match PRD Section 5.4 (PostgreSQL schema)
- 7 tables: users, passport_data, visas, visa_extensions, visa_documents, group_applications, group_participants
- Alembic migrations
- Indexes on FKs and query columns
- Password encryption (Fernet)

**Estimated effort:** 2-3 days

---

## 📋 Reusability Assessment

### ✅ Ready to Reuse (0-1 day integration)

1. **OCR Module** (`OCR/passport_ocr.py`) 🌟
   - Add async wrapper: `await scan_passport_async(file_path)`
   - Redis caching
   - **Effort:** 0.5 days

2. **Auth Module** (`src/auth.py`)
   - Wrap in FastAPI endpoint: `POST /auth/login`
   - Add 2captcha integration
   - **Effort:** 1 day

3. **Visa Checker** (`src/visa_checker.py`)
   - Integrate to scheduler service
   - Database persistence
   - **Effort:** 0.5 days

**Total:** 2 days to make production-ready

---

### 🟡 Needs Refactoring (2-5 days)

4. **Visa Extender** (`src/visa_extender.py`)
   - Complete extension flow
   - Form filling + upload + payment
   - **Effort:** 2-3 days

5. **Telegram Bot** (`telegram_bot/`)
   - Update handlers to new flows
   - Migrate to PostgreSQL
   - API client integration
   - **Effort:** 5-7 days

**Total:** 7-10 days

---

### ❌ Must Replace (2-3 days)

6. **Database** (`telegram_bot/database.py`)
   - Completely new schema (PRD Section 5.4)
   - PostgreSQL + Alembic
   - 7 tables with relations
   - **Effort:** 2-3 days

---

## 🎯 Estimated Savings

**Total existing code:** ~60% of MVP functionality

**Time saved by reusing:**
- OCR: 7-10 days saved (complex, multi-engine implementation)
- Auth: 2-3 days saved
- Visa checking: 2-3 days saved
- Bot scaffold: 3-5 days saved

**Total saved:** ~14-21 days of development

**Remaining work:** ~10-15 days (database, refactoring, new features)

**MVP completion:** **2-3 weeks** (instead of 4-6 weeks from scratch)

---

## ✅ Recommendations

### Immediate Actions (Week 1)

1. **Database First**
   - Implement PostgreSQL schema (PRD Section 5.4)
   - Set up Alembic migrations
   - **Priority:** P0 (everything depends on this)

2. **OCR Integration**
   - Add async wrapper
   - Redis caching
   - **Priority:** P0 (WOW factor)

3. **Auth API Wrapper**
   - FastAPI endpoint
   - 2captcha integration
   - **Priority:** P0 (core automation)

### Week 2

4. **Telegram Bot Refactor**
   - Update handlers to new flows
   - PostgreSQL migration
   - API client

5. **Complete Visa Extender**
   - Form filling
   - Document upload
   - Payment handling

### Week 3

6. **Scheduler Service**
   - Cron jobs
   - Notifications
   - Status monitoring

### Week 4

7. **Polish & Testing**
   - Error handling
   - User feedback
   - Production deployment

---

## 🚨 Critical Gaps to Fill

### Missing from Existing Code

1. **eVisa API Service** - FastAPI wrapper for automation (NEW)
2. **Batch Mode** - Group applications (NEW)
3. **Dummy Ticket Integration** - Temporary flight bookings (NEW)
4. **Scheduler Service** - Cron jobs for notifications (NEW)
5. **Redis Integration** - Caching, sessions, queues (NEW)
6. **Docker Compose** - Multi-service orchestration (NEW)
7. **CI/CD Pipeline** - GitHub Actions (NEW)
8. **Nginx** - Reverse proxy, SSL (NEW)

**Estimated effort for gaps:** 8-10 days

---

## 📈 Final Assessment

**Existing code quality:** 🟢 **Good foundation**
- Well-structured
- Async/await throughout
- Good logging
- Functional components

**What's great:**
- ✅ OCR is production-ready (best component)
- ✅ Auth automation works
- ✅ Telegram bot scaffold is solid
- ✅ Visa checking logic complete

**What needs work:**
- ⚠️ Database schema (complete rewrite)
- ⚠️ Telegram handlers (refactor to new flows)
- ⚠️ Missing services (API, scheduler, etc.)
- ⚠️ No tests (critical gap)

**Overall:** **60% ready**, 40% new development

**Confidence:** 🟢 **High** - MVP achievable in 2-4 weeks

---

*Document created: 2026-01-24*

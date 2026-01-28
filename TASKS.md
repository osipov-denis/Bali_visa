# 🎯 Priority Task List - Visa Assistant Bot

**Date:** 2026-01-27
**Status:** Active Development
**Goal:** Make bot production-ready with quality metrics

---

## 🚨 P0 - CRITICAL (Do First - Today)

### 🔴 Task 1: Diagnose Bot Functionality Issues
**Priority:** CRITICAL | **Urgency:** IMMEDIATE | **Estimate:** 30-60 min

**Problem:** Bot is running but not working as expected according to user.

**Acceptance Criteria:**
- [ ] Test `/start` command works (welcome message shown)
- [ ] Test passport OCR flow (upload → OCR → result)
- [ ] Test visa status check (`/status` command)
- [ ] Identify which features are broken

**Quality Metrics:**
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| /start command response | <1s | TBD | ⚪ |
| OCR processing time | <20s (P95) | TBD | ⚪ |
| Error rate | <5% | TBD | ⚪ |

**Implementation:**
```bash
# 1. Check bot logs for errors
docker-compose logs telegram-bot | grep -i "error\|exception"

# 2. Test bot manually
# Send /start to @iozik_killer_bot in Telegram

# 3. Check handlers imports
cd telegram_bot
python -c "from handlers import *; print('All handlers imported OK')"

# 4. Test database connection
docker-compose exec postgres psql -U visabot -c "SELECT COUNT(*) FROM users;"
```

**Definition of Done:**
- ✅ List of broken features documented
- ✅ Root cause identified for each issue
- ✅ Created follow-up tasks for fixes

---

### 🔴 Task 2: Fix Database Connection Issues
**Priority:** CRITICAL | **Urgency:** IMMEDIATE | **Estimate:** 30-60 min

**Problem:** Bot may not connect to PostgreSQL correctly.

**Acceptance Criteria:**
- [ ] Database connection working
- [ ] All tables exist (run migrations)
- [ ] Can query users table
- [ ] Bot can read/write data

**Quality Metrics:**
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| DB connection time | <100ms | TBD | ⚪ |
| Query execution time | <50ms (avg) | TBD | ⚪ |
| Migrations applied | 100% | TBD | ⚪ |

**Implementation:**
```bash
# 1. Check if migrations ran
docker-compose exec telegram-bot alembic current

# 2. Apply migrations if needed
docker-compose exec telegram-bot alembic upgrade head

# 3. Verify tables exist
docker-compose exec postgres psql -U visabot -d visabot -c "\dt"

# 4. Test bot DB connection
# Try registering a user via /start
```

**Definition of Done:**
- ✅ All 7 tables exist
- ✅ Can create/read/update/delete users
- ✅ Bot stores data without errors

---

### 🔴 Task 3: Verify OCR Service Integration
**Priority:** CRITICAL | **Urgency:** IMMEDIATE | **Estimate:** 30-60 min

**Problem:** OCR may not be working (critical feature).

**Acceptance Criteria:**
- [ ] OCR service accessible from bot
- [ ] Redis caching working
- [ ] Test passport scan produces results
- [ ] Confidence score calculated

**Quality Metrics:**
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| OCR processing time | <20s (P95) | TBD | ⚪ |
| OCR accuracy | >85% | TBD | ⚪ |
| Redis cache hit rate | >50% | TBD | ⚪ |
| Error rate | <5% | TBD | ⚪ |

**Implementation:**
```bash
# 1. Check if OCR module exists
ls -la OCR/passport_ocr.py

# 2. Test OCR directly
cd OCR
python -c "from passport_ocr import extract_passport_data; print('OK')"

# 3. Test Redis connection
docker-compose exec redis redis-cli ping

# 4. Test full OCR flow
# Upload a passport photo via bot and check logs
```

**Definition of Done:**
- ✅ OCR processes passport photos
- ✅ Results stored in database
- ✅ Redis cache working
- ✅ Error handling works (invalid files)

---

### 🔴 Task 4: Verify eVisa API Integration
**Priority:** CRITICAL | **Urgency:** IMMEDIATE | **Estimate:** 30-60 min

**Problem:** eVisa API service may not be running or accessible.

**Acceptance Criteria:**
- [ ] eVisa API service running
- [ ] Health check endpoint responds
- [ ] Bot can call /evisa/submit
- [ ] Authentication working

**Quality Metrics:**
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| API response time | <5min (P95) | TBD | ⚪ |
| Availability | >99% | TBD | ⚪ |
| Success rate | >90% | TBD | ⚪ |

**Implementation:**
```bash
# 1. Check if eVisa API container exists
docker-compose ps | grep evisa

# 2. Check health endpoint
curl http://localhost:8000/health

# 3. Check readiness
curl http://localhost:8000/health/ready

# 4. Test from bot
# Try submitting a visa application
```

**Definition of Done:**
- ✅ eVisa API responds to health checks
- ✅ Bot can submit visa applications
- ✅ Error handling works

---

## ⚠️ P1 - HIGH (This Week)

### 🟡 Task 5: Implement Bot Health Check Endpoint
**Priority:** HIGH | **Urgency:** This Week | **Estimate:** 2-3 hours

**Problem:** No way to check if bot is healthy from outside.

**Acceptance Criteria:**
- [ ] GET /health endpoint returns bot status
- [ ] Checks: DB connection, Redis, OCR, eVisa API
- [ ] Returns JSON with status of each component
- [ ] Response time <500ms

**Quality Metrics:**
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| Endpoint response time | <500ms | TBD | ⚪ |
| Health check accuracy | 100% | TBD | ⚪ |

**TDD Approach:**
1. Write test: `test_health_endpoint_returns_all_component_statuses`
2. Implement: health check logic
3. Verify: All components checked correctly

**Definition of Done:**
- ✅ Endpoint accessible
- ✅ All dependencies checked
- ✅ Returns accurate status
- ✅ Tests pass

---

### 🟡 Task 6: Add Structured Logging
**Priority:** HIGH | **Urgency:** This Week | **Estimate:** 2-3 hours

**Problem:** Current logs are unstructured (hard to parse).

**Acceptance Criteria:**
- [ ] Logs in JSON format
- [ ] Include: user_id, request_id, timestamp, level, message
- [ ] Error logs have full context (stack trace, input)
- [ ] Log rotation configured

**Quality Metrics:**
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| Log structure | JSON | TBD | ⚪ |
| Error context | 100% | TBD | ⚪ |
| Searchable logs | Yes | TBD | ⚪ |

**Implementation:**
```python
# Use python-logging-json or structlog
import structlog

logger = structlog.get_logger()
logger.info("passport_upload_started", user_id=123, file_id="abc123")
# Output: {"event": "passport_upload_started", "user_id": 123, "file_id": "abc123", "timestamp": "..."}
```

**Definition of Done:**
- ✅ All logs structured
- ✅ Searchable (can grep/filter)
- ✅ Error logs have full context
- ✅ Log rotation working

---

### 🟡 Task 7: Implement Error Monitoring (Sentry)
**Priority:** HIGH | **Urgency:** This Week | **Estimate:** 2-3 hours

**Problem:** No visibility into production errors.

**Acceptance Criteria:**
- [ ] Sentry integrated
- [ ] All unhandled exceptions captured
- [ ] Performance monitoring enabled
- [ ] Alerts configured for critical errors

**Quality Metrics:**
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| Error capture rate | 100% | TBD | ⚪ |
| Alert response time | <5 min | TBD | ⚪ |

**Definition of Done:**
- ✅ Sentry receives errors
- ✅ Can track error trends
- ✅ Alerts configured
- ✅ Performance data collected

---

## 📊 P2 - MEDIUM (Next 2 Weeks)

### 🔵 Task 8: Write Integration Tests for Bot
**Priority:** MEDIUM | **Urgency:** Next 2 Weeks | **Estimate:** 1-2 days

**Problem:** No automated tests for bot functionality.

**Acceptance Criteria:**
- [ ] Test /start command flow
- [ ] Test passport upload and OCR
- [ ] Test visa submission
- [ ] Test batch mode
- [ ] 70%+ coverage for bot handlers

**Quality Metrics:**
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| Test coverage | >70% | TBD | ⚪ |
| Test execution time | <2 min | TBD | ⚪ |
| Flaky test rate | 0% | TBD | ⚪ |

**TDD Approach:**
```python
# tests/integration/test_bot_flow.py
async def test_start_command_flow():
    """Test complete /start flow"""
    update = MockUpdate(message=MockMessage(text="/start"))
    await start(update, context)

    # Verify welcome message sent
    assert update.message.reply_text.called
```

**Definition of Done:**
- ✅ All critical flows tested
- ✅ Tests run in CI/CD
- ✅ Coverage >70%
- ✅ All tests pass

---

### 🔵 Task 9: Performance Optimization
**Priority:** MEDIUM | **Urgency:** Next 2 Weeks | **Estimate:** 2-3 days

**Problem:** Bot may be slow (need to measure first).

**Acceptance Criteria:**
- [ ] Bot response time <1s (P95)
- [ ] OCR processing <20s (P95)
- [ ] DB queries <50ms (P95)
- [ ] No memory leaks (24h soak test)

**Quality Metrics:**
| Metric | Current | Target | Status |
|--------|---------|--------|--------|
| Bot response time | TBD | <1s | ⚪ |
| OCR P95 latency | TBD | <20s | ⚪ |
| DB query P95 | TBD | <50ms | ⚪ |
| Memory growth | TBD | 0/24h | ⚪ |

**Implementation:**
1. Add Prometheus metrics to track timings
2. Profile slow operations
3. Add database indexes
4. Optimize hot paths

**Definition of Done:**
- ✅ All metrics meet targets
- ✅ No regressions
- ✅ Load test passes (100 concurrent users)

---

### 🔵 Task 10: Security Hardening
**Priority:** MEDIUM | **Urgency:** Next 2 Weeks | **Estimate:** 2-3 days

**Problem:** Security not validated yet.

**Acceptance Criteria:**
- [ ] All secrets in environment variables (not hardcoded)
- [ ] Rate limiting implemented (100 req/min per user)
- [ ] Input validation on all user inputs
- [ ] SQL injection protection verified
- [ ] XSS prevention tested

**Quality Metrics:**
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| Secrets in code | 0 | TBD | ⚪ |
| Rate limiting | 100/min | TBD | ⚪ |
| Vulnerabilities (Trivy) | 0 critical | TBD | ⚪ |

**Definition of Done:**
- ✅ Security scan passes
- ✅ No secrets in Git
- ✅ Rate limiting active
- ✅ Input validation complete

---

## 📝 P3 - LOW (Backlog)

### ⚪ Task 11: Improve Bot Documentation
**Priority:** LOW | **Urgency:** Backlog | **Estimate:** 4 hours

**Deliverables:**
- [ ] User guide for bot commands
- [ ] API documentation (if applicable)
- [ ] Troubleshooting guide
- [ ] FAQ for common issues

**Definition of Done:**
- ✅ Documentation complete
- ✅ Screenshots included
- ✅ Examples provided

---

### ⚪ Task 12: Add Bot Analytics
**Priority:** LOW | **Urgency:** Backlog | **Estimate:** 1-2 days

**Deliverables:**
- [ ] Track: user registrations, visa submissions, success rate
- [ ] Dashboard with metrics
- [ ] Weekly reports
- [ ] Export functionality

**Definition of Done:**
- ✅ Metrics collected
- ✅ Dashboard accessible
- ✅ Reports generated

---

## 📈 Progress Tracking

### Daily Status Template

```markdown
## Date: YYYY-MM-DD

### Completed Today
- [x] Task X: Description (Quality: Y%)
  - Metric 1: Target vs Actual
  - Metric 2: Target vs Actual

### Blocked
- [ ] Task Y: Blocked by Z
  - Issue: Description
  - ETA: When unblocked

### Plan for Tomorrow
- [ ] Task A: Priority, Estimate
- [ ] Task B: Priority, Estimate

### Metrics Summary
| Metric | Target | Current | Delta |
|--------|--------|---------|-------|
| Code Coverage | 70% | XX% | ±XX% |
| Bot Uptime | 99% | XX% | ±XX% |
| Error Rate | <5% | XX% | ±XX% |
```

---

## 🎯 Quality Gates

### Before Marking Task Complete:

1. **Code Review**
   - [ ] Code reviewed (self or peer)
   - [ ] No obvious bugs
   - [ ] Follows project conventions

2. **Testing**
   - [ ] Unit tests written (TDD)
   - [ ] Integration tests pass
   - [ ] Manual testing completed

3. **Documentation**
   - [ ] Code documented (docstrings)
   - [ ] README updated (if needed)
   - [ ] Changes logged (progress.txt)

4. **Metrics**
   - [ ] Performance targets met
   - [ ] Quality thresholds passed
   - [ ] No regressions introduced

---

## 🔄 Task Status Legend

- 🔴 **P0 CRITICAL** - Do immediately, blocks deployment
- 🟡 **P1 HIGH** - This week, important for quality
- 🔵 **P2 MEDIUM** - Next 2 weeks, improvements
- ⚪ **P3 LOW** - Backlog, nice to have

**Status Indicators:**
- ⚪ Not Started
- 🟡 In Progress
- 🟢 Complete
- 🔴 Blocked
- ⚠️ Review Needed

---

**Last Updated:** 2026-01-27
**Next Review:** Daily (standup)
**Owner:** [Your Name]

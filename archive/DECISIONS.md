# Decision Log

**Project:** Bali Visa Auto-Extension Application
**Purpose:** Document key architectural and technical decisions with rationale

---

## How to Use This Document

When making important technical decisions:
1. Add new entry with date
2. Describe context (why decision needed)
3. Document the decision made
4. List alternatives considered
5. Explain rationale
6. Note consequences (trade-offs)

---

## Decision Index

1. [Choice of Playwright over Selenium](#2026-02-01-choice-of-playwright-over-selenium)
2. [Manual CAPTCHA Handling in MVP](#2026-02-01-manual-captcha-handling-in-mvp)
3. [Python as Primary Language](#2026-02-01-python-as-primary-language)
4. [No Session Persistence in MVP](#2026-02-01-no-session-persistence-in-mvp)
5. [15-Day Notification Threshold](#2026-02-01-15-day-notification-threshold)
6. [Local Execution vs Cloud Deployment](#2026-02-01-local-execution-vs-cloud-deployment)
7. [Async/Await Architecture](#2026-02-01-asyncawait-architecture)
8. [Separate Modules vs Monolithic Script](#2026-02-01-separate-modules-vs-monolithic-script)

---

## [2026-02-01] Choice of Playwright over Selenium

### Context
Need browser automation framework for interacting with Indonesia e-Visa portal. Portal requires JavaScript rendering and form interactions.

### Decision
**Use Playwright instead of Selenium**

### Alternatives Considered

| Option | Pros | Cons |
|--------|------|------|
| **Playwright** | ✅ Modern async/await support<br>✅ Auto-wait for elements<br>✅ Better DevTools integration<br>✅ Built-in retry logic<br>✅ Active development | ❌ Slightly larger dependency<br>❌ Newer (less StackOverflow answers) |
| **Selenium** | ✅ Mature ecosystem<br>✅ More examples/tutorials<br>✅ Smaller footprint | ❌ Requires explicit waits<br>❌ Slower element detection<br>❌ Less intuitive async support |
| **Requests + BeautifulSoup** | ✅ Lightweight<br>✅ Fast | ❌ Cannot handle JavaScript<br>❌ Cannot solve CAPTCHA<br>❌ Session management complex |
| **Puppeteer (Node.js)** | ✅ Google-backed<br>✅ Great Chrome DevTools integration | ❌ Requires Node.js (not Python)<br>❌ Team unfamiliar with JavaScript |

### Rationale

1. **Better async support:** Playwright is built for async/await from ground up
2. **Auto-waiting:** Automatically waits for elements to be ready (reduces flakiness)
3. **Modern selectors:** Supports text selectors, role selectors (more resilient)
4. **Cross-browser:** Can easily switch to Firefox/WebKit if needed
5. **Active development:** Regularly updated, good community support
6. **Better debugging:** Built-in tools for generating selectors, screenshots

### Consequences

**Positive:**
- More reliable tests (less flaky waits)
- Easier to debug with built-in tools
- Future-proof (active development)

**Negative:**
- Requires Chromium browser installation (~300MB)
- Team needs to learn Playwright API (but similar to Selenium)
- Slightly less mature than Selenium (fewer examples)

**Migration Path:**
If Playwright doesn't work out, Selenium is similar enough that migration would be straightforward (1-2 days work).

---

## [2026-02-01] Manual CAPTCHA Handling in MVP

### Context
Indonesia e-Visa portal uses Google reCAPTCHA v2 on login page. Automated solving is possible but adds complexity and cost.

### Decision
**Implement manual CAPTCHA solving in Phase 1 (MVP), defer automation to Phase 2**

### Alternatives Considered

| Option | Cost | Complexity | Reliability | Legal |
|--------|------|------------|-------------|-------|
| **Manual Solving** | Free | Low | High (human) | ✅ Legal |
| **2Captcha API** | $2.99/1000 | Medium | 95%+ | ⚠️ Gray area |
| **Anti-Captcha API** | $2.00/1000 | Medium | 90%+ | ⚠️ Gray area |
| **reCAPTCHA v3 bypass** | Free | High | 60% (fragile) | ❌ Violates ToS |
| **Audio CAPTCHA solving** | Free | High | 70% | ⚠️ Gray area |

### Rationale

1. **MVP Philosophy:** Focus on core functionality first
   - Manual CAPTCHA acceptable for personal use
   - Can upgrade to paid service later if needed

2. **Cost Considerations:**
   - Personal use = ~1-2 logins per day
   - Annual cost: ~$0 vs ~$2-4 with service
   - Not worth the cost in MVP

3. **Legal & Ethical:**
   - Manual solving is clearly legal
   - Automated solving violates Google ToS (low enforcement risk, but better to avoid)
   - Government portal - better to be conservative

4. **Reliability:**
   - Human solving is 100% accurate
   - API services sometimes fail (need fallback anyway)

5. **Complexity:**
   - Manual mode: ~20 lines of code (pause + wait)
   - API integration: ~100 lines + error handling + billing setup

### Implementation Strategy

**Phase 1 (MVP):**
```python
async def handle_captcha():
    """Pause and wait for manual CAPTCHA solving"""
    if await page.locator('iframe[src*="recaptcha"]').count() > 0:
        print("🤖 CAPTCHA detected!")
        print("👉 Please solve the CAPTCHA manually in the browser window")
        print("⏳ Waiting for you to complete...")

        # Wait for CAPTCHA to be solved (URL changes after successful login)
        await page.wait_for_url("**/dashboard", timeout=120000)  # 2 min timeout
        print("✅ CAPTCHA solved! Continuing...")
```

**Phase 2 (Future Automation):**
- Implement 2Captcha integration with retry logic
- Keep manual mode as fallback
- Use environment variable to toggle: `CAPTCHA_MODE=auto|manual`

### Consequences

**Positive:**
- ✅ Faster MVP delivery (saved ~1-2 days development time)
- ✅ Zero ongoing costs
- ✅ No legal/ethical concerns
- ✅ 100% reliability (human solving)

**Negative:**
- ❌ Requires user to be present during login
- ❌ Not suitable for fully automated cron jobs (Phase 3)
- ❌ Slower workflow (user waits 30-60 seconds)

**Future Upgrade Path:**
When scheduling automated checks (Phase 3), implement:
1. Try to reuse existing session (avoid re-login)
2. If re-login needed, use 2Captcha API
3. Fallback to manual mode if API fails
4. Send notification if CAPTCHA blocking automated run

**Review Date:** After Phase 1 completion, assess if manual mode is acceptable or if automation is needed sooner.

---

## [2026-02-01] Python as Primary Language

### Context
Need to choose implementation language for automation project.

### Decision
**Use Python 3.11+ as primary language**

### Alternatives Considered

| Language | Pros | Cons |
|----------|------|------|
| **Python** | ✅ Excellent library ecosystem<br>✅ Great for automation<br>✅ Easy async support<br>✅ Team expertise | ❌ Slower than compiled languages<br>❌ Packaging complexity |
| **JavaScript/TypeScript** | ✅ Native Playwright support<br>✅ Fast async<br>✅ Good for web scraping | ❌ Team less familiar<br>❌ No typing (JS) |
| **Go** | ✅ Fast compilation<br>✅ Easy deployment (single binary)<br>✅ Good concurrency | ❌ Smaller automation ecosystem<br>❌ Steeper learning curve |
| **Bash script** | ✅ Lightweight<br>✅ Easy deployment | ❌ Poor error handling<br>❌ Limited browser automation |

### Rationale

1. **Ecosystem:** Python has best automation libraries (Playwright, BeautifulSoup, etc.)
2. **Team expertise:** Developer comfortable with Python
3. **Rapid development:** Can iterate quickly with Python
4. **Future features:** Easy to add ML/AI features (if needed)
5. **Async support:** Python 3.11+ has excellent async/await

### Consequences

**Positive:**
- Fast development velocity
- Large community for troubleshooting

**Negative:**
- Need virtual environment management
- Slower execution than compiled languages (acceptable for this use case)

---

## [2026-02-01] No Session Persistence in MVP

### Context
After successful login, we could save session cookies to avoid re-login on subsequent runs.

### Decision
**Do NOT persist sessions in Phase 1 (MVP) - fresh login every run**

### Alternatives Considered

| Option | Security | Complexity | Reliability |
|--------|----------|------------|-------------|
| **No persistence** | High (no stored credentials) | Low | High (always fresh) |
| **Save cookies** | Medium (encrypted storage) | Medium | Medium (sessions expire) |
| **OAuth tokens** | High | High | High (token refresh) |

### Rationale

1. **Security:** Storing session cookies adds attack surface
2. **Simplicity:** Fresh login is simpler to implement and debug
3. **Reliability:** Don't need to handle session expiration edge cases
4. **Frequency:** MVP runs manually (1-2x per day), re-login acceptable

### Consequences

**Positive:**
- ✅ No cookie storage security concerns
- ✅ Simpler code (no expiration handling)
- ✅ Always fresh session (no stale session bugs)

**Negative:**
- ❌ Must solve CAPTCHA every run
- ❌ Slower startup (~30s for login)

**Future Consideration:**
Phase 3 (scheduled checks) may need session persistence to avoid CAPTCHA on every automated run.

---

## [2026-02-01] 15-Day Notification Threshold

### Context
Need to determine how many days before visa expiration to send notification.

### Decision
**Use 15 days as default notification threshold**

### Alternatives Considered

| Threshold | Pros | Cons |
|-----------|------|------|
| **7 days** | Only urgent notifications | Too late (processing takes time) |
| **15 days** | Good buffer for action | Balanced |
| **30 days** | Maximum notice | Too early (user may ignore) |
| **Configurable** | User choice | More complex |

### Rationale

1. **Processing time:** Visa extensions can take 5-7 days to process
2. **Buffer:** 15 days allows for weekends, holidays, portal downtime
3. **User research:** Most visa holders prefer 2-week notice
4. **Not too early:** 30 days is too far ahead (users ignore)

### Implementation

```python
EXPIRY_WARNING_DAYS = int(os.getenv('EXPIRY_WARNING_DAYS', 15))
```

### Consequences

**Positive:**
- ✅ Sufficient time to act
- ✅ Not too noisy (won't annoy users)

**Negative:**
- ❌ Some users may prefer different thresholds

**Future Enhancement:**
Make configurable per-user in Phase 3 (database settings).

---

## [2026-02-01] Local Execution vs Cloud Deployment

### Context
Decision: where should the application run in MVP?

### Decision
**Local execution (user's machine) for Phase 1 (MVP)**

### Alternatives Considered

| Deployment | Cost | Complexity | Latency |
|------------|------|------------|---------|
| **Local** | Free | Low | N/A |
| **AWS Lambda** | ~$1/month | High (serverless cold start) | High |
| **Cloud VM** | ~$5/month | Medium | Low |
| **Raspberry Pi** | ~$50 one-time | Medium (hardware setup) | Low |

### Rationale

1. **MVP Focus:** Validate functionality before investing in infrastructure
2. **Cost:** Free is best for MVP
3. **Debugging:** Easier to debug locally
4. **CAPTCHA:** Manual solving requires local browser anyway

### Consequences

**Positive:**
- ✅ Zero ongoing costs
- ✅ Easy to debug with visible browser
- ✅ No deployment complexity

**Negative:**
- ❌ Requires user's machine to be running
- ❌ Not suitable for scheduled checks (Phase 3)

**Migration Path (Phase 3):**
- Deploy to AWS Lambda with headless Playwright
- Use EventBridge for scheduling
- Use 2Captcha for automated solving

---

## [2026-02-01] Async/Await Architecture

### Context
Should the application use synchronous or asynchronous programming model?

### Decision
**Use async/await throughout the application**

### Rationale

1. **Playwright requirement:** Playwright's modern API is async-first
2. **I/O-bound:** Most operations are waiting for network (page loads)
3. **Future-proof:** Easier to add parallel notifications later
4. **Modern Python:** Python 3.11+ has excellent async support

### Implementation

```python
# All module functions are async
async def login(email, password) -> bool: ...
async def get_latest_visa() -> VisaRecord: ...
async def navigate_to_product_selection() -> bool: ...

# Main entry point
if __name__ == "__main__":
    asyncio.run(main())
```

### Consequences

**Positive:**
- ✅ Better performance (non-blocking I/O)
- ✅ Easier to add parallelism later
- ✅ Cleaner Playwright integration

**Negative:**
- ❌ All calling code must be async (contagious)
- ❌ Slightly more complex for beginners

**Learning Resources:**
- [Real Python: Async IO](https://realpython.com/async-io-python/)
- [Playwright Async Docs](https://playwright.dev/python/docs/api/class-playwright)

---

## [2026-02-01] Separate Modules vs Monolithic Script

### Context
Should we split code into separate modules or keep everything in one file?

### Decision
**Use separate modules: `auth.py`, `visa_checker.py`, `visa_extender.py`, `notifications.py`**

### Alternatives Considered

| Approach | Lines of Code | Testability | Maintainability |
|----------|---------------|-------------|-----------------|
| **Separate modules** | ~500 total | High (mock modules) | High (SRP) |
| **Monolithic** | ~500 in one file | Low (hard to mock) | Low (God object) |

### Rationale

1. **Single Responsibility Principle:** Each module has clear purpose
2. **Testability:** Easier to unit test isolated modules
3. **Future growth:** Can add features without bloating main file
4. **Team collaboration:** Multiple developers can work in parallel

### Module Structure

```
src/
├── models.py           # Data models (no dependencies)
├── auth.py             # Authentication logic
├── visa_checker.py     # Status checking logic
├── visa_extender.py    # Extension flow logic
├── notifications.py    # Notification sending (Phase 3)
└── main.py             # Orchestrator
```

### Consequences

**Positive:**
- ✅ Easy to test individual modules
- ✅ Clear separation of concerns
- ✅ Easier to onboard new developers

**Negative:**
- ❌ More files to manage
- ❌ Import management (but Python handles well)

---

## Template for Future Decisions

```markdown
## [YYYY-MM-DD] Decision Title

### Context
Why do we need to make this decision? What problem are we solving?

### Decision
What did we decide to do?

### Alternatives Considered
What other options did we evaluate?

| Option | Pros | Cons |
|--------|------|------|
| Option A | ... | ... |
| Option B | ... | ... |

### Rationale
Why did we choose this option over alternatives?

### Consequences

**Positive:**
- ✅ What benefits does this bring?

**Negative:**
- ❌ What trade-offs are we accepting?

**Future Considerations:**
When should we revisit this decision?
```

---

## Decision Review Process

### When to Add New Decisions

Add entries for:
- ✅ Technology choices (language, framework, library)
- ✅ Architecture patterns (async vs sync, module structure)
- ✅ Security decisions (credential storage, encryption)
- ✅ Trade-offs (cost vs features, speed vs reliability)
- ✅ Deferred features (why not in current phase)

Don't add entries for:
- ❌ Trivial naming choices
- ❌ Formatting preferences (use linter config)
- ❌ Bug fixes (use git commit messages)

### Review Schedule

- **After each phase:** Review decisions made during phase
- **Quarterly:** Re-evaluate major decisions (are they still valid?)
- **Before major refactor:** Check if past decisions still apply

---

*Last Updated: 2026-02-01*
*Next Review: After Phase 1 completion*

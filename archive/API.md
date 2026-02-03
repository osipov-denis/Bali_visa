# E-Visa Portal API Documentation

**Portal:** Indonesia Immigration E-Visa System
**Base URL:** https://evisa.imigrasi.go.id
**Last Updated:** 2026-02-01

---

## ⚠️ Important Notes

1. **Not a public API:** This is reverse-engineered documentation of web portal interactions
2. **Subject to change:** Portal structure can change without notice
3. **DOM selectors are fragile:** Update selectors when portal updates
4. **Rate limiting:** Unknown limits, use reasonable delays
5. **Legal compliance:** Only use with your own account and credentials

---

## Authentication Endpoints

### 1. Login Page

**URL:** `https://evisa.imigrasi.go.id/front/login`

**Method:** GET (initial page load)

**Purpose:** Display login form

**DOM Structure:**

```html
<form id="login-form" method="POST">
    <input type="email" name="email" placeholder="Email" />
    <input type="password" name="password" placeholder="Password" />
    <input type="checkbox" name="remember_me" />
    <div class="g-recaptcha" data-sitekey="..."></div>
    <button type="submit">Login</button>
</form>
```

**Selectors:**

```python
SELECTORS = {
    'email_input': 'input[name="email"]',
    'password_input': 'input[name="password"]',
    'remember_checkbox': 'input[name="remember_me"]',
    'recaptcha_iframe': 'iframe[src*="recaptcha"]',
    'login_button': 'button[type="submit"]',
    'error_message': '.alert-danger',
}
```

---

### 2. Login Submission

**URL:** `https://evisa.imigrasi.go.id/front/login` (POST)

**Method:** POST (form submission)

**Parameters:**

| Field | Type | Required | Example |
|-------|------|----------|---------|
| email | string | ✅ Yes | user@example.com |
| password | string | ✅ Yes | ••••••••••••• |
| remember_me | boolean | ❌ No | true |
| g-recaptcha-response | string | ⚠️ If CAPTCHA present | 03AGdBq2... |

**Success Response:**
- **Status:** 302 Redirect
- **Location:** `/front/dashboard` or `/front/applications`
- **Cookies:** Session cookie set

**Error Responses:**

```html
<!-- Invalid credentials -->
<div class="alert alert-danger">
    Invalid email or password
</div>

<!-- CAPTCHA not solved -->
<div class="alert alert-danger">
    Please complete the CAPTCHA challenge
</div>
```

---

### 3. reCAPTCHA Integration

**Type:** Google reCAPTCHA v2

**Site Key:** (Extract from page source)

**Detection:**
```python
async def detect_captcha(page):
    iframe_count = await page.locator('iframe[src*="recaptcha"]').count()
    return iframe_count > 0
```

**Manual Solving Strategy:**
```python
# Wait for user to solve CAPTCHA
# Monitor URL for redirect to dashboard
await page.wait_for_url('**/dashboard', timeout=120000)  # 2 min
```

---

## Application Endpoints

### 4. Dashboard

**URL:** `https://evisa.imigrasi.go.id/front/dashboard`

**Purpose:** Main landing page after login

**Navigation Menu:**

```html
<nav>
    <a href="/front/applications">MY APPLICATION</a>
    <a href="/front/applications/stay-permit">Stay Permit</a>
    <a href="/front/applications/visa-on-arrival">Visa on Arrival</a>
    <a href="/front/profile">Profile</a>
    <a href="/front/logout">Logout</a>
</nav>
```

---

### 5. Stay Permit List

**URL:** `https://evisa.imigrasi.go.id/front/applications/stay-permit`

**Method:** GET

**Purpose:** Display all visa records for logged-in user

**DOM Structure:**

```html
<table class="table table-striped">
    <thead>
        <tr>
            <th>Arrival Date</th>
            <th>Expired Date</th>
            <th>Status</th>
            <th>Visa Type</th>
            <th>Action</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>2025-12-15</td>
            <td>2026-06-15</td>
            <td><span class="badge badge-success">TERBIT</span></td>
            <td>B211A</td>
            <td>
                <select class="form-control action-dropdown">
                    <option value="">-- Select --</option>
                    <option value="view">VIEW</option>
                    <option value="extend">EXTEND</option>
                </select>
            </td>
        </tr>
    </tbody>
</table>
```

**Selectors:**

```python
SELECTORS = {
    'visa_table': 'table.table-striped',
    'table_rows': 'tbody tr',
    'arrival_date': 'td:nth-child(1)',  # First column
    'expired_date': 'td:nth-child(2)',  # Second column
    'status': 'td:nth-child(3) .badge',
    'visa_type': 'td:nth-child(4)',
    'action_dropdown': 'td:nth-child(5) select',
}
```

**Parsing Logic:**

```python
async def parse_visa_table(page):
    rows = await page.locator('tbody tr').all()
    visas = []

    for row in rows:
        arrival = await row.locator('td:nth-child(1)').inner_text()
        expired = await row.locator('td:nth-child(2)').inner_text()
        status = await row.locator('td:nth-child(3)').inner_text()

        visas.append({
            'arrival_date': parse_date(arrival),
            'expired_date': parse_date(expired),
            'status': status.strip(),
        })

    return visas
```

---

### 6. Status Values

**Possible Status Values:**

| Status | Meaning | Color | Can Extend? |
|--------|---------|-------|-------------|
| **TERBIT** | Issued / Active | 🟢 Green | ✅ Yes |
| **PENDING** | Under Review | 🟡 Yellow | ❌ No |
| **REJECTED** | Application Rejected | 🔴 Red | ❌ No |
| **EXPIRED** | Visa Expired | ⚫ Gray | ❌ No |
| **CANCELLED** | Cancelled by User | ⚫ Gray | ❌ No |

**Extension Eligibility:**
```python
def can_extend(status: str, action_dropdown_options: list[str]) -> bool:
    return status == "TERBIT" and "EXTEND" in action_dropdown_options
```

---

### 7. Extension Product Selection

**URL Pattern:**
```
https://evisa.imigrasi.go.id/front/stay-permit/product-selection/{visa_id}/{application_id}
```

**Example:**
```
https://evisa.imigrasi.go.id/front/stay-permit/product-selection/V123456/A789012
```

**Method:** GET

**Purpose:** Select extension product type

**DOM Structure:**

```html
<div class="product-selection">
    <h3>Select Extension Type</h3>
    <div class="product-card">
        <h4>B211A Extension (60 days)</h4>
        <p>Price: Rp 1,500,000</p>
        <button class="btn-select" data-product-id="EXT_B211A_60">Select</button>
    </div>
    <div class="product-card">
        <h4>B211A Extension (30 days)</h4>
        <p>Price: Rp 800,000</p>
        <button class="btn-select" data-product-id="EXT_B211A_30">Select</button>
    </div>
</div>
```

**Selectors:**

```python
SELECTORS = {
    'product_cards': '.product-card',
    'product_title': 'h4',
    'product_price': 'p',
    'select_button': '.btn-select',
}
```

**Navigation:**

```python
async def navigate_to_extension(page, visa_id, application_id):
    url = f"https://evisa.imigrasi.go.id/front/stay-permit/product-selection/{visa_id}/{application_id}"
    await page.goto(url, wait_until='networkidle')

    # Verify correct page
    assert "/product-selection/" in page.url
    await page.screenshot(path='screenshots/product_selection.png')
```

---

## Date Formats

**Observed Date Formats:**

| Location | Format | Example |
|----------|--------|---------|
| Table display | YYYY-MM-DD | 2026-06-15 |
| Form input | DD/MM/YYYY | 15/06/2026 |
| API response | ISO 8601 | 2026-06-15T00:00:00Z |

**Parsing Strategy:**

```python
from dateutil import parser

def parse_date(date_str: str) -> datetime:
    """Flexible date parsing for various formats"""
    try:
        # Try ISO format first
        return datetime.fromisoformat(date_str)
    except:
        # Fall back to dateutil parser
        return parser.parse(date_str)
```

---

## Error Codes & Messages

### HTTP Status Codes

| Code | Meaning | Action |
|------|---------|--------|
| 200 | Success | Continue |
| 302 | Redirect (after login) | Follow redirect |
| 401 | Unauthorized | Re-login required |
| 403 | Forbidden | Check permissions |
| 500 | Server Error | Retry after delay |
| 503 | Service Unavailable | Portal maintenance |

### Common Error Messages

**Login Errors:**
```html
<div class="alert alert-danger">
    Email atau password salah (Invalid email or password)
</div>
```

**Session Expired:**
```html
<div class="alert alert-warning">
    Sesi Anda telah berakhir. Silakan login kembali.
    (Your session has expired. Please login again.)
</div>
```

**No Visa Records:**
```html
<tbody>
    <tr>
        <td colspan="5" class="text-center">
            Tidak ada data (No data)
        </td>
    </tr>
</tbody>
```

---

## Rate Limiting

**Observations:**
- No explicit rate limit documented
- Use reasonable delays (2-5 seconds between requests)
- Avoid rapid-fire requests (may trigger bot detection)

**Recommended Delays:**

```python
import asyncio

# Between page navigations
await asyncio.sleep(2)

# After form submission
await asyncio.sleep(3)

# After error (before retry)
await asyncio.sleep(5)
```

---

## Session Management

### Session Cookies

**Cookie Name:** `laravel_session` (or similar)

**Duration:** ~2 hours (estimated)

**Storage:** Browser memory (not persistent in MVP)

**Expiration Detection:**

```python
async def is_session_valid(page):
    """Check if session is still valid"""
    current_url = page.url
    return "/login" not in current_url
```

### Logout

**URL:** `https://evisa.imigrasi.go.id/front/logout`

**Method:** GET

**Effect:** Destroys session, redirects to login page

---

## Network Traffic Analysis

### Typical Request Flow

```
1. GET /front/login
   ↓
2. POST /front/login (credentials + CAPTCHA)
   ↓
3. 302 Redirect → GET /front/dashboard
   ↓
4. GET /front/applications/stay-permit
   ↓
5. GET /front/stay-permit/product-selection/{visa_id}/{app_id}
```

### Headers to Include

```python
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Accept-Encoding': 'gzip, deflate, br',
    'DNT': '1',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
}
```

**Note:** Playwright sets these automatically, but shown here for reference.

---

## Maintenance Windows

**Observations:**
- Portal occasionally unavailable on Sundays (maintenance)
- Peak hours: 9 AM - 5 PM WIB (slower response times)
- Best time to run: Early morning (6-8 AM WIB) or late evening (10 PM+)

---

## Security Considerations

### HTTPS Verification

```python
# Always verify HTTPS
assert page.url.startswith('https://'), "Insecure connection detected"
```

### CSRF Tokens

**Not observed in current implementation** (no CSRF tokens in forms)

If added in future:
```python
csrf_token = await page.locator('input[name="_token"]').get_attribute('value')
```

---

## Testing Endpoints

### Test Account Requirements

- Valid Indonesian e-Visa account
- At least one visa record (for table parsing tests)
- Active visa (status = "TERBIT") for extension tests

### Mock Server (Future)

For unit tests, consider creating mock server:

```python
# tests/mock_evisa_server.py
from fastapi import FastAPI

app = FastAPI()

@app.get("/front/login")
async def login_page():
    return """<form>...</form>"""

@app.post("/front/login")
async def login_submit(email, password):
    if email == "test@example.com":
        return RedirectResponse("/front/dashboard")
    return {"error": "Invalid credentials"}
```

---

## Changelog

### 2026-02-01
- Initial documentation
- Documented login flow
- Documented stay-permit table structure
- Documented extension navigation

### Future Updates
- Document form submission endpoints (Phase 2)
- Document payment flow (Phase 2)
- Document file upload endpoints (Phase 2)

---

## Troubleshooting

**Issue:** Login fails even with correct credentials
**Solution:** Check for CAPTCHA presence, ensure manual solving timeout is sufficient

**Issue:** Table parsing returns empty list
**Solution:** Verify table selectors haven't changed, check page source

**Issue:** Extension link not clickable
**Solution:** Verify status is "TERBIT" and action dropdown has "EXTEND" option

See [TROUBLESHOOTING.md](../docs/TROUBLESHOOTING.md) for more issues.

---

*Last Updated: 2026-02-01*
*Portal Version: Unknown (no versioning visible)*

**⚠️ Disclaimer:** This documentation is based on reverse engineering and observation. The portal may change without notice. Always test changes thoroughly.

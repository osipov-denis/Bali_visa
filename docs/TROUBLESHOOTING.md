# Troubleshooting Guide

**Project:** Bali Visa Auto-Extension Application
**Last Updated:** 2026-02-01

---

## Table of Contents

1. [Installation Issues](#installation-issues)
2. [Login Problems](#login-problems)
3. [Visa Checking Issues](#visa-checking-issues)
4. [Browser Automation Issues](#browser-automation-issues)
5. [Configuration Problems](#configuration-problems)
6. [Performance Issues](#performance-issues)
7. [Common Error Messages](#common-error-messages)

---

## Installation Issues

### Issue: Playwright Installation Fails

**Symptoms:**
```bash
$ playwright install chromium
ERROR: Playwright requires Python 3.8 or higher
```

**Cause:** Python version too old

**Solution:**
```bash
# Check Python version
python --version

# Should be 3.11+
# If not, install Python 3.11 or higher
# Windows: Download from python.org
# Mac: brew install python@3.11
# Linux: sudo apt install python3.11
```

---

### Issue: Chromium Browser Won't Install

**Symptoms:**
```bash
$ playwright install chromium
ERROR: Failed to download Chromium
```

**Causes:**
- Network firewall blocking download
- Insufficient disk space
- Proxy configuration issues

**Solutions:**

**1. Check disk space:**
```bash
# Need ~300MB free
df -h  # Linux/Mac
```

**2. Use proxy (if behind firewall):**
```bash
export HTTPS_PROXY=http://proxy.company.com:8080
playwright install chromium
```

**3. Manual installation:**
```bash
# Download Chromium manually
playwright install --force chromium
```

---

### Issue: Module Import Error

**Symptoms:**
```python
ModuleNotFoundError: No module named 'playwright'
```

**Cause:** Dependencies not installed or wrong Python environment

**Solution:**
```bash
# Verify virtual environment activated
which python  # Should show venv path

# Reinstall dependencies
pip install -r requirements.txt

# Verify installation
python -c "import playwright; print('OK')"
```

---

## Login Problems

### Issue: CAPTCHA Not Appearing

**Symptoms:**
- Script waits indefinitely
- No CAPTCHA challenge visible

**Cause:** Portal not showing CAPTCHA for this session

**Solution:**
```python
# This is actually good! No CAPTCHA means faster login
# Script should proceed automatically
# If stuck, check timeout settings in config.yaml
```

**Prevention:**
- Use realistic delays between actions
- Don't run too frequently (avoid bot detection)

---

### Issue: CAPTCHA Solved But Script Doesn't Continue

**Symptoms:**
- User solves CAPTCHA manually
- Script still waiting, doesn't proceed

**Cause:** Script not detecting successful login

**Debug Steps:**

**1. Check URL after CAPTCHA:**
```python
# Add debug logging
print(f"Current URL: {page.url}")
# Should be: https://evisa.imigrasi.go.id/front/dashboard
```

**2. Increase timeout:**
```python
# In auth.py, increase wait time
await page.wait_for_url('**/dashboard', timeout=180000)  # 3 min instead of 2
```

**3. Check for error messages:**
```python
# Look for login error
error = await page.locator('.alert-danger').count()
if error > 0:
    msg = await page.locator('.alert-danger').inner_text()
    print(f"Login error: {msg}")
```

---

### Issue: "Invalid Email or Password" Despite Correct Credentials

**Symptoms:**
```
ERROR: Login failed - invalid credentials
```

**Causes:**
1. Credentials in `.env` have extra spaces
2. Wrong email/password
3. Account locked/suspended

**Solutions:**

**1. Verify credentials format:**
```bash
# Check .env file
cat config/.env

# Should NOT have quotes or spaces:
EVISA_EMAIL=user@example.com          # ✅ Correct
EVISA_EMAIL="user@example.com"        # ❌ Wrong (has quotes)
EVISA_EMAIL= user@example.com         # ❌ Wrong (space before email)
```

**2. Test login manually:**
- Open browser
- Go to https://evisa.imigrasi.go.id/front/login
- Try credentials manually
- If fails, reset password on portal

**3. Check account status:**
- Verify account not locked
- Check email for security alerts from portal

---

### Issue: Session Expires Immediately

**Symptoms:**
- Login succeeds
- Next page load requires re-login

**Cause:** Cookies not being preserved

**Debug:**
```python
# Check cookies after login
cookies = await context.cookies()
print(f"Session cookies: {len(cookies)}")
# Should have session cookie
```

**Solution:**
```python
# Ensure using persistent context
context = await browser.new_context(
    viewport={'width': 1920, 'height': 1080},
    user_agent='Mozilla/5.0...',
    locale='en-US',
)
```

---

## Visa Checking Issues

### Issue: No Visa Records Found (But Account Has Visas)

**Symptoms:**
```
WARNING: No visa records found
```

**Causes:**
1. Wrong page URL
2. Table selector changed
3. Page not fully loaded

**Debug Steps:**

**1. Verify URL:**
```python
print(f"Current URL: {page.url}")
# Should be: https://evisa.imigrasi.go.id/front/applications/stay-permit
```

**2. Take screenshot:**
```python
await page.screenshot(path='debug_visa_table.png')
# Manually check if table visible
```

**3. Check table selector:**
```python
# Try different selectors
table_count = await page.locator('table').count()
print(f"Found {table_count} tables on page")

# If > 0, selector issue. Inspect page to find correct selector
```

**4. Wait for table to load:**
```python
# Add explicit wait
await page.wait_for_selector('table tbody tr', timeout=10000)
```

---

### Issue: Wrong Visa Selected (Not Latest)

**Symptoms:**
- Script selects old visa instead of current one

**Cause:** Sorting logic incorrect

**Debug:**
```python
# Print all visas found
for i, visa in enumerate(visas):
    print(f"{i+1}. Arrival: {visa.arrival_date}, Status: {visa.status}")

# Verify sorting
visas_sorted = sorted(visas, key=lambda v: v.arrival_date, reverse=True)
print(f"Latest visa: {visas_sorted[0]}")
```

**Solution:**
```python
# Ensure reverse=True in sorting
latest_visa = max(visas, key=lambda v: v.arrival_date)
```

---

### Issue: Date Parsing Fails

**Symptoms:**
```
ValueError: time data '15/06/2026' does not match format '%Y-%m-%d'
```

**Cause:** Date format changed on portal

**Solution:**
```python
# Use flexible date parsing
from dateutil import parser

def parse_date(date_str: str) -> datetime:
    try:
        # Try common formats first
        for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y']:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        # Fallback to dateutil
        return parser.parse(date_str)
    except Exception as e:
        logger.error(f"Failed to parse date: {date_str}")
        raise
```

---

### Issue: Days Remaining Calculation Off by 1

**Symptoms:**
- Script says "14 days" but manual calculation shows 15

**Cause:** Timezone or time-of-day issue

**Solution:**
```python
# Use date-only comparison (ignore time)
from datetime import date

def calculate_days_remaining(expired_date: datetime) -> int:
    today = date.today()
    expiry = expired_date.date()  # Convert to date
    delta = expiry - today
    return delta.days
```

---

## Browser Automation Issues

### Issue: Browser Opens But Page Stays Blank

**Symptoms:**
- Chromium window opens
- Page remains blank/white
- No navigation happens

**Causes:**
1. Network connectivity issue
2. Portal blocked/down
3. Incorrect URL

**Debug:**

**1. Test URL manually:**
```bash
curl -I https://evisa.imigrasi.go.id/front/login
# Should return HTTP 200
```

**2. Check network logs:**
```python
# Enable verbose logging
await page.goto(url, wait_until='networkidle')
print(f"Final URL: {page.url}")
print(f"Status: {await page.title()}")
```

**3. Increase timeout:**
```python
await page.goto(url, timeout=60000)  # 60 seconds
```

---

### Issue: Element Not Found Despite Being Visible

**Symptoms:**
```
ERROR: Timeout waiting for element
```

**Cause:** Element in iframe or shadow DOM

**Debug:**
```python
# Check for iframes
iframe_count = await page.locator('iframe').count()
print(f"Iframes on page: {iframe_count}")

# If in iframe, need to switch context
frame = page.frame_locator('iframe[name="content"]')
element = frame.locator('input[name="email"]')
```

**Solution:**
```python
# Use more specific selector
# Instead of: input[name="email"]
# Use: form#login-form input[name="email"]

# Or use text content
await page.get_by_placeholder("Email").fill(email)
```

---

### Issue: Click Not Working (Element Not Clickable)

**Symptoms:**
```
ERROR: Element is not clickable at point (x, y)
```

**Causes:**
1. Element covered by another element (modal, overlay)
2. Element not yet visible
3. Page still loading

**Solutions:**

**1. Wait for element to be clickable:**
```python
await page.locator('button').wait_for(state='visible')
await page.locator('button').click()
```

**2. Scroll into view:**
```python
await page.locator('button').scroll_into_view_if_needed()
await page.locator('button').click()
```

**3. Force click (if safe):**
```python
await page.locator('button').click(force=True)
```

**4. Close overlays:**
```python
# Close cookie consent, popups, etc.
if await page.locator('.cookie-banner').is_visible():
    await page.locator('.cookie-banner button.close').click()
```

---

## Configuration Problems

### Issue: Environment Variables Not Loading

**Symptoms:**
```python
print(os.getenv('EVISA_EMAIL'))  # Returns None
```

**Causes:**
1. `.env` file not in correct location
2. `python-dotenv` not installed
3. `.env` not loaded in code

**Solutions:**

**1. Verify file location:**
```bash
# .env should be in config/ directory
ls -la config/.env
```

**2. Load explicitly:**
```python
from dotenv import load_dotenv
import os

# Load from specific path
load_dotenv('config/.env')

# Verify
email = os.getenv('EVISA_EMAIL')
assert email is not None, "EVISA_EMAIL not set"
```

**3. Check file format:**
```bash
# .env should have no spaces around =
EVISA_EMAIL=test@example.com  # ✅ Correct
EVISA_EMAIL = test@example.com  # ❌ May cause issues
```

---

### Issue: Config File Not Found

**Symptoms:**
```
FileNotFoundError: config/config.yaml not found
```

**Solution:**
```python
# Use absolute path
from pathlib import Path

config_path = Path(__file__).parent.parent / 'config' / 'config.yaml'
with open(config_path) as f:
    config = yaml.safe_load(f)
```

---

## Performance Issues

### Issue: Script Very Slow (Takes > 5 Minutes)

**Symptoms:**
- Each page load takes 30+ seconds
- Total runtime > 5 minutes

**Causes:**
1. Network latency
2. Portal slow during peak hours
3. Unnecessary waits

**Solutions:**

**1. Run during off-peak hours:**
- Best: 6-8 AM WIB (Indonesia time)
- Avoid: 9 AM - 5 PM WIB

**2. Optimize waits:**
```python
# Bad: Fixed delays
await asyncio.sleep(10)

# Good: Wait for specific condition
await page.wait_for_load_state('networkidle')
```

**3. Use headless mode:**
```python
# Faster without GUI
browser = await playwright.chromium.launch(headless=True)
```

---

### Issue: High Memory Usage

**Symptoms:**
- Python process using > 1 GB RAM
- System slows down

**Cause:** Browser not closing properly

**Solution:**
```python
# Always close browser in finally block
try:
    # ... automation code
finally:
    await browser.close()
```

---

## Common Error Messages

### `TimeoutError: Timeout 30000ms exceeded`

**Meaning:** Page didn't load in 30 seconds

**Fix:**
```python
# Increase timeout
await page.goto(url, timeout=60000)

# Or check network connectivity
```

---

### `Error: Browser closed`

**Meaning:** Browser crashed or closed unexpectedly

**Fix:**
```python
# Add error recovery
try:
    await page.goto(url)
except Exception as e:
    logger.error(f"Browser error: {e}")
    # Restart browser
    await browser.close()
    browser = await playwright.chromium.launch()
```

---

### `ssl.SSLError: [SSL: CERTIFICATE_VERIFY_FAILED]`

**Meaning:** SSL certificate verification failed

**Fix:**
```python
# Only if behind corporate proxy
context = await browser.new_context(
    ignore_https_errors=True  # Use with caution!
)
```

---

### `PermissionError: [Errno 13] Permission denied`

**Meaning:** No write permission for screenshots/logs

**Fix:**
```bash
# Check permissions
ls -la screenshots/

# Fix permissions
chmod 755 screenshots/
```

---

## Getting Help

### Before Asking for Help

**Collect this information:**

1. **Error message (full traceback):**
```bash
python src/main.py 2>&1 | tee error.log
```

2. **Environment details:**
```bash
python --version
pip list | grep playwright
```

3. **Screenshots:**
- Take screenshot at error point
- Include portal page HTML (if relevant)

4. **Steps to reproduce:**
- Minimal code that triggers issue
- Configuration used

### Debug Mode

**Enable verbose logging:**

```python
# In main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Playwright debug:**
```bash
# Set environment variable
export DEBUG=pw:api
python src/main.py
```

### Contact

- **Issues:** [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions:** [GitHub Discussions](https://github.com/your-repo/discussions)

---

## Preventive Measures

### Best Practices to Avoid Issues

1. **Always use virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate  # Windows
```

2. **Keep dependencies updated**
```bash
pip install --upgrade -r requirements.txt
```

3. **Test after portal updates**
- Run tests after Indonesia holidays (portal may update)
- Check if selectors still work

4. **Monitor logs**
```bash
tail -f logs/visa_checker.log
```

5. **Backup configuration**
```bash
cp config/.env config/.env.backup
```

---

*Last Updated: 2026-02-01*

**Can't find your issue?**
1. Check [ARCHITECTURE.md](../ARCHITECTURE.md) for design details
2. Review [TESTING.md](../TESTING.md) for test examples
3. Ask in GitHub Discussions

"""
eVisa portal parser for Indonesia visa applications
"""
import logging
from typing import Optional, Dict, Any
import asyncio
from datetime import datetime

from .base_parser import BaseParser
from ..services.captcha_solver import CaptchaSolver


class EVISAParser(BaseParser):
    """
    Parser for evisa.imigrasi.go.id

    Handles:
    - Login/registration
    - Visa application form filling
    - Document uploads
    - CAPTCHA solving
    - Payment navigation
    """

    BASE_URL = "https://evisa.imigrasi.go.id"
    LOGIN_URL = f"{BASE_URL}/login"
    REGISTER_URL = f"{BASE_URL}/register"
    APPLY_URL = f"{BASE_URL}/application/new"

    def __init__(self, headless: bool = True, captcha_solver: Optional[CaptchaSolver] = None):
        """
        Initialize eVISA parser

        Args:
            headless: Run browser in headless mode
            captcha_solver: CaptchaSolver instance for automatic CAPTCHA solving
        """
        super().__init__(headless=headless, timeout=60000)
        self.captcha_solver = captcha_solver or CaptchaSolver()
        self.logger = logging.getLogger(__name__)

    async def register_account(self, email: str, password: str) -> Dict[str, Any]:
        """
        Register new account on eVisa portal

        Args:
            email: Email address
            password: Password

        Returns:
            Dict with success status and message
        """
        try:
            self.logger.info(f"Registering account for {email}...")

            # Navigate to registration page
            if not await self.navigate_to(self.REGISTER_URL):
                return {"success": False, "error": "Failed to load registration page"}

            await asyncio.sleep(2)

            # Fill registration form
            if not await self.fill_input('input[name="email"]', email):
                return {"success": False, "error": "Failed to fill email"}

            if not await self.fill_input('input[name="password"]', password):
                return {"success": False, "error": "Failed to fill password"}

            if not await self.fill_input('input[name="password_confirmation"]', password):
                return {"success": False, "error": "Failed to fill password confirmation"}

            # Solve CAPTCHA
            if self.captcha_solver.is_configured():
                self.logger.info("Solving CAPTCHA...")
                captcha_solved = await self._solve_recaptcha()
                if not captcha_solved:
                    return {"success": False, "error": "Failed to solve CAPTCHA"}
            else:
                self.logger.warning("CAPTCHA solver not configured - manual solving required")
                # Wait for manual CAPTCHA solving (60 seconds)
                await asyncio.sleep(60)

            # Submit form
            if not await self.click_element('button[type="submit"]'):
                return {"success": False, "error": "Failed to click submit button"}

            # Wait for redirect or error
            await asyncio.sleep(5)

            current_url = await self.get_current_url()
            if "login" in current_url.lower() or "dashboard" in current_url.lower():
                self.logger.info("Registration successful")
                return {"success": True, "message": "Account registered successfully"}
            else:
                return {"success": False, "error": "Registration failed - unexpected redirect"}

        except Exception as e:
            self.logger.error(f"Registration error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    async def login(self, email: str, password: str) -> Dict[str, Any]:
        """
        Login to eVisa portal

        Args:
            email: Email address
            password: Password

        Returns:
            Dict with success status and message
        """
        try:
            self.logger.info(f"Logging in as {email}...")

            # Navigate to main page first
            if not await self.navigate_to(self.BASE_URL):
                return {"success": False, "error": "Failed to load main page"}

            await asyncio.sleep(2)

            # Click "Sign in" button
            sign_in_selectors = [
                'a:has-text("Sign in")',
                'button:has-text("Sign in")',
                'a:has-text("Sign In")',
                'a:has-text("Login")',
                'a[href*="login"]'
            ]

            sign_in_clicked = False
            for selector in sign_in_selectors:
                if await self.wait_for_element(selector, timeout=5000):
                    if await self.click_element(selector):
                        sign_in_clicked = True
                        break

            if not sign_in_clicked:
                return {"success": False, "error": "Sign in button not found"}

            await asyncio.sleep(3)

            # Fill login form
            if not await self.fill_input('input[name="email"]', email):
                return {"success": False, "error": "Failed to fill email"}

            if not await self.fill_input('input[name="password"]', password):
                return {"success": False, "error": "Failed to fill password"}

            # Solve CAPTCHA
            if self.captcha_solver.is_configured():
                self.logger.info("Solving CAPTCHA...")
                captcha_solved = await self._solve_recaptcha()
                if not captcha_solved:
                    return {"success": False, "error": "Failed to solve CAPTCHA"}
            else:
                self.logger.warning("CAPTCHA solver not configured - waiting for manual solve")
                # Wait for manual CAPTCHA solving
                await asyncio.sleep(60)

            # Click login button
            if not await self.click_element('button[type="submit"]'):
                return {"success": False, "error": "Failed to click login button"}

            # Wait for navigation
            await asyncio.sleep(5)

            current_url = await self.get_current_url()
            if "login" not in current_url.lower():
                self.logger.info("Login successful")
                return {"success": True, "message": "Logged in successfully"}
            else:
                return {"success": False, "error": "Login failed - still on login page"}

        except Exception as e:
            self.logger.error(f"Login error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    async def submit_application(
        self,
        passport_data: Dict[str, Any],
        email: str,
        phone: str,
        visa_type: str = "B211A",
        stay_duration: int = 60,
        passport_photo_url: str = "",
        personal_photo_url: str = "",
        ticket_url: str = ""
    ) -> Dict[str, Any]:
        """
        Submit visa application

        Args:
            passport_data: Passport information (from OCR or manual input)
            email: Applicant email
            phone: Phone number
            visa_type: Visa type code
            stay_duration: Duration of stay in days
            passport_photo_url: URL to passport photo
            personal_photo_url: URL to personal photo
            ticket_url: URL to ticket document

        Returns:
            Dict with success status, payment URL, and application ID
        """
        try:
            self.logger.info("Starting visa application submission...")

            # Register/login with provided email
            # Try to register first (will fail if account exists)
            temp_password = "TempPass123!"  # Temporary password for auto-created accounts
            register_result = await self.register_account(email, temp_password)

            if not register_result["success"]:
                # If registration fails, try to login
                self.logger.info("Registration failed, attempting login...")
                login_result = await self.login(email, temp_password)
                if not login_result["success"]:
                    return {"success": False, "error": "Failed to register or login"}

            # Navigate to application page
            if not await self.navigate_to(self.APPLY_URL):
                return {"success": False, "error": "Failed to load application page"}

            await asyncio.sleep(3)

            # Fill application form
            self.logger.info("Filling application form...")

            # Personal information
            await self._fill_passport_data(passport_data)

            # Contact information
            if await self.wait_for_element('input[name="email"]', timeout=5000):
                await self.fill_input('input[name="email"]', email)

            if phone and await self.wait_for_element('input[name="phone"]', timeout=5000):
                await self.fill_input('input[name="phone"]', phone)

            # Visa type selection
            await self._select_visa_type(visa_type, stay_duration)

            # Upload documents
            self.logger.info("Uploading documents...")
            await self._upload_documents(passport_photo_url, personal_photo_url, ticket_url)

            # Solve final CAPTCHA if present
            if self.captcha_solver.is_configured():
                await self._solve_recaptcha()

            # Submit application
            self.logger.info("Submitting application...")
            submit_button = 'button[type="submit"]'
            if not await self.click_element(submit_button):
                return {"success": False, "error": "Failed to click submit button"}

            # Wait for processing
            await asyncio.sleep(10)

            # Extract payment URL and application ID
            current_url = await self.get_current_url()

            if "payment" in current_url.lower() or "invoice" in current_url.lower():
                # Success - redirected to payment page
                self.logger.info(f"Application submitted successfully - Payment URL: {current_url}")

                # Extract application ID from page
                application_id = await self._extract_application_id()

                # Extract payment amount
                payment_amount = await self._extract_payment_amount()

                return {
                    "success": True,
                    "application_id": application_id,
                    "payment_url": current_url,
                    "payment_amount": payment_amount,
                    "message": "Application submitted successfully"
                }
            else:
                # Check for error messages
                error_msg = await self._extract_error_message()
                return {
                    "success": False,
                    "error": error_msg or "Unknown error - not redirected to payment page"
                }

        except Exception as e:
            self.logger.error(f"Application submission error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    async def _fill_passport_data(self, passport_data: Dict[str, Any]) -> None:
        """Fill passport data fields"""
        field_mapping = {
            "passport_number": 'input[name="passport_number"]',
            "surname": 'input[name="surname"]',
            "given_names": 'input[name="given_names"]',
            "nationality": 'select[name="nationality"]',
            "place_of_birth": 'input[name="place_of_birth"]'
        }

        for field, selector in field_mapping.items():
            if field in passport_data:
                value = passport_data[field]
                if await self.wait_for_element(selector, timeout=5000):
                    if field == "nationality":
                        # Select from dropdown
                        await self.page.select_option(selector, value=value)
                    else:
                        await self.fill_input(selector, str(value))

        # Fill dates
        date_fields = {
            "date_of_birth": 'input[name="date_of_birth"]',
            "date_of_issue": 'input[name="passport_issue_date"]',
            "date_of_expiry": 'input[name="passport_expiry_date"]'
        }

        for field, selector in date_fields.items():
            if field in passport_data:
                # Convert date to string format
                date_value = passport_data[field]
                if hasattr(date_value, 'strftime'):
                    date_str = date_value.strftime('%Y-%m-%d')
                else:
                    date_str = str(date_value)

                if await self.wait_for_element(selector, timeout=5000):
                    await self.fill_input(selector, date_str)

        # Sex selection
        if "sex" in passport_data:
            sex_value = passport_data["sex"]
            sex_selector = f'input[name="sex"][value="{sex_value}"]'
            if await self.wait_for_element(sex_selector, timeout=5000):
                await self.click_element(sex_selector)

    async def _select_visa_type(self, visa_type: str, stay_duration: int) -> None:
        """Select visa type and duration"""
        # Select visa type from dropdown
        if await self.wait_for_element('select[name="visa_type"]', timeout=5000):
            await self.page.select_option('select[name="visa_type"]', value=visa_type)

        # Enter stay duration
        if await self.wait_for_element('input[name="stay_duration"]', timeout=5000):
            await self.fill_input('input[name="stay_duration"]', str(stay_duration))

    async def _upload_documents(
        self,
        passport_photo_url: str,
        personal_photo_url: str,
        ticket_url: str
    ) -> None:
        """Upload required documents"""
        # Note: This is a placeholder - actual implementation depends on
        # whether we receive local file paths or URLs
        # For MVP, we'll skip document upload and handle it in future iterations
        self.logger.info("Document upload placeholder - to be implemented")
        pass

    async def _solve_recaptcha(self) -> bool:
        """Solve reCAPTCHA v2 if present"""
        try:
            # Check if reCAPTCHA iframe exists
            recaptcha_frame = await self.page.query_selector('iframe[src*="recaptcha"]')
            if not recaptcha_frame:
                self.logger.info("No reCAPTCHA found")
                return True

            # Get site key
            site_key = await self._extract_recaptcha_sitekey()
            if not site_key:
                self.logger.error("Failed to extract reCAPTCHA site key")
                return False

            # Solve using 2captcha
            current_url = await self.get_current_url()
            solution = await self.captcha_solver.solve_recaptcha(current_url, site_key)

            if not solution:
                self.logger.error("Failed to get CAPTCHA solution")
                return False

            # Inject solution
            await self.page.evaluate(f'''
                document.getElementById("g-recaptcha-response").innerHTML = "{solution}";
            ''')

            self.logger.info("reCAPTCHA solved successfully")
            return True

        except Exception as e:
            self.logger.error(f"CAPTCHA solving error: {e}")
            return False

    async def _extract_recaptcha_sitekey(self) -> Optional[str]:
        """Extract reCAPTCHA site key from page"""
        try:
            site_key = await self.page.evaluate('''
                () => {
                    const element = document.querySelector('[data-sitekey]');
                    return element ? element.getAttribute('data-sitekey') : null;
                }
            ''')
            return site_key
        except Exception:
            return None

    async def _extract_application_id(self) -> Optional[str]:
        """Extract application ID from confirmation page"""
        try:
            # Try to find application ID in various common formats
            selectors = [
                '.application-id',
                '#application-id',
                '[data-application-id]',
                'span:has-text("Application ID")',
                'p:has-text("Application No")'
            ]

            for selector in selectors:
                element = await self.page.query_selector(selector)
                if element:
                    text = await element.text_content()
                    if text:
                        return text.strip()

            # Fallback: extract from URL
            url = await self.get_current_url()
            if "/application/" in url:
                parts = url.split("/application/")
                if len(parts) > 1:
                    app_id = parts[1].split("/")[0].split("?")[0]
                    return app_id

            return None

        except Exception as e:
            self.logger.error(f"Failed to extract application ID: {e}")
            return None

    async def _extract_payment_amount(self) -> Optional[float]:
        """Extract payment amount from payment page"""
        try:
            # Look for amount in common formats
            amount_text = await self.page.evaluate('''
                () => {
                    const selectors = ['.amount', '.payment-amount', '#amount', '[data-amount]'];
                    for (const sel of selectors) {
                        const el = document.querySelector(sel);
                        if (el) return el.textContent;
                    }
                    return null;
                }
            ''')

            if amount_text:
                # Extract numeric value (remove currency symbols, commas, etc.)
                import re
                amount_str = re.sub(r'[^\d.]', '', amount_text)
                return float(amount_str) if amount_str else None

            return None

        except Exception as e:
            self.logger.error(f"Failed to extract payment amount: {e}")
            return None

    async def _extract_error_message(self) -> Optional[str]:
        """Extract error message from page if present"""
        try:
            error_selectors = [
                '.error-message',
                '.alert-danger',
                '.validation-error',
                '[role="alert"]'
            ]

            for selector in error_selectors:
                element = await self.page.query_selector(selector)
                if element:
                    text = await element.text_content()
                    if text:
                        return text.strip()

            return None

        except Exception:
            return None

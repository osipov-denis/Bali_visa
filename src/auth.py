"""
Authentication module for e-Visa portal
"""
import logging


logger = logging.getLogger(__name__)


class VisaAuthenticator:
    """Handles authentication to the e-Visa portal"""

    def __init__(self, page, config):
        """
        Initialize authenticator

        Args:
            page: Playwright page object
            config: Application configuration
        """
        self.page = page
        self.config = config
        self.logger = logging.getLogger(__name__)

    async def login(self, email, password):
        """
        Login to the e-Visa portal

        Args:
            email: User email
            password: User password

        Returns:
            bool: True if login successful
        """
        self.logger.info("Starting login process...")

        try:
            # Navigate to login page
            login_url = "https://evisa.imigrasi.go.id/front/login"
            self.logger.info(f"Navigating to {login_url}")
            await self.page.goto(login_url, wait_until="networkidle")

            # Wait for page to load
            await self.page.wait_for_load_state("domcontentloaded")

            # Fill in email
            self.logger.info("Entering email...")
            await self.page.fill('input[name="email"]', email)

            # Fill in password
            self.logger.info("Entering password...")
            await self.page.fill('input[name="password"]', password)

            # Check "Remember me" checkbox
            self.logger.info("Checking 'Remember me' checkbox...")
            remember_me_selector = 'input[type="checkbox"][name="remember"]'
            await self.page.check(remember_me_selector)

            # Wait for reCAPTCHA
            self.logger.warning("⚠️  RECAPTCHA DETECTED - Please solve it manually")
            self.logger.info("Waiting for reCAPTCHA to be solved...")

            # Wait for user to solve reCAPTCHA (wait for the token to appear)
            # reCAPTCHA typically injects a textarea with the token
            try:
                await self.page.wait_for_selector('textarea[name="g-recaptcha-response"]', timeout=120000)
                # Additional wait to ensure reCAPTCHA is fully processed
                await self.page.wait_for_timeout(2000)
                self.logger.info("reCAPTCHA appears to be solved")
            except Exception as e:
                self.logger.error(f"reCAPTCHA timeout or error: {e}")
                return False

            # Click login button
            self.logger.info("Clicking login button...")
            login_button_selector = 'button[type="submit"]'
            await self.page.click(login_button_selector)

            # Wait for navigation after login
            await self.page.wait_for_load_state("networkidle", timeout=30000)

            # Check if login was successful by verifying URL change or presence of user dashboard
            current_url = self.page.url
            self.logger.info(f"Current URL after login: {current_url}")

            # If we're no longer on the login page, consider it successful
            if "login" not in current_url:
                self.logger.info("✅ Login successful!")
                return True
            else:
                self.logger.error("❌ Login failed - still on login page")
                return False

        except Exception as e:
            self.logger.error(f"Login error: {e}")
            return False

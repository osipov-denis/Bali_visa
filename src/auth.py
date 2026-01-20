"""
Authentication module for e-Visa portal
"""
import logging
import sys


logger = logging.getLogger(__name__)


class VisaAuthenticator:
    """Handles authentication to the e-Visa portal"""

    def __init__(self, page, config):
        self.page = page
        self.config = config
        self.logger = logging.getLogger(__name__)

    async def login(self, email, password):
        self.logger.info("Starting login process...")

        try:
            # Step 1: Navigate to main page first
            main_url = "https://evisa.imigrasi.go.id/"
            self.logger.info(f"Navigating to main page: {main_url}")
            await self.page.goto(main_url, wait_until="domcontentloaded", timeout=60000)
            await self.page.wait_for_timeout(3000)

            # Step 2: Find and click "Sign in" button
            self.logger.info("Looking for 'Sign in' button...")
            sign_in_selectors = [
                'a:has-text("Sign in")',
                'button:has-text("Sign in")',
                'a:has-text("Sign In")',
                'a:has-text("Login")',
                'a[href*="login"]',
            ]
            
            sign_in_clicked = False
            for selector in sign_in_selectors:
                try:
                    sign_in_btn = await self.page.wait_for_selector(selector, timeout=5000)
                    if sign_in_btn:
                        self.logger.info(f"Found Sign in button: {selector}")
                        await sign_in_btn.click()
                        sign_in_clicked = True
                        break
                except:
                    continue
            
            if not sign_in_clicked:
                self.logger.error("ERROR: Could not find 'Sign in' button on main page")
                return False

            # Wait for login page to load
            self.logger.info("Waiting for login page to load...")
            await self.page.wait_for_timeout(5000)

            # Step 3: Verify login form exists
            current_url = self.page.url
            self.logger.info(f"Current URL: {current_url}")

            # Find email field
            email_field = None
            for selector in ['input[name="email"]', 'input[type="email"]', 'input[placeholder*="email" i]']:
                try:
                    email_field = await self.page.wait_for_selector(selector, timeout=5000)
                    if email_field:
                        self.logger.info(f"Found email field: {selector}")
                        break
                except:
                    continue
            
            if not email_field:
                self.logger.error("ERROR: Login form not found - email field missing")
                return False

            # Find password field
            password_field = None
            for selector in ['input[name="password"]', 'input[type="password"]']:
                try:
                    password_field = await self.page.wait_for_selector(selector, timeout=5000)
                    if password_field:
                        self.logger.info(f"Found password field: {selector}")
                        break
                except:
                    continue
            
            if not password_field:
                self.logger.error("ERROR: Login form not found - password field missing")
                return False

            self.logger.info("Login form verified!")

            # Step 4: Fill in the form
            self.logger.info("Entering email...")
            await email_field.fill(email)

            self.logger.info("Entering password...")
            await password_field.fill(password)

            # Check "Remember me" checkbox
            try:
                checkbox = await self.page.wait_for_selector('input[type="checkbox"]', timeout=3000)
                if checkbox:
                    await checkbox.check()
                    self.logger.info("Remember me checkbox checked")
            except:
                pass

            # Step 5: Wait for user to solve CAPTCHA and click Login
            self.logger.warning("=" * 60)
            self.logger.warning("CAPTCHA DETECTED!")
            self.logger.warning("Please solve the captcha AND click the LOGIN button manually")
            self.logger.warning("Waiting up to 3 minutes for successful login...")
            self.logger.warning("=" * 60)

            # Wait for URL to change (indicating successful login)
            # This is more reliable than waiting for captcha textarea
            login_page_url = self.page.url
            
            try:
                # Poll for URL change every 2 seconds for up to 3 minutes
                max_wait = 180  # 3 minutes
                waited = 0
                while waited < max_wait:
                    await self.page.wait_for_timeout(2000)
                    waited += 2
                    current = self.page.url
                    
                    # Check if we left the login page
                    if "login" not in current.lower():
                        self.logger.info(f"URL changed to: {current}")
                        self.logger.info("=" * 60)
                        self.logger.info("LOGIN SUCCESSFUL!")
                        self.logger.info("=" * 60)
                        return True
                    
                    # Show progress every 30 seconds
                    if waited % 30 == 0:
                        self.logger.info(f"Still waiting... ({waited}s / {max_wait}s)")

                self.logger.error("Timeout waiting for login - URL did not change")
                return False

            except Exception as e:
                self.logger.error(f"Error during login wait: {e}")
                return False

        except Exception as e:
            self.logger.error(f"Login error: {e}")
            return False

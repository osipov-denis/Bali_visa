"""
Base parser class for web automation
"""
import logging
from typing import Optional, Dict, Any
from playwright.async_api import async_playwright, Browser, BrowserContext, Page, Playwright
import asyncio


class BaseParser:
    """
    Base class for web parsers using Playwright

    Provides common functionality:
    - Browser lifecycle management
    - Page navigation with retries
    - Screenshot capture
    - Error handling
    """

    def __init__(
        self,
        headless: bool = True,
        user_agent: Optional[str] = None,
        proxy: Optional[str] = None,
        timeout: int = 60000
    ):
        """
        Initialize base parser

        Args:
            headless: Run browser in headless mode
            user_agent: Custom user agent string
            proxy: Proxy server URL (format: http://host:port)
            timeout: Default timeout in milliseconds
        """
        self.headless = headless
        self.user_agent = user_agent
        self.proxy = proxy
        self.timeout = timeout

        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None

        self.logger = logging.getLogger(self.__class__.__name__)

    async def initialize(self) -> None:
        """
        Initialize browser and create new page

        Raises:
            Exception: If browser initialization fails
        """
        try:
            self.logger.info("Initializing browser...")

            # Start Playwright
            self.playwright = await async_playwright().start()

            # Launch browser
            launch_options = {
                "headless": self.headless,
                "args": [
                    "--disable-blink-features=AutomationControlled",
                    "--disable-dev-shm-usage",
                    "--no-sandbox"
                ]
            }

            if self.proxy:
                launch_options["proxy"] = {"server": self.proxy}

            self.browser = await self.playwright.chromium.launch(**launch_options)

            # Create context
            context_options = {
                "viewport": {"width": 1920, "height": 1080},
                "locale": "en-US",
                "timezone_id": "Asia/Jakarta"
            }

            if self.user_agent:
                context_options["user_agent"] = self.user_agent

            self.context = await self.browser.new_context(**context_options)

            # Create page
            self.page = await self.context.new_page()
            self.page.set_default_timeout(self.timeout)

            self.logger.info("Browser initialized successfully")

        except Exception as e:
            self.logger.error(f"Failed to initialize browser: {e}")
            await self.cleanup()
            raise

    async def cleanup(self) -> None:
        """
        Clean up browser resources
        """
        try:
            if self.page:
                await self.page.close()
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()

            self.logger.info("Browser cleanup completed")

        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")

    async def navigate_to(self, url: str, wait_until: str = "domcontentloaded") -> bool:
        """
        Navigate to URL with retry logic

        Args:
            url: Target URL
            wait_until: When to consider navigation complete
                       ("load", "domcontentloaded", "networkidle")

        Returns:
            True if navigation successful, False otherwise
        """
        if not self.page:
            self.logger.error("Page not initialized")
            return False

        max_retries = 3
        for attempt in range(1, max_retries + 1):
            try:
                self.logger.info(f"Navigating to {url} (attempt {attempt}/{max_retries})...")
                await self.page.goto(url, wait_until=wait_until, timeout=self.timeout)
                self.logger.info(f"Successfully navigated to {url}")
                return True

            except Exception as e:
                self.logger.warning(f"Navigation attempt {attempt} failed: {e}")
                if attempt == max_retries:
                    self.logger.error(f"Failed to navigate to {url} after {max_retries} attempts")
                    return False
                await asyncio.sleep(2)

        return False

    async def take_screenshot(self, path: str, full_page: bool = False) -> bool:
        """
        Take screenshot of current page

        Args:
            path: Path to save screenshot
            full_page: Capture full scrollable page

        Returns:
            True if successful, False otherwise
        """
        if not self.page:
            self.logger.error("Page not initialized")
            return False

        try:
            await self.page.screenshot(path=path, full_page=full_page)
            self.logger.info(f"Screenshot saved to {path}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to take screenshot: {e}")
            return False

    async def wait_for_element(
        self,
        selector: str,
        timeout: Optional[int] = None,
        state: str = "visible"
    ) -> bool:
        """
        Wait for element to appear

        Args:
            selector: CSS selector
            timeout: Timeout in milliseconds (uses default if not specified)
            state: Element state to wait for ("visible", "attached", "hidden")

        Returns:
            True if element found, False otherwise
        """
        if not self.page:
            self.logger.error("Page not initialized")
            return False

        try:
            await self.page.wait_for_selector(
                selector,
                timeout=timeout or self.timeout,
                state=state
            )
            return True
        except Exception as e:
            self.logger.warning(f"Element '{selector}' not found: {e}")
            return False

    async def fill_input(self, selector: str, value: str, delay: int = 100) -> bool:
        """
        Fill input field with value

        Args:
            selector: CSS selector
            value: Value to fill
            delay: Delay between keystrokes in ms (simulates human typing)

        Returns:
            True if successful, False otherwise
        """
        if not self.page:
            self.logger.error("Page not initialized")
            return False

        try:
            await self.page.fill(selector, "")  # Clear first
            await self.page.type(selector, value, delay=delay)
            self.logger.debug(f"Filled '{selector}' with value")
            return True
        except Exception as e:
            self.logger.error(f"Failed to fill '{selector}': {e}")
            return False

    async def click_element(self, selector: str, timeout: Optional[int] = None) -> bool:
        """
        Click element

        Args:
            selector: CSS selector
            timeout: Timeout in milliseconds

        Returns:
            True if successful, False otherwise
        """
        if not self.page:
            self.logger.error("Page not initialized")
            return False

        try:
            await self.page.click(selector, timeout=timeout or self.timeout)
            self.logger.debug(f"Clicked '{selector}'")
            return True
        except Exception as e:
            self.logger.error(f"Failed to click '{selector}': {e}")
            return False

    async def get_current_url(self) -> Optional[str]:
        """
        Get current page URL

        Returns:
            Current URL or None if page not initialized
        """
        if not self.page:
            return None
        return self.page.url

    async def execute_script(self, script: str) -> Any:
        """
        Execute JavaScript in page context

        Args:
            script: JavaScript code

        Returns:
            Script result
        """
        if not self.page:
            self.logger.error("Page not initialized")
            return None

        try:
            return await self.page.evaluate(script)
        except Exception as e:
            self.logger.error(f"Failed to execute script: {e}")
            return None

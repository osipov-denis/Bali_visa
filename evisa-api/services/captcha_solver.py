"""
2captcha integration for automatic CAPTCHA solving
"""
import logging
import os
from typing import Optional
import asyncio
import aiohttp


class CaptchaSolver:
    """
    2captcha service integration for solving reCAPTCHA v2/v3

    Configuration:
        CAPTCHA_API_KEY: 2captcha API key (from environment)

    Usage:
        solver = CaptchaSolver()
        solution = await solver.solve_recaptcha(url, site_key)
    """

    API_URL = "https://2captcha.com"

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize captcha solver

        Args:
            api_key: 2captcha API key (reads from CAPTCHA_API_KEY env if not provided)
        """
        self.api_key = api_key or os.getenv("CAPTCHA_API_KEY", "")
        self.logger = logging.getLogger(__name__)

    def is_configured(self) -> bool:
        """
        Check if solver is properly configured

        Returns:
            True if API key is set, False otherwise
        """
        return bool(self.api_key)

    async def solve_recaptcha(
        self,
        page_url: str,
        site_key: str,
        version: str = "v2",
        timeout: int = 120
    ) -> Optional[str]:
        """
        Solve reCAPTCHA

        Args:
            page_url: URL of the page with CAPTCHA
            site_key: reCAPTCHA site key
            version: reCAPTCHA version ("v2" or "v3")
            timeout: Maximum time to wait for solution (seconds)

        Returns:
            CAPTCHA solution token or None if failed
        """
        if not self.is_configured():
            self.logger.error("2captcha API key not configured")
            return None

        try:
            self.logger.info(f"Solving reCAPTCHA {version} for {page_url}...")

            # Step 1: Submit CAPTCHA
            captcha_id = await self._submit_captcha(page_url, site_key, version)
            if not captcha_id:
                return None

            # Step 2: Poll for solution
            solution = await self._get_solution(captcha_id, timeout)
            if solution:
                self.logger.info("CAPTCHA solved successfully")
                return solution
            else:
                self.logger.error("Failed to get CAPTCHA solution")
                return None

        except Exception as e:
            self.logger.error(f"CAPTCHA solving error: {e}", exc_info=True)
            return None

    async def _submit_captcha(
        self,
        page_url: str,
        site_key: str,
        version: str
    ) -> Optional[str]:
        """
        Submit CAPTCHA to 2captcha

        Returns:
            Captcha ID for polling
        """
        try:
            url = f"{self.API_URL}/in.php"
            params = {
                "key": self.api_key,
                "method": "userrecaptcha",
                "googlekey": site_key,
                "pageurl": page_url,
                "json": 1
            }

            if version == "v3":
                params["version"] = "v3"
                params["action"] = "submit"
                params["min_score"] = 0.3

            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    data = await response.json()

                    if data.get("status") == 1:
                        captcha_id = data.get("request")
                        self.logger.info(f"CAPTCHA submitted, ID: {captcha_id}")
                        return captcha_id
                    else:
                        error = data.get("request", "Unknown error")
                        self.logger.error(f"CAPTCHA submission failed: {error}")
                        return None

        except Exception as e:
            self.logger.error(f"Error submitting CAPTCHA: {e}")
            return None

    async def _get_solution(self, captcha_id: str, timeout: int) -> Optional[str]:
        """
        Poll for CAPTCHA solution

        Args:
            captcha_id: CAPTCHA ID from submission
            timeout: Maximum wait time in seconds

        Returns:
            Solution token or None if timeout/error
        """
        try:
            url = f"{self.API_URL}/res.php"
            params = {
                "key": self.api_key,
                "action": "get",
                "id": captcha_id,
                "json": 1
            }

            start_time = asyncio.get_event_loop().time()
            poll_interval = 5  # seconds

            async with aiohttp.ClientSession() as session:
                while True:
                    # Check timeout
                    elapsed = asyncio.get_event_loop().time() - start_time
                    if elapsed > timeout:
                        self.logger.error(f"CAPTCHA solving timeout after {timeout}s")
                        return None

                    # Poll for result
                    async with session.get(url, params=params) as response:
                        data = await response.json()

                        if data.get("status") == 1:
                            # Solution ready
                            solution = data.get("request")
                            return solution

                        elif data.get("request") == "CAPCHA_NOT_READY":
                            # Still processing
                            self.logger.debug(f"CAPTCHA not ready, waiting {poll_interval}s...")
                            await asyncio.sleep(poll_interval)

                        else:
                            # Error
                            error = data.get("request", "Unknown error")
                            self.logger.error(f"CAPTCHA error: {error}")
                            return None

        except Exception as e:
            self.logger.error(f"Error getting CAPTCHA solution: {e}")
            return None

    async def get_balance(self) -> Optional[float]:
        """
        Get account balance

        Returns:
            Balance in USD or None if error
        """
        if not self.is_configured():
            return None

        try:
            url = f"{self.API_URL}/res.php"
            params = {
                "key": self.api_key,
                "action": "getbalance",
                "json": 1
            }

            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    data = await response.json()

                    if data.get("status") == 1:
                        balance = float(data.get("request", 0))
                        return balance
                    else:
                        return None

        except Exception as e:
            self.logger.error(f"Error getting balance: {e}")
            return None

    async def report_good(self, captcha_id: str) -> bool:
        """
        Report correct CAPTCHA solution

        Args:
            captcha_id: CAPTCHA ID

        Returns:
            True if reported successfully
        """
        return await self._report(captcha_id, "reportgood")

    async def report_bad(self, captcha_id: str) -> bool:
        """
        Report incorrect CAPTCHA solution (triggers refund)

        Args:
            captcha_id: CAPTCHA ID

        Returns:
            True if reported successfully
        """
        return await self._report(captcha_id, "reportbad")

    async def _report(self, captcha_id: str, action: str) -> bool:
        """
        Report CAPTCHA result to 2captcha

        Args:
            captcha_id: CAPTCHA ID
            action: "reportgood" or "reportbad"

        Returns:
            True if successful
        """
        if not self.is_configured():
            return False

        try:
            url = f"{self.API_URL}/res.php"
            params = {
                "key": self.api_key,
                "action": action,
                "id": captcha_id,
                "json": 1
            }

            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    data = await response.json()
                    return data.get("status") == 1

        except Exception as e:
            self.logger.error(f"Error reporting CAPTCHA: {e}")
            return False


# CLI for testing
if __name__ == "__main__":
    import sys

    async def test_solver():
        solver = CaptchaSolver()

        if not solver.is_configured():
            print("ERROR: CAPTCHA_API_KEY not set in environment")
            print("Set it with: export CAPTCHA_API_KEY=your_key_here")
            sys.exit(1)

        print("2captcha Solver Test")
        print("=" * 50)

        # Get balance
        balance = await solver.get_balance()
        if balance is not None:
            print(f"Account balance: ${balance:.2f}")
        else:
            print("Failed to get balance")

        print("\nSolver is configured and ready")
        print("To test actual solving, call solve_recaptcha() with a real URL and site key")

    asyncio.run(test_solver())

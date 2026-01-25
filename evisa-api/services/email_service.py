"""
Temporary email service integration using mail.tm
"""
import logging
import asyncio
from typing import Optional, Tuple, List, Dict, Any
import aiohttp
import random
import string


class TempEmailService:
    """
    mail.tm integration for temporary email accounts

    Provides:
    - Create temporary email account
    - Check inbox for messages
    - Delete account

    API Docs: https://docs.mail.tm/
    """

    API_URL = "https://api.mail.tm"

    def __init__(self):
        """Initialize temporary email service"""
        self.logger = logging.getLogger(__name__)
        self.token: Optional[str] = None
        self.email: Optional[str] = None

    async def check_availability(self) -> bool:
        """
        Check if mail.tm service is available

        Returns:
            True if service is up, False otherwise
        """
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.API_URL}/domains", timeout=10) as response:
                    return response.status == 200
        except Exception as e:
            self.logger.error(f"Service availability check failed: {e}")
            return False

    async def create_account(
        self,
        username: Optional[str] = None,
        password: Optional[str] = None
    ) -> Tuple[Optional[str], Optional[str]]:
        """
        Create temporary email account

        Args:
            username: Username (auto-generated if not provided)
            password: Password (auto-generated if not provided)

        Returns:
            Tuple of (email, password) or (None, None) if failed
        """
        try:
            # Get available domains
            domains = await self._get_domains()
            if not domains:
                self.logger.error("No domains available")
                return None, None

            domain = random.choice(domains)

            # Generate credentials if not provided
            if not username:
                username = self._generate_username()

            if not password:
                password = self._generate_password()

            email = f"{username}@{domain}"

            # Register account
            self.logger.info(f"Creating account: {email}")

            async with aiohttp.ClientSession() as session:
                # Step 1: Create account
                create_url = f"{self.API_URL}/accounts"
                payload = {
                    "address": email,
                    "password": password
                }

                async with session.post(create_url, json=payload) as response:
                    if response.status == 201:
                        self.logger.info(f"Account created: {email}")
                    else:
                        error_text = await response.text()
                        self.logger.error(f"Account creation failed: {error_text}")
                        return None, None

                # Step 2: Get authentication token
                token_url = f"{self.API_URL}/token"
                auth_payload = {
                    "address": email,
                    "password": password
                }

                async with session.post(token_url, json=auth_payload) as response:
                    if response.status == 200:
                        data = await response.json()
                        self.token = data.get("token")
                        self.email = email
                        self.logger.info("Authentication successful")
                        return email, password
                    else:
                        error_text = await response.text()
                        self.logger.error(f"Authentication failed: {error_text}")
                        return None, None

        except Exception as e:
            self.logger.error(f"Error creating account: {e}", exc_info=True)
            return None, None

    async def get_messages(self, wait_for_new: bool = False, timeout: int = 60) -> List[Dict[str, Any]]:
        """
        Get messages from inbox

        Args:
            wait_for_new: Wait for new message to arrive
            timeout: Maximum wait time in seconds (only if wait_for_new=True)

        Returns:
            List of messages
        """
        if not self.token:
            self.logger.error("Not authenticated")
            return []

        try:
            headers = {"Authorization": f"Bearer {self.token}"}
            messages_url = f"{self.API_URL}/messages"

            if wait_for_new:
                # Poll for new messages
                start_time = asyncio.get_event_loop().time()
                poll_interval = 5  # seconds

                while True:
                    elapsed = asyncio.get_event_loop().time() - start_time
                    if elapsed > timeout:
                        self.logger.warning(f"No new messages after {timeout}s")
                        return []

                    messages = await self._fetch_messages(headers)
                    if messages:
                        return messages

                    await asyncio.sleep(poll_interval)
            else:
                # Just fetch current messages
                return await self._fetch_messages(headers)

        except Exception as e:
            self.logger.error(f"Error getting messages: {e}")
            return []

    async def _fetch_messages(self, headers: Dict[str, str]) -> List[Dict[str, Any]]:
        """Fetch messages from API"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.API_URL}/messages", headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        messages = data.get("hydra:member", [])
                        return messages
                    else:
                        return []
        except Exception as e:
            self.logger.error(f"Error fetching messages: {e}")
            return []

    async def get_message_content(self, message_id: str) -> Optional[Dict[str, Any]]:
        """
        Get full message content

        Args:
            message_id: Message ID

        Returns:
            Message data including body
        """
        if not self.token:
            self.logger.error("Not authenticated")
            return None

        try:
            headers = {"Authorization": f"Bearer {self.token}"}
            url = f"{self.API_URL}/messages/{message_id}"

            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        return None

        except Exception as e:
            self.logger.error(f"Error getting message content: {e}")
            return None

    async def delete_account(self, account_id: str) -> bool:
        """
        Delete temporary email account

        Args:
            account_id: Account ID to delete

        Returns:
            True if deleted successfully
        """
        if not self.token:
            self.logger.error("Not authenticated")
            return False

        try:
            headers = {"Authorization": f"Bearer {self.token}"}
            url = f"{self.API_URL}/accounts/{account_id}"

            async with aiohttp.ClientSession() as session:
                async with session.delete(url, headers=headers) as response:
                    if response.status == 204:
                        self.logger.info("Account deleted")
                        return True
                    else:
                        return False

        except Exception as e:
            self.logger.error(f"Error deleting account: {e}")
            return False

    async def _get_domains(self) -> List[str]:
        """
        Get list of available domains

        Returns:
            List of domain names
        """
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.API_URL}/domains") as response:
                    if response.status == 200:
                        data = await response.json()
                        domains = [d["domain"] for d in data.get("hydra:member", [])]
                        return domains
                    else:
                        return []

        except Exception as e:
            self.logger.error(f"Error getting domains: {e}")
            return []

    def _generate_username(self, length: int = 10) -> str:
        """
        Generate random username

        Args:
            length: Username length

        Returns:
            Random username
        """
        chars = string.ascii_lowercase + string.digits
        return ''.join(random.choice(chars) for _ in range(length))

    def _generate_password(self, length: int = 16) -> str:
        """
        Generate random password

        Args:
            length: Password length

        Returns:
            Random password
        """
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        password = ''.join(random.choice(chars) for _ in range(length))
        # Ensure it has at least one of each type
        if not any(c.isupper() for c in password):
            password = password[:-1] + random.choice(string.ascii_uppercase)
        if not any(c.isdigit() for c in password):
            password = password[:-1] + random.choice(string.digits)
        return password


# CLI for testing
if __name__ == "__main__":
    async def test_service():
        service = TempEmailService()

        print("mail.tm Service Test")
        print("=" * 50)

        # Check availability
        if await service.check_availability():
            print("✓ Service is available")
        else:
            print("✗ Service is unavailable")
            return

        # Create account
        print("\nCreating temporary email account...")
        email, password = await service.create_account()

        if email:
            print(f"✓ Account created:")
            print(f"  Email: {email}")
            print(f"  Password: {password}")
            print(f"\nYou can use this email for testing")
            print(f"The account will expire after a few hours of inactivity")
        else:
            print("✗ Failed to create account")

    asyncio.run(test_service())

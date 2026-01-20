"""
Main entry point for the Bali Visa Auto-Extension Application
"""
import os
import sys
import logging
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from playwright.async_api import async_playwright
import yaml
from auth import VisaAuthenticator


def load_config():
    """Load configuration from config.yaml"""
    config_path = Path(__file__).parent.parent / "config" / "config.yaml"
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def setup_logging(config):
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, config['logging']['level']),
        format=config['logging']['format']
    )
    return logging.getLogger(__name__)


async def main():
    """Main application logic"""
    # Load environment variables
    env_path = Path(__file__).parent.parent / "config" / ".env"
    load_dotenv(env_path)

    # Load configuration
    config = load_config()
    logger = setup_logging(config)

    logger.info("=== Bali Visa Auto-Extension Application ===")
    logger.info("Environment setup completed")

    # Check for required credentials
    email = os.getenv('EVISA_EMAIL')
    password = os.getenv('EVISA_PASSWORD')

    if not email or not password:
        logger.error("Missing credentials. Please set EVISA_EMAIL and EVISA_PASSWORD in config/.env")
        sys.exit(1)

    logger.info(f"Loaded credentials for: {email}")

    # Initialize Playwright and browser
    async with async_playwright() as p:
        logger.info("Launching browser...")
        browser = await p.chromium.launch(headless=False)  # Set headless=False to see the browser
        context = await browser.new_context()
        page = await context.new_page()

        try:
            # Initialize authenticator
            authenticator = VisaAuthenticator(page, config)

            # Attempt login
            logger.info("Starting authentication process...")
            login_success = await authenticator.login(email, password)

            if login_success:
                logger.info("✅ Successfully logged in to e-Visa portal")
                logger.info("You can now proceed with visa checking and extension")
            else:
                logger.error("❌ Login failed")
                sys.exit(1)

            # Keep browser open for manual inspection
            logger.info("Browser will stay open. Press Ctrl+C to close.")
            await asyncio.sleep(3600)  # Keep open for 1 hour or until interrupted

        except KeyboardInterrupt:
            logger.info("Application interrupted by user")
        except Exception as e:
            logger.error(f"Application error: {e}")
            raise
        finally:
            await browser.close()
            logger.info("Browser closed")


if __name__ == "__main__":
    asyncio.run(main())

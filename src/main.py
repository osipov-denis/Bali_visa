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
from visa_checker import VisaChecker
from visa_extender import VisaExtender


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
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        try:
            # Step 1: Authentication
            authenticator = VisaAuthenticator(page, config)
            logger.info("Starting authentication process...")
            login_success = await authenticator.login(email, password)

            if not login_success:
                logger.error("Login failed")
                sys.exit(1)

            logger.info("Successfully logged in to e-Visa portal")

            # Step 2: Check visa status
            checker = VisaChecker(page, config)
            visa_status = await checker.check_visa_status()

            if not visa_status['success']:
                logger.error(f"Failed to check visa status: {visa_status['message']}")
                logger.info("Browser will stay open for 10 minutes for manual inspection.")
                await asyncio.sleep(600)
                return

            logger.info(f"Visa check completed: {visa_status['message']}")

            # Step 3: If extension needed, offer to extend
            if visa_status['needs_extension']:
                logger.warning("=" * 60)
                logger.warning("ACTION REQUIRED: Your visa needs to be extended!")
                logger.warning(f"Days remaining: {visa_status['days_until_expiration']}")
                logger.warning(f"Expired date: {visa_status['expired_date']}")
                logger.warning("=" * 60)
                
                # Auto-proceed with extension if record available
                if visa_status.get('latest_record'):
                    logger.info("Proceeding with visa extension...")
                    
                    extender = VisaExtender(page, config)
                    extend_result = await extender.extend_visa(visa_status['latest_record'])
                    
                    if extend_result['success']:
                        logger.info("=" * 60)
                        logger.info("VISA EXTENSION INITIATED SUCCESSFULLY!")
                        logger.info(f"Product selection page: {extend_result['product_selection_url']}")
                        logger.info("Stopping here as per PRD requirements.")
                        logger.info("=" * 60)
                    else:
                        logger.error(f"Failed to extend visa: {extend_result['message']}")
            else:
                logger.info("Your visa is still valid. No action needed.")

            # Keep browser open for inspection
            logger.info("Browser will stay open for 10 minutes. Press Ctrl+C to close.")
            await asyncio.sleep(600)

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

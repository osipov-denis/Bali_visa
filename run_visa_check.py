#!/usr/bin/env python3
"""
Standalone visa checker - runs independently from Telegram bot.

Usage:
    python run_visa_check.py                    # Use data from bot DB (last user)
    python run_visa_check.py --email EMAIL --password PASS  # Use custom credentials
    python run_visa_check.py --user TELEGRAM_ID # Use specific user from DB
"""

import sys
import os
import asyncio
import argparse
import logging

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'telegram_bot'))

from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_credentials_from_db(telegram_id: int = None):
    """Get credentials from Telegram bot database"""
    import sqlite3
    
    db_path = Path(__file__).parent / "telegram_bot" / "data" / "visa_bot.db"
    
    if not db_path.exists():
        logger.error(f"Database not found: {db_path}")
        return None, None
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    if telegram_id:
        cursor.execute(
            "SELECT evisa_email, evisa_password, passport_full_name FROM users WHERE telegram_id = ?",
            (telegram_id,)
        )
    else:
        # Get last user with credentials
        cursor.execute(
            "SELECT evisa_email, evisa_password, passport_full_name FROM users "
            "WHERE evisa_email IS NOT NULL ORDER BY updated_at DESC LIMIT 1"
        )
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        email, password, name = row
        logger.info(f"Found credentials for: {name or email}")
        return email, password
    
    return None, None


def get_credentials_from_env():
    """Get credentials from environment/.env file"""
    from dotenv import load_dotenv
    
    env_path = Path(__file__).parent / "config" / ".env"
    if env_path.exists():
        load_dotenv(env_path)
    
    email = os.getenv("EVISA_EMAIL")
    password = os.getenv("EVISA_PASSWORD")
    
    if email and password:
        logger.info(f"Using credentials from .env: {email}")
        return email, password
    
    return None, None


async def run_visa_check(email: str, password: str, headless: bool = False):
    """Run the visa check with Playwright"""
    
    try:
        from auth import VisaAuthenticator
        from visa_checker import VisaChecker
        from playwright.async_api import async_playwright
        import yaml
    except ImportError as e:
        logger.error(f"Import error: {e}")
        logger.error("Make sure you're in the Bali_visa directory and dependencies are installed")
        return False
    
    # Load config
    config_path = Path(__file__).parent / "config" / "config.yaml"
    with open(config_path) as f:
        config = yaml.safe_load(f)
    
    logger.info("=" * 60)
    logger.info("VISA STATUS CHECKER")
    logger.info("=" * 60)
    logger.info(f"Email: {email}")
    logger.info(f"Headless: {headless}")
    logger.info("=" * 60)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless)
        context = await browser.new_context()
        page = await context.new_page()
        
        try:
            # Authenticate
            authenticator = VisaAuthenticator(page, config)
            logger.info("Starting login...")
            
            login_success = await authenticator.login(email, password)
            
            if not login_success:
                logger.error("Login failed!")
                return False
            
            logger.info("Login successful!")
            
            # Check visa status
            checker = VisaChecker(page, config)
            visa_status = await checker.check_visa_status()
            
            if visa_status:
                logger.info("=" * 60)
                logger.info("VISA STATUS RESULT")
                logger.info("=" * 60)
                
                if visa_status.get('needs_extension'):
                    logger.warning(f"! {visa_status.get('message')}")
                    logger.warning(f"! Expired Date: {visa_status.get('expired_date')}")
                    logger.warning(f"! Days remaining: {visa_status.get('days_remaining')}")
                else:
                    logger.info(f"OK: {visa_status.get('message')}")
                
                logger.info("=" * 60)
                return visa_status
            else:
                logger.error("Could not check visa status")
                return False
                
        except Exception as e:
            logger.error(f"Error: {e}")
            return False
        finally:
            await browser.close()


def main():
    parser = argparse.ArgumentParser(description="Bali Visa Status Checker")
    parser.add_argument("--email", "-e", help="e-Visa email")
    parser.add_argument("--password", "-p", help="e-Visa password")
    parser.add_argument("--user", "-u", type=int, help="Telegram user ID from bot DB")
    parser.add_argument("--headless", action="store_true", help="Run browser in headless mode")
    parser.add_argument("--env", action="store_true", help="Use credentials from .env file")
    
    args = parser.parse_args()
    
    email = None
    password = None
    
    # Priority: CLI args > --user DB > --env > last DB user
    if args.email and args.password:
        email, password = args.email, args.password
        logger.info("Using credentials from command line")
    elif args.user:
        email, password = get_credentials_from_db(args.user)
        if not email:
            logger.error(f"No credentials found for user {args.user}")
            sys.exit(1)
    elif args.env:
        email, password = get_credentials_from_env()
        if not email:
            logger.error("No credentials in .env file")
            sys.exit(1)
    else:
        # Try DB first, then env
        email, password = get_credentials_from_db()
        if not email:
            email, password = get_credentials_from_env()
    
    if not email or not password:
        logger.error("No credentials found!")
        logger.error("Use one of:")
        logger.error("  --email EMAIL --password PASS")
        logger.error("  --user TELEGRAM_ID")
        logger.error("  --env (reads from config/.env)")
        logger.error("  Or register via Telegram bot first")
        sys.exit(1)
    
    print()
    print("=" * 60)
    print("BALI VISA CHECKER - Standalone Mode")
    print("=" * 60)
    print(f"Email: {email}")
    print(f"Mode: {'Headless' if args.headless else 'Visual (you can see browser)'}")
    print("=" * 60)
    print()
    print("NOTE: You may need to solve CAPTCHA manually!")
    print("      Browser will open and wait for you.")
    print()
    
    result = asyncio.run(run_visa_check(email, password, args.headless))
    
    if result:
        print()
        print("Done! Check logs above for visa status.")
    else:
        print()
        print("Failed. Check error messages above.")
        sys.exit(1)


if __name__ == "__main__":
    main()

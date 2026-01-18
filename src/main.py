"""
Main entry point for the Bali Visa Auto-Extension Application
"""
import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv
import yaml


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


def main():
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
    logger.info("Application ready")


if __name__ == "__main__":
    main()

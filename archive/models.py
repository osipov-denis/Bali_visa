"""
Data models for Bali Visa Auto-Extension Application

This module contains all data structures used throughout the application.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
import os


class CaptchaResult(Enum):
    """Result of CAPTCHA handling"""
    SOLVED = "solved"
    PENDING = "pending"
    FAILED = "failed"
    NOT_PRESENT = "not_present"


class VisaStatus(Enum):
    """Visa status values from e-Visa portal"""
    TERBIT = "TERBIT"  # Issued / Active
    PENDING = "PENDING"  # Under Review
    REJECTED = "REJECTED"  # Application Rejected
    EXPIRED = "EXPIRED"  # Visa Expired
    CANCELLED = "CANCELLED"  # Cancelled by User


@dataclass
class VisaRecord:
    """Represents a visa record from e-Visa portal

    Attributes:
        arrival_date: Date when visa holder arrived in Indonesia
        expired_date: Date when visa expires
        status: Current visa status (TERBIT, PENDING, etc.)
        visa_id: Unique visa identifier
        application_id: Unique application identifier
        visa_type: Type of visa (e.g., "B211A")
    """

    arrival_date: datetime
    expired_date: datetime
    status: str
    visa_id: str
    application_id: str
    visa_type: Optional[str] = None

    def __str__(self) -> str:
        """Human-readable string representation"""
        return (
            f"Visa {self.visa_id}: "
            f"Arrived {self.arrival_date.strftime('%Y-%m-%d')}, "
            f"Expires {self.expired_date.strftime('%Y-%m-%d')}, "
            f"Status: {self.status}"
        )

    def is_valid(self) -> bool:
        """Check if visa is currently valid

        Returns:
            True if visa expiration date is in the future
        """
        return self.expired_date > datetime.now()

    def days_until_expiry(self) -> int:
        """Calculate days until expiration

        Returns:
            Number of days until expiration (negative if already expired)
        """
        delta = self.expired_date.date() - datetime.now().date()
        return delta.days

    def is_status_terbit(self) -> bool:
        """Check if visa status is TERBIT (issued/active)

        Returns:
            True if status is TERBIT
        """
        return self.status.upper() == "TERBIT"

    def needs_extension(self, threshold_days: int = 15) -> bool:
        """Check if visa needs extension based on threshold

        Args:
            threshold_days: Number of days before expiry to trigger warning

        Returns:
            True if visa expires within threshold days
        """
        return self.days_until_expiry() <= threshold_days


@dataclass
class Config:
    """Application configuration

    Loaded from environment variables and config files.

    Attributes:
        email: E-Visa portal login email
        password: E-Visa portal login password
        check_interval_hours: Hours between automated checks
        expiry_warning_days: Days before expiry to send notification
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        headless: Run browser in headless mode (no GUI)
        timeout_seconds: Default timeout for page operations
        telegram_bot_token: Telegram bot token for notifications
        telegram_chat_id: Telegram chat ID to send notifications
        smtp_server: SMTP server for email notifications
        smtp_port: SMTP port
        smtp_email: Email address to send from
        smtp_password: SMTP password
        notification_recipient: Email address to receive notifications
    """

    # Required fields
    email: str
    password: str

    # Application settings with defaults
    check_interval_hours: int = 24
    expiry_warning_days: int = 15
    log_level: str = "INFO"
    headless: bool = False
    timeout_seconds: int = 30

    # Optional notification settings
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    smtp_server: Optional[str] = None
    smtp_port: Optional[int] = None
    smtp_email: Optional[str] = None
    smtp_password: Optional[str] = None
    notification_recipient: Optional[str] = None

    def __post_init__(self):
        """Validate configuration after initialization"""
        if not self.email:
            raise ValueError("EVISA_EMAIL is required")
        if not self.password:
            raise ValueError("EVISA_PASSWORD is required")
        if self.expiry_warning_days <= 0:
            raise ValueError("EXPIRY_WARNING_DAYS must be positive")
        if self.check_interval_hours <= 0:
            raise ValueError("CHECK_INTERVAL_HOURS must be positive")
        if self.timeout_seconds <= 0:
            raise ValueError("Timeout must be positive")
        if self.log_level not in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]:
            raise ValueError(f"Invalid log level: {self.log_level}")

    @classmethod
    def from_env(cls, env_file: str = "config/.env") -> 'Config':
        """Load configuration from environment variables

        Args:
            env_file: Path to .env file (default: config/.env)

        Returns:
            Config instance populated from environment

        Raises:
            ValueError: If required environment variables missing
        """
        from dotenv import load_dotenv

        # Load .env file
        load_dotenv(env_file)

        # Helper to get env var with default
        def get_env(key: str, default: Optional[str] = None) -> Optional[str]:
            value = os.getenv(key, default)
            return value if value else default

        # Helper to get int env var
        def get_int_env(key: str, default: int) -> int:
            value = os.getenv(key)
            return int(value) if value else default

        # Helper to get bool env var
        def get_bool_env(key: str, default: bool) -> bool:
            value = os.getenv(key)
            if value is None:
                return default
            return value.lower() in ('true', '1', 'yes', 'on')

        return cls(
            # Required
            email=get_env('EVISA_EMAIL', ''),
            password=get_env('EVISA_PASSWORD', ''),

            # Application settings
            check_interval_hours=get_int_env('CHECK_INTERVAL_HOURS', 24),
            expiry_warning_days=get_int_env('EXPIRY_WARNING_DAYS', 15),
            log_level=get_env('LOG_LEVEL', 'INFO').upper(),
            headless=get_bool_env('HEADLESS', False),
            timeout_seconds=get_int_env('TIMEOUT_SECONDS', 30),

            # Notification settings
            telegram_bot_token=get_env('TELEGRAM_BOT_TOKEN'),
            telegram_chat_id=get_env('TELEGRAM_CHAT_ID'),
            smtp_server=get_env('SMTP_SERVER'),
            smtp_port=get_int_env('SMTP_PORT', 587) if get_env('SMTP_PORT') else None,
            smtp_email=get_env('SMTP_EMAIL'),
            smtp_password=get_env('SMTP_PASSWORD'),
            notification_recipient=get_env('NOTIFICATION_RECIPIENT'),
        )

    def has_telegram_configured(self) -> bool:
        """Check if Telegram notifications are configured

        Returns:
            True if both bot token and chat ID are set
        """
        return bool(self.telegram_bot_token and self.telegram_chat_id)

    def has_email_configured(self) -> bool:
        """Check if email notifications are configured

        Returns:
            True if all email settings are set
        """
        return bool(
            self.smtp_server and
            self.smtp_port and
            self.smtp_email and
            self.smtp_password and
            self.notification_recipient
        )


@dataclass
class NotificationPreferences:
    """User notification preferences (Future - Phase 3)

    Attributes:
        telegram_enabled: Enable Telegram notifications
        email_enabled: Enable email notifications
        threshold_days: Days before expiry to notify
        quiet_hours_start: Hour to start quiet period (0-23)
        quiet_hours_end: Hour to end quiet period (0-23)
    """

    telegram_enabled: bool = True
    email_enabled: bool = True
    threshold_days: int = 15
    quiet_hours_start: Optional[int] = None
    quiet_hours_end: Optional[int] = None

    def __post_init__(self):
        """Validate preferences"""
        if self.threshold_days <= 0:
            raise ValueError("threshold_days must be positive")

        if self.quiet_hours_start is not None:
            if not (0 <= self.quiet_hours_start <= 23):
                raise ValueError("quiet_hours_start must be 0-23")

        if self.quiet_hours_end is not None:
            if not (0 <= self.quiet_hours_end <= 23):
                raise ValueError("quiet_hours_end must be 0-23")

        if not (self.telegram_enabled or self.email_enabled):
            raise ValueError("At least one notification method must be enabled")

    def is_notification_allowed(self, current_hour: int) -> bool:
        """Check if notification is allowed at current hour

        Args:
            current_hour: Current hour (0-23)

        Returns:
            True if notification allowed, False if in quiet hours
        """
        if self.quiet_hours_start is None or self.quiet_hours_end is None:
            return True

        # Handle wrap-around (e.g., 22:00 - 08:00)
        if self.quiet_hours_start < self.quiet_hours_end:
            # Simple case: 22 < 23 (22:00 - 23:00)
            return not (self.quiet_hours_start <= current_hour < self.quiet_hours_end)
        else:
            # Wrap-around case: 22 > 8 (22:00 - 08:00)
            return not (current_hour >= self.quiet_hours_start or current_hour < self.quiet_hours_end)


@dataclass
class ExtensionProduct:
    """Extension product from product-selection page (Future - Phase 2)

    Attributes:
        product_id: Unique product identifier
        name: Product name (e.g., "B211A Extension 60 days")
        duration_days: Extension duration in days
        price_idr: Price in Indonesian Rupiah
        description: Product description
    """

    product_id: str
    name: str
    duration_days: int
    price_idr: int
    description: Optional[str] = None

    def __str__(self) -> str:
        """Human-readable string representation"""
        return f"{self.name} - Rp {self.price_idr:,} ({self.duration_days} days)"

    def formatted_price(self) -> str:
        """Get formatted price string

        Returns:
            Price formatted as "Rp 1,500,000"
        """
        return f"Rp {self.price_idr:,}"


@dataclass
class CheckResult:
    """Result of visa status check

    Attributes:
        timestamp: When check was performed
        visa_found: Whether visa record was found
        visa_record: The visa record (if found)
        days_remaining: Days until expiry (if visa found)
        needs_extension: Whether extension needed
        error: Error message (if check failed)
    """

    timestamp: datetime
    visa_found: bool
    visa_record: Optional[VisaRecord] = None
    days_remaining: Optional[int] = None
    needs_extension: bool = False
    error: Optional[str] = None

    def __str__(self) -> str:
        """Human-readable string representation"""
        if self.error:
            return f"Check failed at {self.timestamp}: {self.error}"

        if not self.visa_found:
            return f"No visa found at {self.timestamp}"

        status = "[WARNING] Extension needed" if self.needs_extension else "[OK] Valid"
        return (
            f"{status} - "
            f"{self.days_remaining} days remaining "
            f"(checked {self.timestamp.strftime('%Y-%m-%d %H:%M')})"
        )


# Type aliases for clarity
VisaList = list[VisaRecord]
ProductList = list[ExtensionProduct]


# Convenience functions
def create_test_visa(
    days_until_expiry: int = 30,
    status: str = "TERBIT"
) -> VisaRecord:
    """Create a test visa record for testing

    Args:
        days_until_expiry: Days until visa expires
        status: Visa status

    Returns:
        Test VisaRecord instance
    """
    from datetime import timedelta

    now = datetime.now()
    arrival_date = now - timedelta(days=180)  # Arrived 6 months ago
    expired_date = now + timedelta(days=days_until_expiry)

    return VisaRecord(
        arrival_date=arrival_date,
        expired_date=expired_date,
        status=status,
        visa_id=f"V{now.strftime('%Y%m%d')}",
        application_id=f"A{now.strftime('%Y%m%d')}",
        visa_type="B211A"
    )


if __name__ == "__main__":
    # Example usage and testing
    print("=== Data Models Demo ===\n")

    # 1. Create test visa
    visa = create_test_visa(days_until_expiry=10, status="TERBIT")
    print(f"Test Visa: {visa}")
    print(f"Valid: {visa.is_valid()}")
    print(f"Days until expiry: {visa.days_until_expiry()}")
    print(f"Needs extension: {visa.needs_extension(threshold_days=15)}")
    print()

    # 2. Load config from environment
    try:
        config = Config.from_env()
        print(f"Config loaded: {config.email}")
        print(f"Telegram configured: {config.has_telegram_configured()}")
        print(f"Email configured: {config.has_email_configured()}")
    except ValueError as e:
        print(f"Config error: {e}")
        print("(This is expected if .env not configured)")
    print()

    # 3. Check result
    check = CheckResult(
        timestamp=datetime.now(),
        visa_found=True,
        visa_record=visa,
        days_remaining=visa.days_until_expiry(),
        needs_extension=visa.needs_extension()
    )
    print(f"Check result: {check}")

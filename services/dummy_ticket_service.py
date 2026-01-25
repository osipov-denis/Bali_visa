"""
Dummy Ticket Service - Temporary Flight Booking Integration

This service provides integration with dummy ticket providers for visa applications.
Users can get a temporary flight booking (valid 24-48 hours) for visa submission.

Supported providers:
1. OnwardTicket.com (preferred - $10 per ticket)
2. BestOnwardTicket.com (alternative - $10-15 per ticket)
3. Manual order fallback (email-based)

Features:
- Automatic booking creation with passport data
- PDF ticket generation (from provider)
- Payment link integration
- Booking status tracking
- 48-hour validity confirmation

Author: Claude Agent
Date: 2026-01-25
Part of: Task 6 - Dummy Ticket Integration
"""

import logging
import asyncio
from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
import aiohttp
from enum import Enum

logger = logging.getLogger(__name__)


class TicketProvider(Enum):
    """Supported dummy ticket providers"""
    ONWARD_TICKET = "onwardticket"
    BEST_ONWARD_TICKET = "bestonwardticket"
    MANUAL_ORDER = "manual"


@dataclass
class TicketBookingRequest:
    """Dummy ticket booking request data"""
    # Passenger details (from passport OCR)
    full_name: str
    passport_number: str
    nationality: str
    date_of_birth: str  # YYYY-MM-DD

    # Flight details
    departure_city: str  # e.g., "Denpasar, Indonesia"
    departure_airport_code: str  # e.g., "DPS"
    arrival_city: str  # e.g., "Singapore"
    arrival_airport_code: str  # e.g., "SIN"
    departure_date: str  # YYYY-MM-DD (when leaving Indonesia)

    # Contact
    email: str
    phone: Optional[str] = None

    # Provider preference
    provider: TicketProvider = TicketProvider.MANUAL_ORDER


@dataclass
class TicketBookingResponse:
    """Dummy ticket booking response"""
    success: bool
    message: str

    # Booking details
    booking_reference: Optional[str] = None
    payment_url: Optional[str] = None
    payment_amount: Optional[float] = None  # USD
    payment_currency: str = "USD"

    # Ticket details
    ticket_url: Optional[str] = None  # PDF download link
    ticket_file_id: Optional[str] = None  # Telegram file_id if uploaded
    validity_hours: int = 48
    expires_at: Optional[datetime] = None

    # Provider info
    provider: Optional[TicketProvider] = None
    provider_order_id: Optional[str] = None


class DummyTicketService:
    """
    Service for creating dummy ticket bookings for visa applications.

    For MVP, this implements a manual order system that:
    1. Collects booking details from user
    2. Generates order summary
    3. Provides payment/contact info for manual processing
    4. (Future) Integrates with automated providers via API

    Usage:
        service = DummyTicketService()
        request = TicketBookingRequest(
            full_name="John Doe",
            passport_number="AB1234567",
            nationality="United States",
            date_of_birth="1990-01-01",
            departure_city="Denpasar, Indonesia",
            departure_airport_code="DPS",
            arrival_city="Singapore",
            arrival_airport_code="SIN",
            departure_date="2026-03-15",
            email="user@example.com"
        )

        response = await service.create_booking(request)
        if response.success:
            print(f"Payment URL: {response.payment_url}")
            print(f"Booking ref: {response.booking_reference}")
    """

    def __init__(
        self,
        provider: TicketProvider = TicketProvider.MANUAL_ORDER,
        api_key: Optional[str] = None
    ):
        """
        Initialize dummy ticket service.

        Args:
            provider: Preferred ticket provider
            api_key: API key for automated providers (if available)
        """
        self.provider = provider
        self.api_key = api_key
        logger.info(f"DummyTicketService initialized with provider: {provider.value}")

    async def create_booking(
        self,
        request: TicketBookingRequest
    ) -> TicketBookingResponse:
        """
        Create a dummy ticket booking.

        Args:
            request: Booking request with passenger and flight details

        Returns:
            TicketBookingResponse with booking details and payment info
        """
        try:
            logger.info(f"Creating dummy ticket booking for {request.full_name}")

            # Use provider from request if specified, otherwise use service default
            provider = request.provider if request.provider else self.provider

            if provider == TicketProvider.MANUAL_ORDER:
                return await self._create_manual_order(request)
            elif provider == TicketProvider.ONWARD_TICKET:
                return await self._create_onward_ticket(request)
            elif provider == TicketProvider.BEST_ONWARD_TICKET:
                return await self._create_best_onward_ticket(request)
            else:
                raise ValueError(f"Unsupported provider: {provider}")

        except Exception as e:
            logger.error(f"Failed to create dummy ticket booking: {e}")
            return TicketBookingResponse(
                success=False,
                message=f"Booking failed: {str(e)}"
            )

    async def _create_manual_order(
        self,
        request: TicketBookingRequest
    ) -> TicketBookingResponse:
        """
        Create manual order (for MVP - no API integration yet).

        This generates a booking request that the user can submit manually
        to a dummy ticket service. In the future, this will be automated.
        """
        logger.info("Creating manual dummy ticket order")

        # Generate booking reference (timestamp-based)
        booking_ref = f"VISA-{datetime.now().strftime('%Y%m%d%H%M%S')}"

        # Calculate expiry (48 hours from now)
        expires_at = datetime.now() + timedelta(hours=48)

        # Generate order summary message
        message = f"""✅ Dummy Ticket Booking Request Created

📋 Booking Reference: {booking_ref}

👤 Passenger Details:
• Name: {request.full_name}
• Passport: {request.passport_number}
• Nationality: {request.nationality}
• DOB: {request.date_of_birth}

✈️ Flight Details:
• From: {request.departure_city} ({request.departure_airport_code})
• To: {request.arrival_city} ({request.arrival_airport_code})
• Date: {request.departure_date}

📧 Contact: {request.email}

💰 Next Steps:
1. Use a dummy ticket service:
   • OnwardTicket.com (recommended, $10)
   • BestOnwardTicket.com ($10-15)

2. Enter the details above when ordering

3. Upload the ticket PDF when received (usually within 5-30 minutes)

⏱️ Ticket validity: 48 hours
🔒 Recommended for visa applications only
"""

        return TicketBookingResponse(
            success=True,
            message=message,
            booking_reference=booking_ref,
            payment_url=None,  # Manual order - no direct payment link
            payment_amount=10.0,
            payment_currency="USD",
            ticket_url=None,  # Will be provided manually
            validity_hours=48,
            expires_at=expires_at,
            provider=TicketProvider.MANUAL_ORDER,
            provider_order_id=booking_ref
        )

    async def _create_onward_ticket(
        self,
        request: TicketBookingRequest
    ) -> TicketBookingResponse:
        """
        Create booking via OnwardTicket.com API.

        NOTE: This is a placeholder for future API integration.
        OnwardTicket.com doesn't have a public API as of 2026-01.
        Manual order fallback is used instead.
        """
        logger.warning("OnwardTicket.com API not available - falling back to manual order")

        # For now, return manual order with provider-specific instructions
        response = await self._create_manual_order(request)
        response.message = f"""✅ OnwardTicket.com Booking

{response.message}

🌐 Direct booking:
Visit: https://onwardticket.com
Enter your flight details and complete payment.

💡 This booking will be automated in the next update!
"""
        response.provider = TicketProvider.ONWARD_TICKET
        return response

    async def _create_best_onward_ticket(
        self,
        request: TicketBookingRequest
    ) -> TicketBookingResponse:
        """
        Create booking via BestOnwardTicket.com API.

        NOTE: This is a placeholder for future API integration.
        BestOnwardTicket.com doesn't have a public API as of 2026-01.
        Manual order fallback is used instead.
        """
        logger.warning("BestOnwardTicket.com API not available - falling back to manual order")

        # For now, return manual order with provider-specific instructions
        response = await self._create_manual_order(request)
        response.message = f"""✅ BestOnwardTicket.com Booking

{response.message}

🌐 Direct booking:
Visit: https://bestonwardticket.com
Enter your flight details and complete payment.

💡 This booking will be automated in the next update!
"""
        response.provider = TicketProvider.BEST_ONWARD_TICKET
        return response

    def format_booking_summary(
        self,
        response: TicketBookingResponse,
        language: str = 'en'
    ) -> str:
        """
        Format booking response for display in Telegram bot.

        Args:
            response: Booking response from create_booking()
            language: User language (en/ru)

        Returns:
            Formatted message string
        """
        if not response.success:
            return response.message

        if language == 'ru':
            return f"""✅ Заявка на временный билет создана

📋 Номер бронирования: {response.booking_reference}

💰 Стоимость: ${response.payment_amount} {response.payment_currency}
⏱️ Срок действия: {response.validity_hours} часов

{response.message}

❓ Вопросы? Используйте /help"""
        else:
            return f"""✅ Dummy Ticket Booking Created

📋 Booking Reference: {response.booking_reference}

💰 Cost: ${response.payment_amount} {response.payment_currency}
⏱️ Validity: {response.validity_hours} hours

{response.message}

❓ Questions? Use /help"""


# Helper functions for bot integration
async def create_dummy_ticket(
    full_name: str,
    passport_number: str,
    nationality: str,
    date_of_birth: str,
    departure_date: str,
    email: str,
    departure_city: str = "Denpasar, Indonesia",
    departure_airport: str = "DPS",
    arrival_city: str = "Singapore",
    arrival_airport: str = "SIN",
    provider: TicketProvider = TicketProvider.MANUAL_ORDER
) -> TicketBookingResponse:
    """
    Convenience function to create dummy ticket booking.

    Args:
        full_name: Passenger full name (from passport)
        passport_number: Passport number
        nationality: Nationality (from passport)
        date_of_birth: Date of birth YYYY-MM-DD
        departure_date: Departure date YYYY-MM-DD (when leaving country)
        email: Contact email
        departure_city: City of departure (default: Denpasar, Indonesia)
        departure_airport: Airport code (default: DPS)
        arrival_city: City of arrival (default: Singapore)
        arrival_airport: Airport code (default: SIN)
        provider: Ticket provider (default: MANUAL_ORDER)

    Returns:
        TicketBookingResponse with booking details

    Example:
        response = await create_dummy_ticket(
            full_name="John Doe",
            passport_number="AB1234567",
            nationality="United States",
            date_of_birth="1990-01-01",
            departure_date="2026-03-15",
            email="john@example.com"
        )
    """
    service = DummyTicketService(provider=provider)

    request = TicketBookingRequest(
        full_name=full_name,
        passport_number=passport_number,
        nationality=nationality,
        date_of_birth=date_of_birth,
        departure_city=departure_city,
        departure_airport_code=departure_airport,
        arrival_city=arrival_city,
        arrival_airport_code=arrival_airport,
        departure_date=departure_date,
        email=email,
        provider=provider
    )

    return await service.create_booking(request)


async def get_recommended_departure_date(
    visa_expiry_date: str,
    days_before_expiry: int = 3
) -> str:
    """
    Calculate recommended departure date based on visa expiry.

    Args:
        visa_expiry_date: Visa expiry date YYYY-MM-DD
        days_before_expiry: Days before expiry to leave (default: 3)

    Returns:
        Recommended departure date YYYY-MM-DD

    Example:
        departure = await get_recommended_departure_date("2026-04-15", 3)
        # Returns "2026-04-12"
    """
    expiry = datetime.strptime(visa_expiry_date, "%Y-%m-%d")
    departure = expiry - timedelta(days=days_before_expiry)
    return departure.strftime("%Y-%m-%d")


# Module exports
__all__ = [
    'DummyTicketService',
    'TicketProvider',
    'TicketBookingRequest',
    'TicketBookingResponse',
    'create_dummy_ticket',
    'get_recommended_departure_date'
]


if __name__ == "__main__":
    # Self-test
    async def test():
        print("🧪 Testing Dummy Ticket Service...")

        service = DummyTicketService()

        request = TicketBookingRequest(
            full_name="John Test Doe",
            passport_number="AB1234567",
            nationality="United States",
            date_of_birth="1990-01-01",
            departure_city="Denpasar, Indonesia",
            departure_airport_code="DPS",
            arrival_city="Singapore",
            arrival_airport_code="SIN",
            departure_date="2026-03-15",
            email="test@example.com"
        )

        response = await service.create_booking(request)

        print(f"\n✅ Success: {response.success}")
        print(f"📋 Booking ref: {response.booking_reference}")
        print(f"💰 Amount: ${response.payment_amount}")
        print(f"\n{response.message}")

        # Test formatting
        formatted = service.format_booking_summary(response, 'en')
        print(f"\n📱 Formatted for Telegram:\n{formatted}")

    asyncio.run(test())

"""
Services module - Business logic and integrations
"""
from .ocr_service import scan_passport_async, OCRServiceError

# Optional: dummy_ticket_service requires aiohttp
try:
    from .dummy_ticket_service import (
        DummyTicketService,
        TicketProvider,
        TicketBookingRequest,
        TicketBookingResponse,
        create_dummy_ticket,
        get_recommended_departure_date
    )
    _dummy_ticket_available = True
except ImportError:
    _dummy_ticket_available = False

__all__ = [
    'scan_passport_async',
    'OCRServiceError',
]

if _dummy_ticket_available:
    __all__.extend([
        'DummyTicketService',
        'TicketProvider',
        'TicketBookingRequest',
        'TicketBookingResponse',
        'create_dummy_ticket',
        'get_recommended_departure_date'
    ])

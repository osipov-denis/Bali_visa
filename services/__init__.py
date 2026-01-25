"""
Services module - Business logic and integrations
"""
from .ocr_service import scan_passport_async, OCRServiceError
from .dummy_ticket_service import (
    DummyTicketService,
    TicketProvider,
    TicketBookingRequest,
    TicketBookingResponse,
    create_dummy_ticket,
    get_recommended_departure_date
)

__all__ = [
    'scan_passport_async',
    'OCRServiceError',
    'DummyTicketService',
    'TicketProvider',
    'TicketBookingRequest',
    'TicketBookingResponse',
    'create_dummy_ticket',
    'get_recommended_departure_date'
]

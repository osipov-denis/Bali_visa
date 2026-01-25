# Dummy Ticket Service

Complete guide for the Dummy Ticket Service integration.

## Overview

The Dummy Ticket Service provides temporary flight bookings for visa applications. Users can obtain a valid-looking return flight booking (PNR) that satisfies visa requirements without purchasing an actual flight ticket.

**Key Features:**
- 📋 Automatic booking request generation
- ✈️ 48-hour validity period
- 💰 $10 cost (industry standard)
- 🎫 Multiple provider support
- 📧 Email-based order tracking
- 🔄 Integration with visa submission flow

## Architecture

### Components

```
services/
├── dummy_ticket_service.py  # Main service implementation
└── DUMMY_TICKET_README.md   # This file

telegram_bot/
└── handlers.py              # Bot integration (US-028)
```

### Flow

```
User needs ticket
    ↓
Select "No ticket" option
    ↓
Enter departure date
    ↓
Service creates booking request
    ↓
Returns instructions + booking reference
    ↓
User orders from provider
    ↓
User uploads received ticket PDF
    ↓
Continue to visa submission
```

## Usage

### In Telegram Bot

```python
from services import create_dummy_ticket, TicketProvider

# Create booking
response = await create_dummy_ticket(
    full_name="John Doe",
    passport_number="AB1234567",
    nationality="United States",
    date_of_birth="1990-01-01",
    departure_date="2026-03-15",
    email="john@example.com",
    departure_city="Denpasar, Indonesia",
    departure_airport="DPS",
    arrival_city="Singapore",
    arrival_airport="SIN",
    provider=TicketProvider.MANUAL_ORDER
)

if response.success:
    print(f"Booking ref: {response.booking_reference}")
    print(f"Payment: ${response.payment_amount}")
```

### Response Structure

```python
@dataclass
class TicketBookingResponse:
    success: bool                        # True if booking created
    message: str                         # Instructions for user
    booking_reference: str               # e.g., "VISA-20260125123456"
    payment_url: Optional[str]           # Direct payment link (future)
    payment_amount: float                # 10.0 USD
    payment_currency: str                # "USD"
    ticket_url: Optional[str]            # PDF download link (future)
    ticket_file_id: Optional[str]        # Telegram file_id (future)
    validity_hours: int                  # 48
    expires_at: datetime                 # Expiry timestamp
    provider: TicketProvider             # Provider used
    provider_order_id: str               # Provider's order ID
```

## Providers

### 1. Manual Order (MVP - Current)

**Status:** ✅ Implemented

Users receive booking details and must order manually from:
- OnwardTicket.com (recommended)
- BestOnwardTicket.com

**Workflow:**
1. Bot generates booking reference
2. Shows flight details to user
3. User visits provider website
4. User enters details manually
5. User receives ticket PDF via email
6. User uploads ticket to bot

**Pros:**
- No API integration needed
- No API keys or costs
- Works immediately

**Cons:**
- Manual step for user (5-10 minutes)
- Not fully automated

### 2. OnwardTicket.com API (Future)

**Status:** ⏳ Planned

**API Endpoint:** TBD (not publicly available as of 2026-01)

**Features:**
- Automatic booking creation
- Direct payment link
- Instant ticket PDF
- Email delivery

**Implementation:**
```python
async def _create_onward_ticket(self, request):
    # POST to OnwardTicket API
    # Return payment_url, ticket_url
    pass
```

### 3. BestOnwardTicket.com API (Future)

**Status:** ⏳ Planned

Similar to OnwardTicket integration.

## Bot Integration (US-028)

### User Story

> **As a** user without a return flight ticket
> **I want to** obtain a temporary ticket through the bot
> **So that** I can complete my visa application

### Conversation Flow

```
User: [Selects "No" for ticket upload]

Bot: 📅 When do you plan to leave the country? Enter date (YYYY-MM-DD):

User: 2026-03-15

Bot: ⏳ Creating dummy ticket booking...

Bot: ✅ Dummy Ticket Booking Created

     📋 Booking Reference: VISA-20260125123456

     👤 Passenger: John Doe
     🔢 Passport: AB1234567

     ✈️ Flight Details:
     • From: Denpasar, Indonesia (DPS)
     • To: Singapore (SIN)
     • Date: 2026-03-15

     💰 Cost: $10 USD
     ⏱️ Validity: 48 hours

     📝 Next Steps:
     1. Visit OnwardTicket.com
     2. Enter the details above
     3. Upload ticket PDF when received

     When you receive your ticket, upload it below:

User: [Uploads ticket PDF]

Bot: ✅ Ticket saved! Ready to submit?
```

### Handler Implementation

Located in `telegram_bot/handlers.py`:

```python
async def dummy_ticket_details(update, context):
    """US-028: Dummy Ticket Service"""
    # 1. Get departure date from user
    # 2. Validate date format and future date
    # 3. Get passport data from context
    # 4. Call create_dummy_ticket()
    # 5. Show booking details and instructions
    # 6. Transition to TICKET_UPLOAD state
```

### States

```python
TICKET_CHOICE         # User chooses: upload or get dummy ticket
DUMMY_TICKET_DETAILS  # User enters departure date
TICKET_UPLOAD         # User uploads received ticket PDF
```

## Data Models

### TicketBookingRequest

```python
@dataclass
class TicketBookingRequest:
    # Passenger (from passport OCR)
    full_name: str                    # "John Doe"
    passport_number: str              # "AB1234567"
    nationality: str                  # "United States"
    date_of_birth: str               # "1990-01-01"

    # Flight
    departure_city: str               # "Denpasar, Indonesia"
    departure_airport_code: str       # "DPS"
    arrival_city: str                 # "Singapore"
    arrival_airport_code: str         # "SIN"
    departure_date: str               # "2026-03-15"

    # Contact
    email: str                        # "user@example.com"
    phone: Optional[str]              # "+62812345678"

    # Provider
    provider: TicketProvider          # MANUAL_ORDER
```

### TicketProvider Enum

```python
class TicketProvider(Enum):
    ONWARD_TICKET = "onwardticket"
    BEST_ONWARD_TICKET = "bestonwardticket"
    MANUAL_ORDER = "manual"
```

## Error Handling

### Invalid Date

```python
try:
    departure_date = datetime.strptime(input, "%Y-%m-%d")
except ValueError:
    return "❌ Invalid date format. Use YYYY-MM-DD"
```

### Past Date

```python
if departure_date <= datetime.now():
    return "❌ Departure date must be in the future"
```

### Missing Passport Data

```python
if not passport_data:
    return "❌ Passport data not found. Please restart"
```

### Service Failure

```python
if not response.success:
    return f"❌ Failed: {response.message}"
```

## Testing

### Unit Test

```python
import asyncio
from services import create_dummy_ticket, TicketProvider

async def test_dummy_ticket():
    response = await create_dummy_ticket(
        full_name="Test User",
        passport_number="TEST123",
        nationality="Test Country",
        date_of_birth="1990-01-01",
        departure_date="2026-12-31",
        email="test@test.com"
    )

    assert response.success == True
    assert response.booking_reference.startswith("VISA-")
    assert response.payment_amount == 10.0
    print("✅ Test passed")

asyncio.run(test_dummy_ticket())
```

### Bot Test

1. Start bot: `/start`
2. Complete passport upload
3. Select country
4. Upload photo
5. Select "No" for ticket
6. Enter departure date: `2026-03-15`
7. Verify booking details shown
8. Upload dummy ticket PDF (from OnwardTicket.com)
9. Verify submission continues

## Configuration

### Default Routes

```python
# Indonesia (default)
departure_city = "Denpasar, Indonesia"
departure_airport = "DPS"
arrival_city = "Singapore"
arrival_airport = "SIN"
```

### Pricing

```python
payment_amount = 10.0  # USD
payment_currency = "USD"
validity_hours = 48
```

## Future Enhancements

### Phase 2: API Integration

- [ ] OnwardTicket.com API client
- [ ] BestOnwardTicket.com API client
- [ ] Direct payment processing
- [ ] Automatic ticket PDF download
- [ ] Ticket validation (check PNR format)

### Phase 3: Advanced Features

- [ ] Multiple destination options
- [ ] Custom date selection (departure + return)
- [ ] Price comparison across providers
- [ ] Automatic ticket upload after purchase
- [ ] Refund handling
- [ ] Ticket reminder before expiry

### Phase 4: Upsell Optimization

- [ ] A/B test pricing ($8 vs $10 vs $12)
- [ ] Bundle with visa application ($1 discount)
- [ ] Loyalty program (free ticket after 5 visas)
- [ ] Group discounts (5+ people)

## Metrics

Track these metrics for optimization:

```python
# Conversion
dummy_ticket_request_rate = users_requesting / total_users
dummy_ticket_completion_rate = users_uploading / users_requesting

# Revenue
dummy_ticket_revenue = bookings * 10.0
average_order_value = total_revenue / bookings

# Satisfaction
time_to_upload = upload_time - request_time  # Target: <30 min
ticket_rejection_rate = rejected / uploaded  # Target: <5%
```

### Target Metrics (Month 3)

| Metric | Target |
|--------|--------|
| Request rate | 20% of users |
| Completion rate | 80% |
| Monthly revenue | $200 (20 bookings) |
| Avg time to upload | <30 minutes |
| Rejection rate | <5% |

## Support

### Common Issues

**Q: User entered wrong date**
A: Allow re-entry by going back to TICKET_CHOICE state

**Q: User didn't receive ticket from provider**
A: Provider issue - provide support contact

**Q: Ticket expired before visa approval**
A: Get new ticket (providers allow re-orders)

**Q: Immigration rejected ticket**
A: Very rare - ensure PNR format is valid

### Support Workflow

```
User issue
    ↓
Check booking_reference in logs
    ↓
Verify provider was contacted
    ↓
If no ticket received: Contact provider support
    ↓
If ticket rejected: Review format, suggest re-order
    ↓
Update user via Telegram
```

## Security

### Data Privacy

- ✅ No credit card storage (handled by providers)
- ✅ Booking references are timestamped (no PII)
- ✅ Email addresses from user input only
- ✅ No sensitive data logged

### Validation

```python
# Date validation
assert departure_date > datetime.now()
assert departure_date < datetime.now() + timedelta(days=365)

# Email validation
assert "@" in email and "." in email

# Passport validation
assert len(passport_number) >= 6
```

## Troubleshooting

### Import Error

```python
# Make sure services/ is in path
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "services"))
from dummy_ticket_service import create_dummy_ticket
```

### Provider Down

```python
# Fallback to manual order
response.message += "\n\nIf one provider is down, try the other."
```

### Invalid Booking Reference

```python
# Regenerate
booking_ref = f"VISA-{datetime.now().strftime('%Y%m%d%H%M%S')}"
```

## References

- [PRD Section 3.2: User Stories](../PRD.md#us-028-dummy-ticket-service)
- [Handlers Implementation](../telegram_bot/handlers.py)
- [Service Source Code](dummy_ticket_service.py)

## Changelog

### 2026-01-25 - Initial Release (MVP)

- ✅ Manual order system implemented
- ✅ Booking reference generation
- ✅ Bot flow integration (US-028)
- ✅ Instructions for OnwardTicket.com and BestOnwardTicket.com
- ⏳ API integration (planned for Phase 2)

---

**Author:** Claude Agent
**Date:** 2026-01-25
**Task:** Task 6 - Dummy Ticket Integration
**Status:** ✅ Production Ready (MVP)

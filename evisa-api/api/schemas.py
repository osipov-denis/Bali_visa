"""
Pydantic schemas for eVisa API
"""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, Literal
from datetime import date


class PassportData(BaseModel):
    """Passport data extracted from OCR or manual input"""
    passport_number: str = Field(..., min_length=6, max_length=20, description="Passport number")
    surname: str = Field(..., min_length=1, max_length=100)
    given_names: str = Field(..., min_length=1, max_length=100)
    nationality: str = Field(..., min_length=2, max_length=3, description="ISO 3166-1 alpha-3 country code")
    date_of_birth: date = Field(..., description="Date of birth (YYYY-MM-DD)")
    sex: Literal["M", "F"] = Field(..., description="Sex: M or F")
    place_of_birth: str = Field(..., min_length=1, max_length=100)
    date_of_issue: date = Field(..., description="Passport issue date")
    date_of_expiry: date = Field(..., description="Passport expiry date")

    @validator('nationality')
    def validate_nationality(cls, v):
        """Validate nationality code"""
        if len(v) != 3:
            raise ValueError("Nationality must be ISO 3166-1 alpha-3 code (3 letters)")
        return v.upper()


class VisaApplicationRequest(BaseModel):
    """Request to submit visa application"""
    # Passport data
    passport: PassportData

    # Visa type (for Indonesia B211A)
    visa_type: str = Field(default="B211A", description="Visa type code")
    stay_duration: int = Field(default=60, ge=1, le=180, description="Stay duration in days")

    # Contact info
    email: Optional[EmailStr] = Field(None, description="User email (optional, will use temp email if not provided)")
    phone: Optional[str] = Field(None, description="Phone number (optional)")

    # Documents (Telegram file_ids or URLs)
    passport_photo_url: str = Field(..., description="URL or file_id of passport photo page")
    personal_photo_url: str = Field(..., description="URL or file_id of personal photo (4x6cm, white bg)")
    ticket_url: Optional[str] = Field(None, description="URL or file_id of return ticket (optional, can auto-generate)")

    # Options
    use_temp_email: bool = Field(default=True, description="Use temporary email (mail.tm)")
    auto_generate_ticket: bool = Field(default=False, description="Auto-generate dummy ticket")

    class Config:
        json_schema_extra = {
            "example": {
                "passport": {
                    "passport_number": "N12345678",
                    "surname": "IVANOV",
                    "given_names": "IVAN PETROVICH",
                    "nationality": "RUS",
                    "date_of_birth": "1990-01-15",
                    "sex": "M",
                    "place_of_birth": "Moscow",
                    "date_of_issue": "2020-05-10",
                    "date_of_expiry": "2030-05-10"
                },
                "visa_type": "B211A",
                "stay_duration": 60,
                "passport_photo_url": "https://example.com/passport.jpg",
                "personal_photo_url": "https://example.com/photo.jpg",
                "ticket_url": "https://example.com/ticket.pdf",
                "use_temp_email": True,
                "auto_generate_ticket": False
            }
        }


class VisaApplicationResponse(BaseModel):
    """Response after submitting visa application"""
    success: bool = Field(..., description="Whether submission was successful")
    application_id: Optional[str] = Field(None, description="Application ID from eVisa system")
    payment_url: Optional[str] = Field(None, description="URL to complete payment")
    payment_amount: Optional[float] = Field(None, description="Payment amount in USD")
    temp_email: Optional[str] = Field(None, description="Temporary email used (if applicable)")
    temp_email_password: Optional[str] = Field(None, description="Temporary email password")
    message: str = Field(..., description="Human-readable status message")
    error: Optional[str] = Field(None, description="Error details if success=False")
    processing_time_seconds: Optional[float] = Field(None, description="Total processing time")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "application_id": "EVISA-2026-001234",
                "payment_url": "https://evisa.imigrasi.go.id/payment/abc123",
                "payment_amount": 500000.0,
                "temp_email": "user123@mail.tm",
                "temp_email_password": "SecurePass123",
                "message": "Application submitted successfully. Please complete payment.",
                "processing_time_seconds": 245.6
            }
        }


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: Literal["healthy", "degraded", "unhealthy"]
    version: str
    timestamp: str
    services: dict = Field(default_factory=dict, description="Status of dependent services")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "1.0.0",
                "timestamp": "2026-01-25T10:30:00Z",
                "services": {
                    "playwright": "ok",
                    "captcha_solver": "ok",
                    "temp_email": "ok"
                }
            }
        }

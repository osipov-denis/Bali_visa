"""Visa status checking routes."""
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/api/v1/visa", tags=["visa"])


class VisaCheckRequest(BaseModel):
    """Visa check request model."""
    passport_number: str
    email: str


class VisaStatusResponse(BaseModel):
    """Visa status response model."""
    passport_number: str
    status: str
    expiration_date: Optional[str] = None
    days_remaining: Optional[int] = None
    last_checked: str


async def check_visa_status(passport_number: str, email: str) -> dict:
    """Check visa status using visa_checker.

    Args:
        passport_number: Passport number.
        email: E-visa email.

    Returns:
        Visa status information.
    """
    # TODO: Integrate with actual visa_checker module
    # For now, return mock data
    return {
        "passport_number": passport_number,
        "status": "valid",
        "expiration_date": "2025-12-31",
        "days_remaining": 180
    }


@router.post("/check", response_model=VisaStatusResponse)
async def check_visa(
    request: VisaCheckRequest,
    # Require authentication - will be added as dependency in app.py
):
    """Check visa status for given passport.

    Args:
        request: Visa check request with passport number and email.

    Returns:
        Current visa status information.

    Raises:
        HTTPException: If visa check fails.
    """
    try:
        # Check visa status
        visa_data = await check_visa_status(
            request.passport_number,
            request.email
        )

        # Add timestamp
        visa_data["last_checked"] = datetime.utcnow().isoformat()

        return VisaStatusResponse(**visa_data)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check visa status: {str(e)}"
        )

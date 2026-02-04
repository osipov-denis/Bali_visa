"""User endpoints."""
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1/users", tags=["users"])


class UserResponse(BaseModel):
    """User response model."""
    id: int
    telegram_id: int
    language: str


@router.get("/", response_model=list[UserResponse])
async def get_users():
    """Get all users."""
    # For now, return empty list (database connection will be added later)
    return []

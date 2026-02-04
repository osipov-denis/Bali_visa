"""Visa model for tracking Indonesian visas."""
from datetime import date, datetime
from typing import Optional

from sqlalchemy import String, Date, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import BaseModel


class Visa(BaseModel):
    """Represents an Indonesian visa for a participant."""

    __tablename__ = "visas"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    participant_id: Mapped[int] = mapped_column(
        ForeignKey("participants.id"),
        nullable=False,
        index=True
    )
    visa_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    visa_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    application_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    arrival_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    expiration_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    is_archived: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )
    last_checked: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    def __repr__(self) -> str:
        return f"<Visa(id={self.id}, visa_type={self.visa_type}, status={self.status})>"

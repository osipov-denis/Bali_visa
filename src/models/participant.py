"""Participant model for visa applicants."""
from datetime import date, datetime
from typing import Optional

from sqlalchemy import String, Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import BaseModel


class Participant(BaseModel):
    """Represents a visa participant/applicant."""

    __tablename__ = "participants"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )
    name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    surname: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    dob: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    nationality: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    passport_number: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    passport_photo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    evisa_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    evisa_password_encrypted: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    def __repr__(self) -> str:
        return f"<Participant(id={self.id}, name={self.name}, surname={self.surname})>"

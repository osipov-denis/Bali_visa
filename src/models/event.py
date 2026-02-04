"""Event model for tracking bot events."""
from datetime import datetime
from typing import Optional, Any

from sqlalchemy import String, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import BaseModel


class Event(BaseModel):
    """Represents an event in the system."""

    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )
    participant_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("participants.id"),
        nullable=True,
        index=True
    )
    event_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    event_data: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)

    def __repr__(self) -> str:
        return f"<Event(id={self.id}, event_type={self.event_type}, user_id={self.user_id})>"

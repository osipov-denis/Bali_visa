"""
АКТУАЛЬНОСТЬ: Текущая разработка
МОДУЛЬ: Telegram Bot v1.0 - Event Model

ИСТОРИЯ ИЗМЕНЕНИЙ:
03.02.2026 - Создана модель Event (audit log)
"""

from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class Event(Base):
    """Модель события (audit log)"""

    __tablename__ = 'events'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey('users.id', ondelete='SET NULL'),
        nullable=True,
        index=True
    )

    # Тип события
    event_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)

    # Данные события
    event_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    # Metadata
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        index=True
    )

    # Relationships
    user: Mapped["User | None"] = relationship(back_populates="events")

    def __repr__(self) -> str:
        return f"<Event(id={self.id}, type={self.event_type}, user_id={self.user_id})>"

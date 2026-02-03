"""
АКТУАЛЬНОСТЬ: Текущая разработка
МОДУЛЬ: Telegram Bot v1.0 - Visa Model

ИСТОРИЯ ИЗМЕНЕНИЙ:
03.02.2026 - Создана модель Visa
"""

from datetime import date, datetime
from sqlalchemy import Boolean, Date, DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin


class Visa(Base, TimestampMixin):
    """Модель визы"""

    __tablename__ = 'visas'

    id: Mapped[int] = mapped_column(primary_key=True)
    participant_id: Mapped[int] = mapped_column(
        ForeignKey('participants.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )

    # Visa данные
    visa_type: Mapped[str] = mapped_column(String(10), nullable=False)  # B211A, B211B, etc.
    visa_id: Mapped[str] = mapped_column(String(50), nullable=False)
    application_id: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # Даты
    arrival_date: Mapped[date] = mapped_column(Date, nullable=False)
    expiration_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)

    # Статус
    status: Mapped[str] = mapped_column(String(20), nullable=False, index=True)  # TERBIT, PENDING, etc.
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)

    # Tracking
    last_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    tracking_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Metadata
    raw_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    # Relationships
    participant: Mapped["Participant"] = relationship(back_populates="visas")

    __table_args__ = (
        UniqueConstraint('visa_id', 'participant_id', name='uq_visa_participant'),
    )

    @property
    def days_left(self) -> int:
        """Количество дней до истечения визы"""
        delta = self.expiration_date - date.today()
        return max(0, delta.days)

    @property
    def urgency_level(self) -> str:
        """Уровень срочности: 'ok' (>30), 'warning' (15-30), 'urgent' (<15)"""
        days = self.days_left
        if days > 30:
            return 'ok'
        elif days > 15:
            return 'warning'
        else:
            return 'urgent'

    def __repr__(self) -> str:
        return f"<Visa(id={self.id}, type={self.visa_type}, visa_id={self.visa_id}, expires={self.expiration_date})>"

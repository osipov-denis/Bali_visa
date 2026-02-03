"""
АКТУАЛЬНОСТЬ: Текущая разработка
МОДУЛЬ: Telegram Bot v1.0 - Participant Model

ИСТОРИЯ ИЗМЕНЕНИЙ:
03.02.2026 - Создана модель Participant
"""

from datetime import date
from sqlalchemy import Boolean, Date, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin


class Participant(Base, TimestampMixin):
    """Модель участника (владелец паспорта/визы)"""

    __tablename__ = 'participants'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)

    # Паспортные данные (из OCR)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    surname: Mapped[str] = mapped_column(String(100), nullable=False)
    passport_number: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)
    nationality: Mapped[str | None] = mapped_column(String(3), nullable=True)  # ISO 3166-1 alpha-3
    passport_expiry_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    # E-Visa credentials (зашифрованы)
    evisa_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    evisa_password_encrypted: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Metadata
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="participants")
    visas: Mapped[list["Visa"]] = relationship(
        back_populates="participant",
        cascade="all, delete-orphan"
    )
    documents: Mapped[list["Document"]] = relationship(
        back_populates="participant",
        cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint('user_id', 'passport_number', name='uq_user_passport'),
    )

    def __repr__(self) -> str:
        return f"<Participant(id={self.id}, name={self.name} {self.surname}, passport={self.passport_number})>"

"""
АКТУАЛЬНОСТЬ: Текущая разработка
МОДУЛЬ: Telegram Bot v1.0 - Base Model

ИСТОРИЯ ИЗМЕНЕНИЙ:
03.02.2026 - Создан базовый класс для всех моделей
"""

from datetime import datetime
from sqlalchemy import DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base class for all database models"""
    pass


class TimestampMixin:
    """Mixin для автоматического добавления created_at и updated_at"""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

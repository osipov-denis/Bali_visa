"""
АКТУАЛЬНОСТЬ: Текущая разработка
МОДУЛЬ: Telegram Bot v1.0 - Document Model

ИСТОРИЯ ИЗМЕНЕНИЙ:
03.02.2026 - Создана модель Document
"""

from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class Document(Base):
    """Модель документа (паспорт, виза, фото)"""

    __tablename__ = 'documents'

    id: Mapped[int] = mapped_column(primary_key=True)
    participant_id: Mapped[int] = mapped_column(
        ForeignKey('participants.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )

    # Тип документа
    document_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)

    # Файл
    file_id: Mapped[str] = mapped_column(String(255), nullable=False)  # Telegram file_id
    file_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    file_size: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Metadata
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )

    # Relationships
    participant: Mapped["Participant"] = relationship(back_populates="documents")

    def __repr__(self) -> str:
        return f"<Document(id={self.id}, type={self.document_type}, file_id={self.file_id})>"

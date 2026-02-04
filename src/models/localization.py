"""Localization model for internationalization."""
from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import BaseModel


class Localization(BaseModel):
    """Represents localized text for different languages."""

    __tablename__ = "localizations"

    key: Mapped[str] = mapped_column(String(100), primary_key=True, nullable=False)
    lang: Mapped[str] = mapped_column(String(2), primary_key=True, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)

    def __repr__(self) -> str:
        return f"<Localization(key={self.key}, lang={self.lang})>"

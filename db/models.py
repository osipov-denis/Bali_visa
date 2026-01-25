"""
SQLAlchemy models for Visa Assistant Bot.

Defines database schema for PostgreSQL with 7 tables:
- users: Telegram user information
- passport_data: OCR-scanned passport details
- visas: Visa applications and statuses
- visa_extensions: Extension requests (max 4 per visa)
- visa_documents: File references for tickets, photos, etc.
- group_applications: Batch visa applications for groups
- group_participants: Members of group applications
- notifications: Notification audit trail
"""

import os
from datetime import datetime
from typing import Optional
from uuid import uuid4

from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    Date,
    DateTime,
    Decimal,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    text,
    UUID,
    create_engine,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker, Session
from sqlalchemy.sql import func

Base = declarative_base()


class User(Base):
    """Telegram user model."""

    __tablename__ = "users"

    telegram_id = Column(BigInteger, primary_key=True)
    username = Column(String(255), nullable=True)
    language = Column(String(2), nullable=False, default="ru")  # 'ru' or 'en'
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    # Relationships
    passport_data = relationship("PassportData", back_populates="user", cascade="all, delete-orphan")
    visas = relationship("Visa", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    group_applications = relationship("GroupApplication", back_populates="creator", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_users_created_at", "created_at"),
    )

    def __repr__(self):
        return f"<User(telegram_id={self.telegram_id}, username='{self.username}')>"


class PassportData(Base):
    """Passport data scanned via OCR."""

    __tablename__ = "passport_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.telegram_id", ondelete="CASCADE"), nullable=False)
    full_name = Column(String(255), nullable=False)
    passport_number = Column(String(50), nullable=False)
    birth_date = Column(Date, nullable=False)
    nationality = Column(String(3), nullable=False)  # ISO 3166-1 alpha-3
    gender = Column(String(1), nullable=False)  # 'M' or 'F'
    passport_expiry = Column(Date, nullable=False)
    passport_photo_file_id = Column(String(255), nullable=True)  # Telegram file_id
    ocr_confidence = Column(Decimal(5, 2), nullable=True)  # 0.00 - 1.00
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="passport_data")
    visas = relationship("Visa", back_populates="passport_data")
    group_participants = relationship("GroupParticipant", back_populates="passport_data")

    __table_args__ = (
        Index("idx_passport_user", "user_id"),
        Index("idx_passport_number", "passport_number"),
    )

    def __repr__(self):
        return f"<PassportData(id={self.id}, name='{self.full_name}', passport='{self.passport_number}')>"


class Visa(Base):
    """Visa application and status tracking."""

    __tablename__ = "visas"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.telegram_id", ondelete="CASCADE"), nullable=False)
    passport_data_id = Column(Integer, ForeignKey("passport_data.id"), nullable=True)
    country_code = Column(String(2), nullable=False)  # 'ID', 'IN', 'TH', etc.
    visa_type = Column(String(50), nullable=False)  # 'e-visa-b211a', 'e-tourist', etc.
    status = Column(String(20), nullable=False)  # 'pending', 'active', 'expired', 'rejected'
    application_id = Column(String(100), nullable=True)  # External visa website ID
    issue_date = Column(Date, nullable=True)
    expiry_date = Column(Date, nullable=True)

    # Computed column for days remaining (handled in application layer due to SQLite compatibility)
    # In PostgreSQL: GENERATED ALWAYS AS (expiry_date - CURRENT_DATE) STORED
    # We'll compute this in operations.py

    # Credentials (encrypted)
    email = Column(String(255), nullable=True)
    password_encrypted = Column(Text, nullable=True)

    payment_status = Column(String(20), nullable=False, default="pending")  # 'pending', 'paid', 'failed'
    payment_link = Column(Text, nullable=True)

    created_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="visas")
    passport_data = relationship("PassportData", back_populates="visas")
    extensions = relationship("VisaExtension", back_populates="visa", cascade="all, delete-orphan")
    documents = relationship("VisaDocument", back_populates="visa", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="visa", cascade="all, delete-orphan")
    group_participants = relationship("GroupParticipant", back_populates="visa")

    __table_args__ = (
        Index("idx_visas_user", "user_id"),
        Index("idx_visas_status", "status"),
        Index("idx_visas_expiry", "expiry_date"),
    )

    @property
    def days_remaining(self) -> Optional[int]:
        """Calculate days remaining until visa expiry."""
        if self.expiry_date and self.status == "active":
            from datetime import date
            delta = self.expiry_date - date.today()
            return delta.days
        return None

    def __repr__(self):
        return f"<Visa(id={self.id}, type='{self.visa_type}', status='{self.status}')>"


class VisaExtension(Base):
    """Visa extension requests (max 4 per visa for Indonesia)."""

    __tablename__ = "visa_extensions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    visa_id = Column(Integer, ForeignKey("visas.id", ondelete="CASCADE"), nullable=False)
    extension_number = Column(Integer, nullable=False)  # 1, 2, 3, 4
    status = Column(String(20), nullable=False)  # 'pending', 'approved', 'rejected'
    new_expiry_date = Column(Date, nullable=True)
    ticket_file_id = Column(String(255), nullable=True)  # Telegram file_id for new ticket
    payment_status = Column(String(20), nullable=False, default="pending")
    payment_link = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    # Relationships
    visa = relationship("Visa", back_populates="extensions")

    __table_args__ = (
        Index("idx_extensions_visa", "visa_id"),
        Index("idx_extensions_status", "status"),
    )

    def __repr__(self):
        return f"<VisaExtension(id={self.id}, visa_id={self.visa_id}, ext_num={self.extension_number})>"


class VisaDocument(Base):
    """Document files associated with visas (tickets, photos, customs forms)."""

    __tablename__ = "visa_documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    visa_id = Column(Integer, ForeignKey("visas.id", ondelete="CASCADE"), nullable=False)
    document_type = Column(String(50), nullable=False)  # 'photo', 'ticket', 'passport', 'customs'
    file_id = Column(String(255), nullable=False)  # Telegram file_id
    file_size = Column(Integer, nullable=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    # Relationships
    visa = relationship("Visa", back_populates="documents")

    __table_args__ = (
        Index("idx_documents_visa", "visa_id"),
    )

    def __repr__(self):
        return f"<VisaDocument(id={self.id}, type='{self.document_type}', visa_id={self.visa_id})>"


class GroupApplication(Base):
    """Group visa applications (batch processing for 2-10 people)."""

    __tablename__ = "group_applications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    group_id = Column(UUID(as_uuid=True), nullable=False, unique=True, default=uuid4)
    created_by_user_id = Column(BigInteger, ForeignKey("users.telegram_id"), nullable=True)
    participant_count = Column(Integer, nullable=False)
    total_cost = Column(Decimal(10, 2), nullable=True)
    payment_status = Column(String(20), nullable=False, default="pending")
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    # Relationships
    creator = relationship("User", back_populates="group_applications")
    participants = relationship("GroupParticipant", back_populates="group", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_groups_creator", "created_by_user_id"),
    )

    def __repr__(self):
        return f"<GroupApplication(id={self.id}, group_id={self.group_id}, count={self.participant_count})>"


class GroupParticipant(Base):
    """Individual participants in a group visa application."""

    __tablename__ = "group_participants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    group_id = Column(UUID(as_uuid=True), ForeignKey("group_applications.group_id", ondelete="CASCADE"), nullable=False)
    passport_data_id = Column(Integer, ForeignKey("passport_data.id"), nullable=True)
    visa_id = Column(Integer, ForeignKey("visas.id"), nullable=True)
    participant_number = Column(Integer, nullable=False)  # 1, 2, 3, ... order in group

    # Relationships
    group = relationship("GroupApplication", back_populates="participants")
    passport_data = relationship("PassportData", back_populates="group_participants")
    visa = relationship("Visa", back_populates="group_participants")

    __table_args__ = (
        Index("idx_participants_group", "group_id"),
    )

    def __repr__(self):
        return f"<GroupParticipant(id={self.id}, group_id={self.group_id}, number={self.participant_number})>"


class Notification(Base):
    """Notification audit trail (expiry reminders, status updates)."""

    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.telegram_id"), nullable=True)
    visa_id = Column(Integer, ForeignKey("visas.id"), nullable=True)
    notification_type = Column(String(50), nullable=False)  # 'expiry_15d', 'expiry_7d', 'expiry_3d', etc.
    sent_at = Column(DateTime, nullable=False, server_default=func.now())
    acknowledged = Column(Boolean, nullable=False, default=False)

    # Relationships
    user = relationship("User", back_populates="notifications")
    visa = relationship("Visa", back_populates="notifications")

    __table_args__ = (
        Index("idx_notifications_user", "user_id"),
        Index("idx_notifications_sent", "sent_at"),
    )

    def __repr__(self):
        return f"<Notification(id={self.id}, type='{self.notification_type}', sent={self.sent_at})>"


# Database connection utilities

def get_engine(database_url: Optional[str] = None):
    """
    Create SQLAlchemy engine.

    Args:
        database_url: PostgreSQL connection string.
                      If None, reads from DATABASE_URL env variable.

    Returns:
        SQLAlchemy engine instance.
    """
    if database_url is None:
        database_url = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/visa_bot")

    return create_engine(database_url, echo=False, pool_pre_ping=True)


def get_session(engine=None) -> Session:
    """
    Create SQLAlchemy session.

    Args:
        engine: SQLAlchemy engine. If None, creates new engine from env.

    Returns:
        SQLAlchemy session instance.
    """
    if engine is None:
        engine = get_engine()

    SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    return SessionLocal()


def init_db(engine=None):
    """
    Initialize database by creating all tables.

    Args:
        engine: SQLAlchemy engine. If None, creates new engine from env.
    """
    if engine is None:
        engine = get_engine()

    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

"""
Database module for Telegram bot - wrapper around db/ models and operations.

This module provides async database operations for the Telegram bot,
wrapping the synchronous db/operations.py in async functions.
Uses the new PostgreSQL schema from db/models.py.
"""
import logging
import os
from contextlib import contextmanager
from datetime import date, datetime
from typing import Optional, List
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

# Import models and operations from db/ module
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from db.models import User, PassportData, Visa, VisaDocument, VisaExtension, GroupApplication, GroupParticipant, Base
from db import operations
from uuid import UUID

logger = logging.getLogger(__name__)

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/visa_bot")

# Create synchronous engine (Telegram bot is async, but we use sync DB with run_in_executor)
engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


@contextmanager
def get_db_session():
    """Context manager for database sessions."""
    session = SessionLocal()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)
    logger.info("Database initialized with new schema")


# ==================== USER OPERATIONS ====================

def get_user(telegram_id: int) -> Optional[User]:
    """Get user by telegram_id."""
    with get_db_session() as session:
        return operations.get_user(session, telegram_id)


def create_or_update_user(telegram_id: int, **kwargs) -> User:
    """
    Create new user or update existing.

    Supports both old and new field names for backward compatibility.
    Maps old fields to new schema:
    - telegram_username -> username
    """
    with get_db_session() as session:
        user = operations.get_user(session, telegram_id)

        # Map old field names to new schema
        username = kwargs.get('telegram_username') or kwargs.get('username')
        language = kwargs.get('language', 'ru')

        if user:
            # Update existing user
            if username:
                user.username = username
            if 'language' in kwargs:
                user.language = kwargs['language']
            user.updated_at = datetime.utcnow()
            session.commit()
            session.refresh(user)
            return user
        else:
            # Create new user
            return operations.create_user(
                session,
                telegram_id=telegram_id,
                username=username,
                language=language
            )


def delete_user(telegram_id: int) -> bool:
    """Delete user and all their data from database (CASCADE)."""
    with get_db_session() as session:
        user = operations.get_user(session, telegram_id)
        if user:
            session.delete(user)
            session.commit()
            logger.info(f"Deleted user {telegram_id} from database")
            return True
        return False


# ==================== PASSPORT DATA OPERATIONS ====================

def get_passport_data(telegram_id: int) -> Optional[PassportData]:
    """Get latest passport data for user."""
    with get_db_session() as session:
        return operations.get_passport_data(session, telegram_id)


def create_passport_data(
    telegram_id: int,
    full_name: str,
    passport_number: str,
    birth_date: date,
    nationality: str,
    gender: str,
    passport_expiry: date,
    passport_photo_file_id: Optional[str] = None,
    ocr_confidence: Optional[float] = None
) -> PassportData:
    """Create passport data from OCR results."""
    with get_db_session() as session:
        return operations.create_passport_data(
            session,
            user_id=telegram_id,
            full_name=full_name,
            passport_number=passport_number,
            birth_date=birth_date,
            nationality=nationality,
            gender=gender,
            passport_expiry=passport_expiry,
            passport_photo_file_id=passport_photo_file_id,
            ocr_confidence=ocr_confidence
        )


def create_or_update_passport(user_id: int, **passport_data) -> PassportData:
    """
    Create new passport data or update existing.

    Args:
        user_id: Telegram user ID
        **passport_data: Passport data fields

    Returns:
        Created or updated PassportData instance
    """
    with get_db_session() as session:
        return operations.create_or_update_passport(session, user_id, **passport_data)


# ==================== VISA OPERATIONS ====================

def get_user_visas(telegram_id: int) -> List[Visa]:
    """Get all visas for user."""
    with get_db_session() as session:
        return operations.get_user_visas(session, telegram_id)


def get_active_visas(telegram_id: int) -> List[Visa]:
    """Get active visas for user."""
    with get_db_session() as session:
        return operations.get_active_visas(session, telegram_id)


def create_visa(
    telegram_id: int,
    country_code: str,
    visa_type: str,
    status: str = "pending",
    passport_data_id: Optional[int] = None,
    application_id: Optional[str] = None,
    email: Optional[str] = None,
    password_encrypted: Optional[str] = None,
    payment_link: Optional[str] = None
) -> Visa:
    """Create visa application."""
    with get_db_session() as session:
        return operations.create_visa(
            session,
            user_id=telegram_id,
            country_code=country_code,
            visa_type=visa_type,
            status=status,
            passport_data_id=passport_data_id,
            application_id=application_id,
            email=email,
            password_encrypted=password_encrypted,
            payment_link=payment_link
        )


def update_visa_status(
    visa_id: int,
    status: str,
    issue_date: Optional[date] = None,
    expiry_date: Optional[date] = None
) -> Optional[Visa]:
    """Update visa status and dates."""
    with get_db_session() as session:
        return operations.update_visa_status(
            session,
            visa_id=visa_id,
            status=status,
            issue_date=issue_date,
            expiry_date=expiry_date
        )


def update_visa(visa_id: int, update_data: dict) -> Optional[Visa]:
    """
    Universal visa update function.

    Args:
        visa_id: Visa ID
        update_data: Dictionary of fields to update

    Returns:
        Updated Visa instance or None
    """
    with get_db_session() as session:
        return operations.update_visa(session, visa_id, update_data)


# ==================== VISA DOCUMENT OPERATIONS ====================

def add_visa_document(
    visa_id: int,
    document_type: str,
    file_id: str,
    file_size: Optional[int] = None
) -> VisaDocument:
    """Add document to visa application."""
    with get_db_session() as session:
        return operations.add_visa_document(
            session,
            visa_id=visa_id,
            document_type=document_type,
            file_id=file_id,
            file_size=file_size
        )


# ==================== VISA EXTENSION OPERATIONS ====================

def create_visa_extension(
    visa_id: int,
    extension_number: int,
    status: str = "pending",
    ticket_file_id: Optional[str] = None
) -> VisaExtension:
    """Create a visa extension request."""
    with get_db_session() as session:
        return operations.create_visa_extension(
            session,
            visa_id=visa_id,
            extension_number=extension_number,
            status=status,
            ticket_file_id=ticket_file_id
        )


def get_visa_extensions(visa_id: int) -> List[VisaExtension]:
    """Get all extensions for a visa."""
    with get_db_session() as session:
        return operations.get_visa_extensions(session, visa_id)


def update_extension_status(
    extension_id: int,
    status: str,
    new_expiry_date: Optional[date] = None
) -> Optional[VisaExtension]:
    """Update extension status."""
    with get_db_session() as session:
        return operations.update_extension_status(
            session,
            extension_id=extension_id,
            status=status,
            new_expiry_date=new_expiry_date
        )


# ==================== GROUP APPLICATION OPERATIONS ====================

def create_group_application(
    telegram_id: int,
    participant_count: int,
    total_cost: Optional[float] = None
) -> GroupApplication:
    """Create a group visa application."""
    with get_db_session() as session:
        return operations.create_group_application(
            session,
            created_by_user_id=telegram_id,
            participant_count=participant_count,
            total_cost=total_cost
        )


def get_group_application(group_id: UUID) -> Optional[GroupApplication]:
    """Get group application by group_id."""
    with get_db_session() as session:
        return operations.get_group_application(session, group_id)


def add_group_participant(
    group_id: UUID,
    participant_number: int,
    passport_data_id: Optional[int] = None,
    visa_id: Optional[int] = None
) -> GroupParticipant:
    """Add a participant to a group application."""
    with get_db_session() as session:
        return operations.add_group_participant(
            session,
            group_id=group_id,
            participant_number=participant_number,
            passport_data_id=passport_data_id,
            visa_id=visa_id
        )


def get_group_participants(group_id: UUID) -> List[GroupParticipant]:
    """Get all participants in a group."""
    with get_db_session() as session:
        return operations.get_group_participants(session, group_id)


# ==================== NOTIFICATION OPERATIONS ====================

def get_user_notifications(user_id: int, acknowledged: Optional[bool] = None):
    """
    Get notifications for a user.

    Args:
        user_id: Telegram user ID
        acknowledged: Filter by acknowledged status (optional)

    Returns:
        List of Notification instances
    """
    with get_db_session() as session:
        return operations.get_user_notifications(session, user_id, acknowledged)


def acknowledge_notification(notification_id: int):
    """
    Mark notification as acknowledged.

    Args:
        notification_id: Notification ID

    Returns:
        Updated Notification instance or None
    """
    with get_db_session() as session:
        return operations.acknowledge_notification(session, notification_id)


# ==================== BACKWARD COMPATIBILITY ====================
# These functions maintain compatibility with old code

async def update_user_step(telegram_id: int, step: str):
    """
    Update user's registration step (deprecated).

    Note: This is a legacy function. The new schema doesn't store
    registration_step in the database. Use ConversationHandler state instead.
    """
    logger.warning("update_user_step is deprecated. Use ConversationHandler state instead.")
    # No-op for now, bot should use ConversationHandler state
    pass

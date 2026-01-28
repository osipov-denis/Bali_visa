"""
Database CRUD operations for Visa Assistant Bot.

Provides high-level database operations for all models.
All functions accept a session parameter for transaction management.
"""

from datetime import date, datetime, timedelta
from typing import List, Optional
from uuid import UUID

from sqlalchemy import and_, desc
from sqlalchemy.orm import Session

from .models import (
    User,
    PassportData,
    Visa,
    VisaExtension,
    VisaDocument,
    get_session,
    GroupApplication,
    GroupParticipant,
    Notification,
)

# Alias for backwards compatibility with scheduler
get_db_session = get_session

def update_visa(session: Session, visa_id: int, update_data: dict) -> Optional[Visa]:
    """
    Universal visa update function for scheduler compatibility.

    Args:
        session: Database session
        visa_id: Visa ID
        update_data: Dictionary of fields to update

    Returns:
        Updated Visa instance or None
    """
    visa = session.query(Visa).filter(Visa.id == visa_id).first()
    if not visa:
        return None

    for key, value in update_data.items():
        if hasattr(visa, key):
            setattr(visa, key, value)

    visa.updated_at = datetime.now()
    session.commit()
    session.refresh(visa)
    return visa

# ==================== USER OPERATIONS ====================

def create_user(
    session: Session,
    telegram_id: int,
    username: Optional[str] = None,
    language: str = "ru"
) -> User:
    """
    Create a new user.

    Args:
        session: Database session
        telegram_id: Telegram user ID
        username: Telegram username (optional)
        language: UI language ('ru' or 'en')

    Returns:
        Created User instance
    """
    user = User(
        telegram_id=telegram_id,
        username=username,
        language=language
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def get_user(session: Session, telegram_id: int) -> Optional[User]:
    """
    Get user by Telegram ID.

    Args:
        session: Database session
        telegram_id: Telegram user ID

    Returns:
        User instance or None if not found
    """
    return session.query(User).filter(User.telegram_id == telegram_id).first()


def update_user(
    session: Session,
    telegram_id: int,
    username: Optional[str] = None,
    language: Optional[str] = None
) -> Optional[User]:
    """
    Update user information.

    Args:
        session: Database session
        telegram_id: Telegram user ID
        username: New username (optional)
        language: New language (optional)

    Returns:
        Updated User instance or None if not found
    """
    user = get_user(session, telegram_id)
    if not user:
        return None

    if username is not None:
        user.username = username
    if language is not None:
        user.language = language

    user.updated_at = datetime.utcnow()
    session.commit()
    session.refresh(user)
    return user


# ==================== PASSPORT DATA OPERATIONS ====================

def create_passport_data(
    session: Session,
    user_id: int,
    full_name: str,
    passport_number: str,
    birth_date: date,
    nationality: str,
    gender: str,
    passport_expiry: date,
    passport_photo_file_id: Optional[str] = None,
    ocr_confidence: Optional[float] = None
) -> PassportData:
    """
    Create passport data from OCR results.

    Args:
        session: Database session
        user_id: Telegram user ID
        full_name: Full name from passport
        passport_number: Passport number
        birth_date: Date of birth
        nationality: 3-letter country code (ISO 3166-1 alpha-3)
        gender: 'M' or 'F'
        passport_expiry: Passport expiration date
        passport_photo_file_id: Telegram file_id for passport photo
        ocr_confidence: OCR confidence score (0.00 - 1.00)

    Returns:
        Created PassportData instance
    """
    passport = PassportData(
        user_id=user_id,
        full_name=full_name,
        passport_number=passport_number,
        birth_date=birth_date,
        nationality=nationality,
        gender=gender,
        passport_expiry=passport_expiry,
        passport_photo_file_id=passport_photo_file_id,
        ocr_confidence=ocr_confidence
    )
    session.add(passport)
    session.commit()
    session.refresh(passport)
    return passport


def get_passport_data(session: Session, user_id: int) -> Optional[PassportData]:
    """
    Get latest passport data for a user.

    Args:
        session: Database session
        user_id: Telegram user ID

    Returns:
        Most recent PassportData instance or None
    """
    return (
        session.query(PassportData)
        .filter(PassportData.user_id == user_id)
        .order_by(desc(PassportData.created_at))
        .first()
    )


def get_passport_by_id(session: Session, passport_id: int) -> Optional[PassportData]:
    """
    Get passport data by ID.

    Args:
        session: Database session
        passport_id: Passport data ID

    Returns:
        PassportData instance or None
    """
    return session.query(PassportData).filter(PassportData.id == passport_id).first()


# ==================== VISA OPERATIONS ====================

def create_visa(
    session: Session,
    user_id: int,
    country_code: str,
    visa_type: str,
    status: str = "pending",
    passport_data_id: Optional[int] = None,
    application_id: Optional[str] = None,
    email: Optional[str] = None,
    password_encrypted: Optional[str] = None,
    payment_link: Optional[str] = None
) -> Visa:
    """
    Create a new visa application.

    Args:
        session: Database session
        user_id: Telegram user ID
        country_code: 2-letter country code ('ID', 'IN', 'TH')
        visa_type: Visa type identifier ('e-visa-b211a', etc.)
        status: Initial status ('pending', 'active', 'expired', 'rejected')
        passport_data_id: Link to passport data
        application_id: External website application ID
        email: Login email for visa website
        password_encrypted: Encrypted password for visa website
        payment_link: Payment URL

    Returns:
        Created Visa instance
    """
    visa = Visa(
        user_id=user_id,
        passport_data_id=passport_data_id,
        country_code=country_code,
        visa_type=visa_type,
        status=status,
        application_id=application_id,
        email=email,
        password_encrypted=password_encrypted,
        payment_link=payment_link
    )
    session.add(visa)
    session.commit()
    session.refresh(visa)
    return visa


def get_visa(session: Session, visa_id: int) -> Optional[Visa]:
    """
    Get visa by ID.

    Args:
        session: Database session
        visa_id: Visa ID

    Returns:
        Visa instance or None
    """
    return session.query(Visa).filter(Visa.id == visa_id).first()


def get_user_visas(session: Session, user_id: int, status: Optional[str] = None) -> List[Visa]:
    """
    Get all visas for a user, optionally filtered by status.

    Args:
        session: Database session
        user_id: Telegram user ID
        status: Filter by status (optional)

    Returns:
        List of Visa instances
    """
    query = session.query(Visa).filter(Visa.user_id == user_id)
    if status:
        query = query.filter(Visa.status == status)
    return query.order_by(desc(Visa.created_at)).all()


def update_visa_status(
    session: Session,
    visa_id: int,
    status: str,
    issue_date: Optional[date] = None,
    expiry_date: Optional[date] = None,
    application_id: Optional[str] = None
) -> Optional[Visa]:
    """
    Update visa status and dates.

    Args:
        session: Database session
        visa_id: Visa ID
        status: New status
        issue_date: Issue date (optional)
        expiry_date: Expiry date (optional)
        application_id: External application ID (optional)

    Returns:
        Updated Visa instance or None
    """
    visa = get_visa(session, visa_id)
    if not visa:
        return None

    visa.status = status
    if issue_date:
        visa.issue_date = issue_date
    if expiry_date:
        visa.expiry_date = expiry_date
    if application_id:
        visa.application_id = application_id

    visa.updated_at = datetime.utcnow()
    session.commit()
    session.refresh(visa)
    return visa


def update_visa_payment(
    session: Session,
    visa_id: int,
    payment_status: str,
    payment_link: Optional[str] = None
) -> Optional[Visa]:
    """
    Update visa payment information.

    Args:
        session: Database session
        visa_id: Visa ID
        payment_status: Payment status ('pending', 'paid', 'failed')
        payment_link: Payment URL (optional)

    Returns:
        Updated Visa instance or None
    """
    visa = get_visa(session, visa_id)
    if not visa:
        return None

    visa.payment_status = payment_status
    if payment_link:
        visa.payment_link = payment_link

    visa.updated_at = datetime.utcnow()
    session.commit()
    session.refresh(visa)
    return visa


def get_expiring_visas(session: Session, days_threshold: int = 15) -> List[Visa]:
    """
    Get all active visas expiring within the threshold.

    Args:
        session: Database session
        days_threshold: Number of days to look ahead

    Returns:
        List of expiring Visa instances
    """
    threshold_date = date.today() + timedelta(days=days_threshold)
    return (
        session.query(Visa)
        .filter(
            and_(
                Visa.status == "active",
                Visa.expiry_date.isnot(None),
                Visa.expiry_date <= threshold_date,
                Visa.expiry_date >= date.today()
            )
        )
        .order_by(Visa.expiry_date)
        .all()
    )


# ==================== VISA EXTENSION OPERATIONS ====================

def create_visa_extension(
    session: Session,
    visa_id: int,
    extension_number: int,
    status: str = "pending",
    ticket_file_id: Optional[str] = None
) -> VisaExtension:
    """
    Create a visa extension request.

    Args:
        session: Database session
        visa_id: Visa ID to extend
        extension_number: Extension number (1-4 for Indonesia)
        status: Extension status ('pending', 'approved', 'rejected')
        ticket_file_id: New outbound ticket file_id

    Returns:
        Created VisaExtension instance
    """
    extension = VisaExtension(
        visa_id=visa_id,
        extension_number=extension_number,
        status=status,
        ticket_file_id=ticket_file_id
    )
    session.add(extension)
    session.commit()
    session.refresh(extension)
    return extension


def get_visa_extensions(session: Session, visa_id: int) -> List[VisaExtension]:
    """
    Get all extensions for a visa.

    Args:
        session: Database session
        visa_id: Visa ID

    Returns:
        List of VisaExtension instances
    """
    return (
        session.query(VisaExtension)
        .filter(VisaExtension.visa_id == visa_id)
        .order_by(VisaExtension.extension_number)
        .all()
    )


def update_extension_status(
    session: Session,
    extension_id: int,
    status: str,
    new_expiry_date: Optional[date] = None
) -> Optional[VisaExtension]:
    """
    Update extension status.

    Args:
        session: Database session
        extension_id: Extension ID
        status: New status
        new_expiry_date: New visa expiry date (if approved)

    Returns:
        Updated VisaExtension instance or None
    """
    extension = session.query(VisaExtension).filter(VisaExtension.id == extension_id).first()
    if not extension:
        return None

    extension.status = status
    if new_expiry_date:
        extension.new_expiry_date = new_expiry_date

    extension.updated_at = datetime.utcnow()
    session.commit()
    session.refresh(extension)
    return extension


# ==================== VISA DOCUMENT OPERATIONS ====================

def create_visa_document(
    session: Session,
    visa_id: int,
    document_type: str,
    file_id: str,
    file_size: Optional[int] = None
) -> VisaDocument:
    """
    Add a document to a visa.

    Args:
        session: Database session
        visa_id: Visa ID
        document_type: Type ('photo', 'ticket', 'passport', 'customs')
        file_id: Telegram file_id
        file_size: File size in bytes

    Returns:
        Created VisaDocument instance
    """
    document = VisaDocument(
        visa_id=visa_id,
        document_type=document_type,
        file_id=file_id,
        file_size=file_size
    )
    session.add(document)
    session.commit()
    session.refresh(document)
    return document


def get_visa_documents(session: Session, visa_id: int, document_type: Optional[str] = None) -> List[VisaDocument]:
    """
    Get documents for a visa.

    Args:
        session: Database session
        visa_id: Visa ID
        document_type: Filter by type (optional)

    Returns:
        List of VisaDocument instances
    """
    query = session.query(VisaDocument).filter(VisaDocument.visa_id == visa_id)
    if document_type:
        query = query.filter(VisaDocument.document_type == document_type)
    return query.order_by(desc(VisaDocument.created_at)).all()


# ==================== GROUP APPLICATION OPERATIONS ====================

def create_group_application(
    session: Session,
    created_by_user_id: int,
    participant_count: int,
    total_cost: Optional[float] = None
) -> GroupApplication:
    """
    Create a group visa application.

    Args:
        session: Database session
        created_by_user_id: Telegram user ID of creator
        participant_count: Number of participants (2-10)
        total_cost: Total cost for group

    Returns:
        Created GroupApplication instance
    """
    group = GroupApplication(
        created_by_user_id=created_by_user_id,
        participant_count=participant_count,
        total_cost=total_cost
    )
    session.add(group)
    session.commit()
    session.refresh(group)
    return group


def get_group_application(session: Session, group_id: UUID) -> Optional[GroupApplication]:
    """
    Get group application by group_id.

    Args:
        session: Database session
        group_id: Group UUID

    Returns:
        GroupApplication instance or None
    """
    return session.query(GroupApplication).filter(GroupApplication.group_id == group_id).first()


def add_group_participant(
    session: Session,
    group_id: UUID,
    participant_number: int,
    passport_data_id: Optional[int] = None,
    visa_id: Optional[int] = None
) -> GroupParticipant:
    """
    Add a participant to a group application.

    Args:
        session: Database session
        group_id: Group UUID
        participant_number: Participant order (1, 2, 3, ...)
        passport_data_id: Passport data ID (optional)
        visa_id: Visa ID (optional)

    Returns:
        Created GroupParticipant instance
    """
    participant = GroupParticipant(
        group_id=group_id,
        participant_number=participant_number,
        passport_data_id=passport_data_id,
        visa_id=visa_id
    )
    session.add(participant)
    session.commit()
    session.refresh(participant)
    return participant


def get_group_participants(session: Session, group_id: UUID) -> List[GroupParticipant]:
    """
    Get all participants in a group.

    Args:
        session: Database session
        group_id: Group UUID

    Returns:
        List of GroupParticipant instances
    """
    return (
        session.query(GroupParticipant)
        .filter(GroupParticipant.group_id == group_id)
        .order_by(GroupParticipant.participant_number)
        .all()
    )


# ==================== NOTIFICATION OPERATIONS ====================

def create_notification(
    session: Session,
    notification_type: str,
    user_id: Optional[int] = None,
    visa_id: Optional[int] = None
) -> Notification:
    """
    Create a notification record.

    Args:
        session: Database session
        notification_type: Type ('expiry_15d', 'expiry_7d', 'expiry_3d', etc.)
        user_id: Telegram user ID (optional)
        visa_id: Visa ID (optional)

    Returns:
        Created Notification instance
    """
    notification = Notification(
        user_id=user_id,
        visa_id=visa_id,
        notification_type=notification_type
    )
    session.add(notification)
    session.commit()
    session.refresh(notification)
    return notification


def get_user_notifications(
    session: Session,
    user_id: int,
    acknowledged: Optional[bool] = None
) -> List[Notification]:
    """
    Get notifications for a user.

    Args:
        session: Database session
        user_id: Telegram user ID
        acknowledged: Filter by acknowledged status (optional)

    Returns:
        List of Notification instances
    """
    query = session.query(Notification).filter(Notification.user_id == user_id)
    if acknowledged is not None:
        query = query.filter(Notification.acknowledged == acknowledged)
    return query.order_by(desc(Notification.sent_at)).all()


def acknowledge_notification(session: Session, notification_id: int) -> Optional[Notification]:
    """
    Mark notification as acknowledged.

    Args:
        session: Database session
        notification_id: Notification ID

    Returns:
        Updated Notification instance or None
    """
    notification = session.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        return None

    notification.acknowledged = True
    session.commit()
    session.refresh(notification)
    return notification


# ==================== BULK OPERATIONS ====================

def get_all_active_visas(session: Session) -> List[Visa]:
    """
    Get all active visas (for scheduler).

    Args:
        session: Database session

    Returns:
        List of active Visa instances
    """
    return session.query(Visa).filter(Visa.status == "active").all()


def bulk_update_expired_visas(session: Session) -> int:
    """
    Mark all expired visas as 'expired'.

    Args:
        session: Database session

    Returns:
        Number of visas updated
    """
    today = date.today()
    result = (
        session.query(Visa)
        .filter(
            and_(
                Visa.status == "active",
                Visa.expiry_date < today
            )
        )
        .update({"status": "expired", "updated_at": datetime.utcnow()})
    )
    session.commit()
    return result


# ==================== COMPATIBILITY WRAPPERS ====================

def create_or_update_user(session: Session, telegram_id: int, **kwargs) -> User:
    """Create or update user (wrapper for handlers compatibility)."""
    user = get_user(session, telegram_id)
    if user:
        return update_user(session, telegram_id, **kwargs)
    else:
        return create_user(session, telegram_id=telegram_id, **kwargs)


def delete_user(session: Session, telegram_id: int) -> bool:
    """Delete user and all related data."""
    user = get_user(session, telegram_id)
    if not user:
        return False
    session.delete(user)
    session.commit()
    return True


def create_or_update_passport(session: Session, user_id: int, **passport_data) -> PassportData:
    """Create or update passport data (wrapper for handlers compatibility)."""
    existing = get_passport_data(session, user_id)
    if existing:
        for key, value in passport_data.items():
            if hasattr(existing, key):
                setattr(existing, key, value)
        existing.updated_at = datetime.now()
        session.commit()
        session.refresh(existing)
        return existing
    else:
        return create_passport_data(session, user_id=user_id, **passport_data)

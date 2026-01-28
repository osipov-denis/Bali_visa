"""
Database module for Visa Assistant Bot.

This module provides SQLAlchemy models and database operations
for managing users, passport data, visas, extensions, and notifications.
"""

from .models import (
    User,
    PassportData,
    Visa,
    VisaExtension,
    VisaDocument,
    GroupApplication,
    GroupParticipant,
    Notification,
    Base,
    get_engine,
    get_session,
)

from .operations import (
    create_user,
    get_user,
    update_user,
    delete_user,
    create_or_update_user,
    create_passport_data,
    get_passport_data,
    create_or_update_passport,
    create_visa,
    get_visa,
    get_user_visas,
    update_visa,
    update_visa_status,
    create_visa_extension,
    get_visa_extensions,
    create_group_application,
    add_group_participant,
    create_notification,
    get_user_notifications,
    acknowledge_notification,
    get_expiring_visas,
)

__all__ = [
    # Models
    "User",
    "PassportData",
    "Visa",
    "VisaExtension",
    "VisaDocument",
    "GroupApplication",
    "GroupParticipant",
    "Notification",
    "Base",
    "get_engine",
    "get_session",
    # Operations
    "create_user",
    "get_user",
    "update_user",
    "delete_user",
    "create_or_update_user",
    "create_passport_data",
    "get_passport_data",
    "create_or_update_passport",
    "create_visa",
    "get_visa",
    "get_user_visas",
    "update_visa",
    "update_visa_status",
    "create_visa_extension",
    "get_visa_extensions",
    "create_group_application",
    "add_group_participant",
    "create_notification",
    "get_user_notifications",
    "acknowledge_notification",
    "get_expiring_visas",
]

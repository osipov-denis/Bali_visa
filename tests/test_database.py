"""
Unit tests for database operations.

Tests CRUD operations for all database models.
"""
import pytest
from datetime import datetime, date, timedelta
from uuid import uuid4

from db import operations as db_ops
from db.models import User, PassportData, Visa, VisaExtension, GroupApplication


@pytest.mark.unit
@pytest.mark.db
class TestUserOperations:
    """Test suite for User CRUD operations."""

    def test_create_user(self, db_session):
        """Test creating a new user."""
        user = db_ops.create_user(
            session=db_session,
            telegram_id=123456789,
            username="test_user",
            language="en"
        )

        assert user.telegram_id == 123456789
        assert user.username == "test_user"
        assert user.language == "en"
        assert user.created_at is not None

    def test_get_user_by_telegram_id(self, db_session, sample_user_data):
        """Test retrieving user by Telegram ID."""
        # Create user
        created_user = db_ops.create_user(db_session, **sample_user_data)

        # Retrieve user
        retrieved_user = db_ops.get_user_by_telegram_id(
            db_session,
            sample_user_data["telegram_id"]
        )

        assert retrieved_user is not None
        assert retrieved_user.telegram_id == created_user.telegram_id
        assert retrieved_user.username == created_user.username

    def test_get_nonexistent_user_returns_none(self, db_session):
        """Test that getting nonexistent user returns None."""
        user = db_ops.get_user_by_telegram_id(db_session, 999999999)
        assert user is None

    def test_update_user_language(self, db_session, sample_user_data):
        """Test updating user language."""
        user = db_ops.create_user(db_session, **sample_user_data)

        updated_user = db_ops.update_user(
            db_session,
            user.telegram_id,
            language="ru"
        )

        assert updated_user.language == "ru"
        assert updated_user.telegram_id == user.telegram_id

    def test_delete_user(self, db_session, sample_user_data):
        """Test deleting a user."""
        user = db_ops.create_user(db_session, **sample_user_data)

        result = db_ops.delete_user(db_session, user.telegram_id)
        assert result is True

        # Verify user is deleted
        deleted_user = db_ops.get_user_by_telegram_id(db_session, user.telegram_id)
        assert deleted_user is None

    def test_delete_nonexistent_user_returns_false(self, db_session):
        """Test that deleting nonexistent user returns False."""
        result = db_ops.delete_user(db_session, 999999999)
        assert result is False


@pytest.mark.unit
@pytest.mark.db
class TestPassportOperations:
    """Test suite for PassportData CRUD operations."""

    def test_create_passport_data(self, db_session, sample_user_data, sample_passport_data):
        """Test creating passport data for a user."""
        # Create user first
        user = db_ops.create_user(db_session, **sample_user_data)

        # Create passport data
        passport = db_ops.create_passport_data(
            session=db_session,
            user_id=user.telegram_id,
            **sample_passport_data
        )

        assert passport.user_id == user.telegram_id
        assert passport.passport_number == sample_passport_data["passport_number"]
        assert passport.full_name == sample_passport_data["full_name"]
        assert passport.nationality == sample_passport_data["nationality"]

    def test_get_passport_by_user_id(self, db_session, sample_user_data, sample_passport_data):
        """Test retrieving passport data by user ID."""
        user = db_ops.create_user(db_session, **sample_user_data)
        created_passport = db_ops.create_passport_data(
            db_session,
            user.telegram_id,
            **sample_passport_data
        )

        retrieved_passport = db_ops.get_passport_by_user_id(db_session, user.telegram_id)

        assert retrieved_passport is not None
        assert retrieved_passport.passport_number == created_passport.passport_number

    def test_update_passport_data(self, db_session, sample_user_data, sample_passport_data):
        """Test updating passport data."""
        user = db_ops.create_user(db_session, **sample_user_data)
        passport = db_ops.create_passport_data(
            db_session,
            user.telegram_id,
            **sample_passport_data
        )

        # Update passport
        updated_passport = db_ops.update_passport_data(
            db_session,
            user.telegram_id,
            passport_number="987654321"
        )

        assert updated_passport.passport_number == "987654321"

    def test_passport_cascade_delete_with_user(self, db_session, sample_user_data, sample_passport_data):
        """Test that deleting user also deletes passport (CASCADE)."""
        user = db_ops.create_user(db_session, **sample_user_data)
        db_ops.create_passport_data(db_session, user.telegram_id, **sample_passport_data)

        # Delete user
        db_ops.delete_user(db_session, user.telegram_id)

        # Verify passport is also deleted
        passport = db_ops.get_passport_by_user_id(db_session, user.telegram_id)
        assert passport is None


@pytest.mark.unit
@pytest.mark.db
class TestVisaOperations:
    """Test suite for Visa CRUD operations."""

    def test_create_visa(self, db_session, sample_user_data):
        """Test creating a visa record."""
        user = db_ops.create_user(db_session, **sample_user_data)

        visa = db_ops.create_visa(
            session=db_session,
            user_id=user.telegram_id,
            country="Indonesia",
            visa_type="B211A",
            arrival_date=date.today(),
            expiry_date=date.today() + timedelta(days=60),
            status="active",
            email="test@example.com",
            password_encrypted="encrypted_password"
        )

        assert visa.user_id == user.telegram_id
        assert visa.country == "Indonesia"
        assert visa.visa_type == "B211A"
        assert visa.status == "active"
        assert visa.days_remaining > 0

    def test_get_visa_by_id(self, db_session, sample_user_data):
        """Test retrieving visa by ID."""
        user = db_ops.create_user(db_session, **sample_user_data)
        created_visa = db_ops.create_visa(
            db_session,
            user_id=user.telegram_id,
            country="Indonesia",
            visa_type="B211A",
            arrival_date=date.today(),
            expiry_date=date.today() + timedelta(days=60),
            status="active"
        )

        retrieved_visa = db_ops.get_visa_by_id(db_session, created_visa.id)

        assert retrieved_visa is not None
        assert retrieved_visa.id == created_visa.id

    def test_get_user_visas(self, db_session, sample_user_data):
        """Test retrieving all visas for a user."""
        user = db_ops.create_user(db_session, **sample_user_data)

        # Create multiple visas
        visa1 = db_ops.create_visa(
            db_session,
            user_id=user.telegram_id,
            country="Indonesia",
            visa_type="B211A",
            arrival_date=date.today(),
            expiry_date=date.today() + timedelta(days=60),
            status="active"
        )
        visa2 = db_ops.create_visa(
            db_session,
            user_id=user.telegram_id,
            country="Thailand",
            visa_type="Tourist",
            arrival_date=date.today() - timedelta(days=30),
            expiry_date=date.today() - timedelta(days=1),
            status="expired"
        )

        visas = db_ops.get_user_visas(db_session, user.telegram_id)

        assert len(visas) == 2
        assert visa1 in visas
        assert visa2 in visas

    def test_get_expiring_visas(self, db_session, sample_user_data):
        """Test retrieving visas expiring within N days."""
        user = db_ops.create_user(db_session, **sample_user_data)

        # Create visas with different expiry dates
        expiring_soon = db_ops.create_visa(
            db_session,
            user_id=user.telegram_id,
            country="Indonesia",
            visa_type="B211A",
            arrival_date=date.today(),
            expiry_date=date.today() + timedelta(days=5),  # Expires in 5 days
            status="active"
        )
        expiring_later = db_ops.create_visa(
            db_session,
            user_id=user.telegram_id,
            country="Thailand",
            visa_type="Tourist",
            arrival_date=date.today(),
            expiry_date=date.today() + timedelta(days=20),  # Expires in 20 days
            status="active"
        )

        # Get visas expiring within 7 days
        visas = db_ops.get_expiring_visas(db_session, days_threshold=7)

        assert len(visas) == 1
        assert visas[0].id == expiring_soon.id

    def test_update_visa_status(self, db_session, sample_user_data):
        """Test updating visa status."""
        user = db_ops.create_user(db_session, **sample_user_data)
        visa = db_ops.create_visa(
            db_session,
            user_id=user.telegram_id,
            country="Indonesia",
            visa_type="B211A",
            arrival_date=date.today(),
            expiry_date=date.today() + timedelta(days=60),
            status="pending"
        )

        updated_visa = db_ops.update_visa_status(db_session, visa.id, "active")

        assert updated_visa.status == "active"


@pytest.mark.unit
@pytest.mark.db
class TestVisaExtensionOperations:
    """Test suite for VisaExtension CRUD operations."""

    def test_create_visa_extension(self, db_session, sample_user_data):
        """Test creating a visa extension record."""
        user = db_ops.create_user(db_session, **sample_user_data)
        visa = db_ops.create_visa(
            db_session,
            user_id=user.telegram_id,
            country="Indonesia",
            visa_type="B211A",
            arrival_date=date.today(),
            expiry_date=date.today() + timedelta(days=60),
            status="active"
        )

        extension = db_ops.create_visa_extension(
            session=db_session,
            visa_id=visa.id,
            extension_number=1,
            previous_expiry=visa.expiry_date,
            new_expiry=visa.expiry_date + timedelta(days=30),
            application_id="EXT123456",
            payment_url="https://payment.example.com/123",
            status="pending"
        )

        assert extension.visa_id == visa.id
        assert extension.extension_number == 1
        assert extension.status == "pending"

    def test_get_visa_extensions(self, db_session, sample_user_data):
        """Test retrieving all extensions for a visa."""
        user = db_ops.create_user(db_session, **sample_user_data)
        visa = db_ops.create_visa(
            db_session,
            user_id=user.telegram_id,
            country="Indonesia",
            visa_type="B211A",
            arrival_date=date.today(),
            expiry_date=date.today() + timedelta(days=60),
            status="active"
        )

        # Create multiple extensions
        ext1 = db_ops.create_visa_extension(
            db_session,
            visa_id=visa.id,
            extension_number=1,
            previous_expiry=visa.expiry_date,
            new_expiry=visa.expiry_date + timedelta(days=30),
            status="completed"
        )
        ext2 = db_ops.create_visa_extension(
            db_session,
            visa_id=visa.id,
            extension_number=2,
            previous_expiry=visa.expiry_date + timedelta(days=30),
            new_expiry=visa.expiry_date + timedelta(days=60),
            status="pending"
        )

        extensions = db_ops.get_visa_extensions(db_session, visa.id)

        assert len(extensions) == 2
        assert extensions[0].extension_number == 1
        assert extensions[1].extension_number == 2


@pytest.mark.unit
@pytest.mark.db
class TestGroupApplicationOperations:
    """Test suite for GroupApplication CRUD operations."""

    def test_create_group_application(self, db_session, sample_user_data):
        """Test creating a group application."""
        user = db_ops.create_user(db_session, **sample_user_data)

        group = db_ops.create_group_application(
            session=db_session,
            organizer_id=user.telegram_id,
            participant_count=3,
            country="Indonesia",
            visa_type="B211A"
        )

        assert group.organizer_id == user.telegram_id
        assert group.participant_count == 3
        assert group.country == "Indonesia"
        assert group.status == "pending"

    def test_get_group_application(self, db_session, sample_user_data):
        """Test retrieving a group application by ID."""
        user = db_ops.create_user(db_session, **sample_user_data)
        created_group = db_ops.create_group_application(
            db_session,
            organizer_id=user.telegram_id,
            participant_count=2,
            country="Indonesia",
            visa_type="B211A"
        )

        retrieved_group = db_ops.get_group_application(db_session, created_group.group_id)

        assert retrieved_group is not None
        assert retrieved_group.group_id == created_group.group_id

    def test_add_group_participant(self, db_session, sample_user_data, sample_passport_data):
        """Test adding a participant to a group application."""
        user = db_ops.create_user(db_session, **sample_user_data)
        passport = db_ops.create_passport_data(
            db_session,
            user.telegram_id,
            **sample_passport_data
        )
        group = db_ops.create_group_application(
            db_session,
            organizer_id=user.telegram_id,
            participant_count=2,
            country="Indonesia",
            visa_type="B211A"
        )

        participant = db_ops.add_group_participant(
            session=db_session,
            group_id=group.group_id,
            passport_data_id=passport.id
        )

        assert participant.group_id == group.group_id
        assert participant.passport_data_id == passport.id

    def test_get_group_participants(self, db_session, sample_user_data, sample_passport_data):
        """Test retrieving all participants in a group."""
        user = db_ops.create_user(db_session, **sample_user_data)
        group = db_ops.create_group_application(
            db_session,
            organizer_id=user.telegram_id,
            participant_count=2,
            country="Indonesia",
            visa_type="B211A"
        )

        # Add participants
        passport1 = db_ops.create_passport_data(
            db_session,
            user.telegram_id,
            **sample_passport_data
        )
        passport2_data = sample_passport_data.copy()
        passport2_data["passport_number"] = "987654321"
        passport2_data["full_name"] = "PETROV PETR"

        # Create second user for second passport
        user2 = db_ops.create_user(
            db_session,
            telegram_id=987654321,
            username="test_user2",
            language="en"
        )
        passport2 = db_ops.create_passport_data(
            db_session,
            user2.telegram_id,
            **passport2_data
        )

        db_ops.add_group_participant(db_session, group.group_id, passport1.id)
        db_ops.add_group_participant(db_session, group.group_id, passport2.id)

        participants = db_ops.get_group_participants(db_session, group.group_id)

        assert len(participants) == 2

"""Integration tests for database CRUD operations."""
import pytest
from datetime import datetime, date, timezone
from sqlalchemy import select

from src.models import User, Participant, Visa, Document, Event, Localization
from src.database.session import SessionManager
from src.database.config import get_database_url


@pytest.mark.integration
@pytest.mark.asyncio
async def test_create_and_retrieve_user():
    """Test creating and retrieving a user."""
    # Use test database URL from environment or fallback
    try:
        db_url = get_database_url()
    except ValueError:
        pytest.skip("DATABASE_URL not set")

    manager = SessionManager(db_url)

    try:
        async with manager.get_session() as session:
            # Create a user
            user = User(
                telegram_id="123456789",
                language="en"
            )
            session.add(user)
            await session.commit()
            await session.refresh(user)

            # Retrieve the user
            result = await session.execute(
                select(User).where(User.telegram_id == "123456789")
            )
            retrieved_user = result.scalar_one_or_none()

            assert retrieved_user is not None
            assert retrieved_user.telegram_id == "123456789"
            assert retrieved_user.language == "en"
            assert retrieved_user.id is not None

            # Cleanup
            await session.delete(retrieved_user)
            await session.commit()

    finally:
        await manager.close()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_user_participants_relationship():
    """Test creating a user with associated participants."""
    try:
        db_url = get_database_url()
    except ValueError:
        pytest.skip("DATABASE_URL not set")

    manager = SessionManager(db_url)

    try:
        async with manager.get_session() as session:
            # Create a user
            user = User(
                telegram_id="987654321",
                language="ru"
            )
            session.add(user)
            await session.flush()

            # Create participants for the user
            participant1 = Participant(
                user_id=user.id,
                name="Ivan",
                surname="Petrov",
                nationality="Russian"
            )
            participant2 = Participant(
                user_id=user.id,
                name="Maria",
                surname="Ivanova",
                nationality="Russian"
            )
            session.add(participant1)
            session.add(participant2)
            await session.commit()

            # Retrieve user with participants
            result = await session.execute(
                select(User).where(User.telegram_id == "987654321")
            )
            retrieved_user = result.scalar_one_or_none()

            assert retrieved_user is not None
            # Note: We'd need to configure relationship to access participants directly
            # For now, just verify participants exist
            participant_result = await session.execute(
                select(Participant).where(Participant.user_id == retrieved_user.id)
            )
            participants = participant_result.scalars().all()

            assert len(participants) == 2
            assert participants[0].name == "Ivan"
            assert participants[1].name == "Maria"

            # Cleanup
            for p in participants:
                await session.delete(p)
            await session.delete(retrieved_user)
            await session.commit()

    finally:
        await manager.close()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_participant_visa_relationship():
    """Test creating a participant with associated visa."""
    try:
        db_url = get_database_url()
    except ValueError:
        pytest.skip("DATABASE_URL not set")

    manager = SessionManager(db_url)

    try:
        async with manager.get_session() as session:
            # Create a user
            user = User(telegram_id="111222333", language="en")
            session.add(user)
            await session.flush()

            # Create a participant
            participant = Participant(
                user_id=user.id,
                name="John",
                surname="Doe",
                nationality="American"
            )
            session.add(participant)
            await session.flush()

            # Create a visa for the participant
            visa = Visa(
                participant_id=participant.id,
                visa_type="B211A",
                status="active"
            )
            session.add(visa)
            await session.commit()

            # Retrieve visa
            result = await session.execute(
                select(Visa).where(Visa.participant_id == participant.id)
            )
            retrieved_visa = result.scalar_one_or_none()

            assert retrieved_visa is not None
            assert retrieved_visa.visa_type == "B211A"
            assert retrieved_visa.status == "active"

            # Cleanup
            await session.delete(retrieved_visa)
            await session.delete(participant)
            await session.delete(user)
            await session.commit()

    finally:
        await manager.close()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_event_logging():
    """Test creating and retrieving events."""
    try:
        db_url = get_database_url()
    except ValueError:
        pytest.skip("DATABASE_URL not set")

    manager = SessionManager(db_url)

    try:
        async with manager.get_session() as session:
            # Create a user
            user = User(telegram_id="444555666", language="en")
            session.add(user)
            await session.flush()

            # Create an event
            event = Event(
                user_id=user.id,
                event_type="visa_check",
                event_data={"visa_id": "ABC123", "status": "valid"}
            )
            session.add(event)
            await session.commit()

            # Retrieve event
            result = await session.execute(
                select(Event).where(Event.user_id == user.id)
            )
            retrieved_event = result.scalar_one_or_none()

            assert retrieved_event is not None
            assert retrieved_event.event_type == "visa_check"
            assert retrieved_event.event_data == {"visa_id": "ABC123", "status": "valid"}

            # Cleanup
            await session.delete(retrieved_event)
            await session.delete(user)
            await session.commit()

    finally:
        await manager.close()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_localization():
    """Test creating and retrieving localizations."""
    try:
        db_url = get_database_url()
    except ValueError:
        pytest.skip("DATABASE_URL not set")

    manager = SessionManager(db_url)

    try:
        async with manager.get_session() as session:
            # Create localizations
            loc_en = Localization(
                key="welcome_message",
                lang="en",
                text="Welcome to Bali Visa Bot!"
            )
            loc_ru = Localization(
                key="welcome_message",
                lang="ru",
                text="Добро пожаловать в Bali Visa Bot!"
            )
            session.add(loc_en)
            session.add(loc_ru)
            await session.commit()

            # Retrieve English localization
            result = await session.execute(
                select(Localization).where(
                    Localization.key == "welcome_message",
                    Localization.lang == "en"
                )
            )
            retrieved_loc = result.scalar_one_or_none()

            assert retrieved_loc is not None
            assert retrieved_loc.text == "Welcome to Bali Visa Bot!"

            # Retrieve Russian localization
            result = await session.execute(
                select(Localization).where(
                    Localization.key == "welcome_message",
                    Localization.lang == "ru"
                )
            )
            retrieved_loc_ru = result.scalar_one_or_none()

            assert retrieved_loc_ru is not None
            assert retrieved_loc_ru.text == "Добро пожаловать в Bali Visa Bot!"

            # Cleanup
            await session.delete(retrieved_loc)
            await session.delete(retrieved_loc_ru)
            await session.commit()

    finally:
        await manager.close()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_document_creation():
    """Test creating and retrieving documents."""
    try:
        db_url = get_database_url()
    except ValueError:
        pytest.skip("DATABASE_URL not set")

    manager = SessionManager(db_url)

    try:
        async with manager.get_session() as session:
            # Create a user and participant
            user = User(telegram_id="777888999", language="en")
            session.add(user)
            await session.flush()

            participant = Participant(
                user_id=user.id,
                name="Test",
                surname="User"
            )
            session.add(participant)
            await session.flush()

            # Create a document
            document = Document(
                participant_id=participant.id,
                document_type="passport",
                file_url="https://example.com/passport.jpg",
                file_size_bytes=1024000
            )
            session.add(document)
            await session.commit()

            # Retrieve document
            result = await session.execute(
                select(Document).where(Document.participant_id == participant.id)
            )
            retrieved_doc = result.scalar_one_or_none()

            assert retrieved_doc is not None
            assert retrieved_doc.document_type == "passport"
            assert retrieved_doc.file_url == "https://example.com/passport.jpg"
            assert retrieved_doc.file_size_bytes == 1024000

            # Cleanup
            await session.delete(retrieved_doc)
            await session.delete(participant)
            await session.delete(user)
            await session.commit()

    finally:
        await manager.close()

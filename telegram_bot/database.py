"""
Database module for storing user data
"""
import logging
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker as async_sessionmaker

from config import DATABASE_URL

logger = logging.getLogger(__name__)

Base = declarative_base()


class User(Base):
    """User model for storing visa applicant data"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    telegram_id = Column(Integer, unique=True, nullable=False)
    telegram_username = Column(String(255), nullable=True)
    
    # e-Visa credentials
    evisa_email = Column(String(255), nullable=True)
    evisa_password = Column(String(255), nullable=True)
    
    # Document paths
    passport_photo_path = Column(String(500), nullable=True)
    user_photo_path = Column(String(500), nullable=True)
    return_ticket_path = Column(String(500), nullable=True)
    
    # Passport data (from OCR)
    passport_full_name = Column(String(255), nullable=True)
    passport_number = Column(String(50), nullable=True)
    passport_dob = Column(String(50), nullable=True)
    passport_expiry = Column(String(50), nullable=True)
    passport_nationality = Column(String(100), nullable=True)
    
    # Registration state
    registration_step = Column(String(50), default="start")
    is_registered = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Async engine and session
engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db():
    """Initialize database tables"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialized")


async def get_user(telegram_id: int) -> User | None:
    """Get user by telegram_id"""
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        return result.scalar_one_or_none()


async def create_or_update_user(telegram_id: int, **kwargs) -> User:
    """Create new user or update existing"""
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        user = result.scalar_one_or_none()
        
        if user:
            for key, value in kwargs.items():
                if hasattr(user, key):
                    setattr(user, key, value)
        else:
            user = User(telegram_id=telegram_id, **kwargs)
            session.add(user)
        
        await session.commit()
        await session.refresh(user)
        return user


async def update_user_step(telegram_id: int, step: str):
    """Update user's registration step"""
    await create_or_update_user(telegram_id, registration_step=step)


async def delete_user(telegram_id: int) -> bool:
    """Delete user and all their data from database"""
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select, delete
        
        # Check if user exists
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        user = result.scalar_one_or_none()
        
        if user:
            await session.delete(user)
            await session.commit()
            logger.info(f"Deleted user {telegram_id} from database")
            return True
        return False

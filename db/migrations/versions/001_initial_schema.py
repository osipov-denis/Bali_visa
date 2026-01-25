"""Initial database schema

Revision ID: 001
Revises:
Create Date: 2026-01-24

Creates all 7 tables for Visa Assistant Bot:
- users: Telegram user information
- passport_data: OCR-scanned passport details
- visas: Visa applications and statuses
- visa_extensions: Extension requests (max 4 per visa)
- visa_documents: File references for tickets, photos, etc.
- group_applications: Batch visa applications for groups
- group_participants: Members of group applications
- notifications: Notification audit trail
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Users table
    op.create_table(
        'users',
        sa.Column('telegram_id', sa.BigInteger(), nullable=False),
        sa.Column('username', sa.String(length=255), nullable=True),
        sa.Column('language', sa.String(length=2), nullable=False, server_default='ru'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('telegram_id')
    )
    op.create_index('idx_users_created_at', 'users', ['created_at'])

    # Passport data table
    op.create_table(
        'passport_data',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.BigInteger(), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=False),
        sa.Column('passport_number', sa.String(length=50), nullable=False),
        sa.Column('birth_date', sa.Date(), nullable=False),
        sa.Column('nationality', sa.String(length=3), nullable=False),
        sa.Column('gender', sa.String(length=1), nullable=False),
        sa.Column('passport_expiry', sa.Date(), nullable=False),
        sa.Column('passport_photo_file_id', sa.String(length=255), nullable=True),
        sa.Column('ocr_confidence', sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.telegram_id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_passport_user', 'passport_data', ['user_id'])
    op.create_index('idx_passport_number', 'passport_data', ['passport_number'])

    # Visas table
    op.create_table(
        'visas',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.BigInteger(), nullable=False),
        sa.Column('passport_data_id', sa.Integer(), nullable=True),
        sa.Column('country_code', sa.String(length=2), nullable=False),
        sa.Column('visa_type', sa.String(length=50), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('application_id', sa.String(length=100), nullable=True),
        sa.Column('issue_date', sa.Date(), nullable=True),
        sa.Column('expiry_date', sa.Date(), nullable=True),
        sa.Column('email', sa.String(length=255), nullable=True),
        sa.Column('password_encrypted', sa.Text(), nullable=True),
        sa.Column('payment_status', sa.String(length=20), nullable=False, server_default='pending'),
        sa.Column('payment_link', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.telegram_id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['passport_data_id'], ['passport_data.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_visas_user', 'visas', ['user_id'])
    op.create_index('idx_visas_status', 'visas', ['status'])
    op.create_index('idx_visas_expiry', 'visas', ['expiry_date'], postgresql_where=sa.text("status = 'active'"))

    # Visa extensions table
    op.create_table(
        'visa_extensions',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('visa_id', sa.Integer(), nullable=False),
        sa.Column('extension_number', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('new_expiry_date', sa.Date(), nullable=True),
        sa.Column('ticket_file_id', sa.String(length=255), nullable=True),
        sa.Column('payment_status', sa.String(length=20), nullable=False, server_default='pending'),
        sa.Column('payment_link', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['visa_id'], ['visas.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('visa_id', 'extension_number', name='unique_extension_per_visa')
    )
    op.create_index('idx_extensions_visa', 'visa_extensions', ['visa_id'])
    op.create_index('idx_extensions_status', 'visa_extensions', ['status'])

    # Visa documents table
    op.create_table(
        'visa_documents',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('visa_id', sa.Integer(), nullable=False),
        sa.Column('document_type', sa.String(length=50), nullable=False),
        sa.Column('file_id', sa.String(length=255), nullable=False),
        sa.Column('file_size', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['visa_id'], ['visas.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_documents_visa', 'visa_documents', ['visa_id'])

    # Group applications table
    op.create_table(
        'group_applications',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('group_id', postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text('gen_random_uuid()')),
        sa.Column('created_by_user_id', sa.BigInteger(), nullable=True),
        sa.Column('participant_count', sa.Integer(), nullable=False),
        sa.Column('total_cost', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('payment_status', sa.String(length=20), nullable=False, server_default='pending'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.telegram_id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('group_id')
    )
    op.create_index('idx_groups_creator', 'group_applications', ['created_by_user_id'])

    # Group participants table
    op.create_table(
        'group_participants',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('group_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('passport_data_id', sa.Integer(), nullable=True),
        sa.Column('visa_id', sa.Integer(), nullable=True),
        sa.Column('participant_number', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['group_id'], ['group_applications.group_id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['passport_data_id'], ['passport_data.id']),
        sa.ForeignKeyConstraint(['visa_id'], ['visas.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('group_id', 'participant_number', name='unique_participant_in_group')
    )
    op.create_index('idx_participants_group', 'group_participants', ['group_id'])

    # Notifications table
    op.create_table(
        'notifications',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.BigInteger(), nullable=True),
        sa.Column('visa_id', sa.Integer(), nullable=True),
        sa.Column('notification_type', sa.String(length=50), nullable=False),
        sa.Column('sent_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('acknowledged', sa.Boolean(), nullable=False, server_default='false'),
        sa.ForeignKeyConstraint(['user_id'], ['users.telegram_id']),
        sa.ForeignKeyConstraint(['visa_id'], ['visas.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_notifications_user', 'notifications', ['user_id'])
    op.create_index('idx_notifications_sent', 'notifications', ['sent_at'])


def downgrade() -> None:
    # Drop tables in reverse order (respecting foreign key constraints)
    op.drop_table('notifications')
    op.drop_table('group_participants')
    op.drop_table('group_applications')
    op.drop_table('visa_documents')
    op.drop_table('visa_extensions')
    op.drop_table('visas')
    op.drop_table('passport_data')
    op.drop_table('users')

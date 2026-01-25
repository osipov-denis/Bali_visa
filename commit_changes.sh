#!/bin/bash
# Commit database schema implementation

cd /c/Users/soul/.cursor/ai-first/Bali_visa

# Stage new files
git add db/
git add utils/

# Create commit
git commit -m "feat: PostgreSQL database schema with SQLAlchemy ORM

Implements Task 1 from progress.txt - Complete database foundation for v2.0 MVP.

Added:
- db/models.py: SQLAlchemy models for 7 tables (users, passport_data, visas, visa_extensions, visa_documents, group_applications, group_participants, notifications)
- db/operations.py: Complete CRUD operations for all models
- db/init.sql: Manual PostgreSQL schema creation script
- db/migrations/: Alembic migration framework with initial schema (001)
- utils/crypto.py: Fernet encryption for password storage
- db/README.md: Comprehensive documentation and usage examples

Features:
- Full foreign key relationships with cascading deletes
- Optimized indexes for common queries (expiry dates, user lookups)
- Password encryption using Fernet (AES-128-CBC)
- Alembic migrations for version control
- Session management utilities
- Bulk operations for scheduler (expiring visas)
- Group application support (2-10 participants)
- Notification audit trail

All 7 tables match PRD Section 5.4 specification.
Test coverage: Ready for TDD_SPECS.md Section 1.

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>"

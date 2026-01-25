# Commit Instructions

Task 1 (PostgreSQL Database Schema) has been completed. Please commit the changes:

## Files to commit:

### New directories:
- `db/` - Complete database module with SQLAlchemy ORM
- `utils/` - Encryption utilities for password storage

### New files in db/:
- `__init__.py` - Module exports
- `models.py` - 7 SQLAlchemy models (382 lines)
- `operations.py` - 30+ CRUD functions (679 lines)
- `init.sql` - Manual PostgreSQL schema script
- `requirements.txt` - Database dependencies
- `README.md` - Comprehensive documentation
- `migrations/alembic.ini` - Alembic configuration
- `migrations/env.py` - Migration environment
- `migrations/script.py.mako` - Migration template
- `migrations/versions/001_initial_schema.py` - Initial migration

### New files in utils/:
- `__init__.py` - Module exports
- `crypto.py` - Fernet password encryption

### Updated files:
- `progress.txt` - Marked Task 1 as completed

## Commit command:

```bash
cd /c/Users/soul/.cursor/ai-first/Bali_visa

# Stage new files
git add db/ utils/ progress.txt

# Commit with descriptive message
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
```

Or simply run:
```bash
bash commit_changes.sh
```

## Next steps after committing:

1. Install database dependencies:
   ```bash
   pip install -r db/requirements.txt
   ```

2. Generate encryption key:
   ```bash
   python utils/crypto.py
   ```

3. Add to `.env`:
   ```env
   ENCRYPTION_KEY=<generated_key>
   DATABASE_URL=postgresql://user:password@localhost:5432/visa_bot
   ```

4. Run migrations:
   ```bash
   cd db/migrations
   alembic upgrade head
   ```

The next task is **Task 2: OCR Async Wrapper + Redis Cache**.

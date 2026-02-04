# Database Setup Guide

This guide covers setting up and managing the database for the Bali Visa Bot project.

## Table of Contents

- [Quick Start](#quick-start)
- [Database Schema](#database-schema)
- [Running Tests](#running-tests)
- [Migration Commands](#migration-commands)
- [Connection Pooling](#connection-pooling)
- [Troubleshooting](#troubleshooting)

## Quick Start

### Prerequisites

- Docker and Docker Compose (for local development)
- PostgreSQL 14+ (or use Docker)
- Python 3.12+
- Virtual environment

### 1. Start Database with Docker

The easiest way to get started is using Docker Compose:

```bash
# Start PostgreSQL and Redis
docker-compose up -d postgres redis

# Verify containers are running
docker-compose ps
```

This will start:
- PostgreSQL on port 5432
- Redis on port 6379

### 2. Configure Environment Variables

Copy the example environment file and configure it:

```bash
cp config/.env.example config/.env
```

Edit `config/.env` and set your values:

```env
DATABASE_URL=postgresql+asyncpg://bali_visa:bali_visa_dev@localhost:5432/bali_visa_dev
TEST_DATABASE_URL=sqlite+aiosqlite:///:memory:
REDIS_URL=redis://localhost:6379/0
EVISA_EMAIL=your_email@example.com
EVISA_PASSWORD=your_password
TELEGRAM_BOT_TOKEN=your_bot_token
LOG_LEVEL=INFO
```

### 3. Run Database Migrations

Apply the database schema:

```bash
# Run all migrations
alembic upgrade head

# Check migration status
alembic current

# View migration history
alembic history
```

### 4. Verify Database Connection

```bash
# Run tests to verify database setup
pytest tests/database/ -v
```

## Database Schema

The database consists of 6 main tables:

### 1. Users

Stores Telegram bot user information.

```python
- id: Integer (Primary Key)
- telegram_id: String(255) (Unique, Indexed)
- language: String(2) (Default: 'en')
- last_active: DateTime(timezone=True)
- created_at: DateTime(timezone=True)
- updated_at: DateTime(timezone=True)
```

**Relationships:**
- Has many Participants
- Has many Events

### 2. Participants

Stores visa applicant information.

```python
- id: Integer (Primary Key)
- user_id: Integer (Foreign Key -> users.id, Indexed)
- name: String(255) (Nullable)
- surname: String(255) (Nullable)
- dob: Date (Nullable)
- nationality: String(100) (Nullable)
- passport_number: String(100) (Nullable)
- passport_photo_url: String(500) (Nullable)
- evisa_email: String(255) (Nullable)
- evisa_password_encrypted: String(255) (Nullable)
- created_at: DateTime(timezone=True)
- updated_at: DateTime(timezone=True)
```

**Relationships:**
- Belongs to User
- Has many Visas
- Has many Documents

### 3. Visas

Stores Indonesian visa information.

```python
- id: Integer (Primary Key)
- participant_id: Integer (Foreign Key -> participants.id, Indexed)
- visa_type: String(100) (Nullable)
- visa_id: String(255) (Nullable)
- application_id: String(255) (Nullable)
- arrival_date: Date (Nullable)
- expiration_date: Date (Nullable)
- status: String(50) (Nullable)
- is_archived: Boolean (Default: False)
- last_checked: DateTime(timezone=True) (Nullable)
- created_at: DateTime(timezone=True)
- updated_at: DateTime(timezone=True)
```

**Relationships:**
- Belongs to Participant

### 4. Documents

Stores participant document information.

```python
- id: Integer (Primary Key)
- participant_id: Integer (Foreign Key -> participants.id, Indexed)
- document_type: String(100) (Nullable)
- file_url: String(500) (Nullable)
- file_size_bytes: Integer (Nullable)
- uploaded_at: DateTime(timezone=True) (Default: now())
- created_at: DateTime(timezone=True)
- updated_at: DateTime(timezone=True)
```

**Relationships:**
- Belongs to Participant

### 5. Events

Stores bot event logs for tracking.

```python
- id: Integer (Primary Key)
- user_id: Integer (Foreign Key -> users.id, Indexed)
- participant_id: Integer (Foreign Key -> participants.id, Nullable, Indexed)
- event_type: String(100) (Nullable)
- event_data: JSON (Nullable)
- created_at: DateTime(timezone=True)
- updated_at: DateTime(timezone=True)
```

**Relationships:**
- Belongs to User
- Belongs to Participant (Optional)

### 6. Localizations

Stores localized text for internationalization.

```python
- key: String(100) (Primary Key)
- lang: String(2) (Primary Key)
- text: Text (Not Nullable)
- created_at: DateTime(timezone=True)
- updated_at: DateTime(timezone=True)
```

**Note:** Composite primary key on (key, lang)

## Entity Relationship Diagram

```
Users (1) ----< (N) Participants (1) ----< (N) Visas
   |                                  |
   |                                  |
   < (N) Events                       < (N) Documents

Localizations (independent table)
```

## Running Tests

### Unit Tests

Run unit tests (no database required):

```bash
# Run all unit tests
pytest tests/models/ -v

# Run specific test file
pytest tests/models/test_user.py -v

# Run specific test
pytest tests/models/test_user.py::test_user_model_import -v
```

### Integration Tests

Integration tests require a database connection:

```bash
# Run integration tests (requires DATABASE_URL)
pytest tests/integration/ -v -m integration

# Run with coverage
pytest tests/integration/ -v -m integration --cov=src/models

# Run all database tests
pytest tests/database/ -v
```

### All Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage report
pytest tests/ -v --cov=src --cov-report=html

# Run and stop on first failure
pytest tests/ -v -x

# Run with verbose output
pytest tests/ -vv
```

### Test Fixtures

The test suite includes fixtures for sample data:

- `sample_user_data` - Sample user dictionary
- `sample_participant_data` - Sample participant dictionary
- `sample_visa_data` - Sample visa dictionary
- `sample_document_data` - Sample document dictionary
- `sample_event_data` - Sample event dictionary
- `sample_localization_data` - Sample localization dictionary

## Migration Commands

### Creating Migrations

```bash
# Create a new migration (autogenerate from models)
alembic revision --autogenerate -m "Description of changes"

# Create a blank migration
alembic revision -m "Description of changes"
```

### Applying Migrations

```bash
# Apply all migrations
alembic upgrade head

# Apply specific migration
alembic upgrade <revision_id>

# Apply one migration
alembic upgrade +1
```

### Rolling Back Migrations

```bash
# Rollback one migration
alembic downgrade -1

# Rollback to specific revision
alembic downgrade <revision_id>

# Rollback all migrations
alembic downgrade base
```

### Migration Status

```bash
# Show current version
alembic current

# Show migration history
alembic history

# Show SQL for migration (without executing)
alembic upgrade head --sql
```

### Migration Best Practices

1. **Always review autogenerate migrations** - Check that the generated SQL is correct
2. **Test migrations in development first** - Never apply untested migrations to production
3. **Use descriptive migration messages** - Helps with understanding what changed
4. **Keep migrations reversible** - Always write proper `downgrade()` functions
5. **Never modify existing migrations** - Create new ones instead

## Connection Pooling

The application uses SQLAlchemy's connection pooling for efficient database connections.

### Pool Configuration

Default pool settings (in `src/database/connection.py`):

```python
pool_size=10           # Number of persistent connections
max_overflow=20        # Additional connections when needed
pool_pre_ping=True     # Test connections before use
```

### Custom Pool Settings

You can customize pool settings in `SessionManager`:

```python
from src.database.session import SessionManager

manager = SessionManager(
    database_url="postgresql+asyncpg://...",
    pool_size=20,      # Larger pool for high-traffic scenarios
    max_overflow=40    # More overflow connections
)
```

### Pool Tuning Guidelines

- **Development**: `pool_size=5, max_overflow=10`
- **Production (low traffic)**: `pool_size=10, max_overflow=20`
- **Production (high traffic)**: `pool_size=20, max_overflow=40`

### Testing Pool Configuration

```bash
# Run connection pool tests
pytest tests/database/test_connection_pool.py -v
```

## Database Session Management

### Using SessionManager

The `SessionManager` class provides async context managers for database sessions:

```python
from src.database.session import SessionManager

# Create session manager
manager = SessionManager(database_url)

# Use session context manager
async with manager.get_session() as session:
    # Perform database operations
    result = await session.execute(select(User).where(User.id == 1))
    user = result.scalar_one_or_none()

# Use manager as async context manager
async with SessionManager(database_url) as manager:
    async with manager.get_session() as session:
        # Your database operations here
        pass
```

### Best Practices

1. **Always use context managers** - Ensures proper cleanup
2. **Keep sessions short-lived** - Don't keep sessions open longer than needed
3. **Commit explicitly** - Use `await session.commit()` to persist changes
4. **Handle errors gracefully** - Use try/except blocks for database operations

## Troubleshooting

### Connection Issues

**Problem**: "connection refused" or "host not found"

**Solutions**:
- Ensure PostgreSQL is running: `docker-compose ps`
- Check DATABASE_URL is correct
- Verify network connectivity: `ping localhost`

### Migration Errors

**Problem**: "Target database is not up to date"

**Solutions**:
- Check current version: `alembic current`
- Apply migrations: `alembic upgrade head`
- If conflicts occur, resolve manually or use: `alembic stamp head`

### Pool Exhaustion

**Problem**: "connection pool exhausted"

**Solutions**:
- Increase pool_size and max_overflow
- Check for connection leaks (unclosed sessions)
- Review application code for proper session cleanup

### Test Failures

**Problem**: Tests fail with "DATABASE_URL not set"

**Solutions**:
- Set DATABASE_URL in config/.env
- Or use TEST_DATABASE_URL (can be SQLite)
- Integration tests skip gracefully if not set

### Permission Errors

**Problem**: "permission denied for database"

**Solutions**:
- Check database user permissions
- Ensure user has CREATE, SELECT, INSERT, UPDATE, DELETE
- Verify user owns the database schema

### Async Issues

**Problem**: "object AsyncSession can't be used in 'await' expression"

**Solutions**:
- Use `async with manager.get_session() as session:`
- Don't await session_factory() directly
- Session is returned by context manager

## Additional Resources

- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/en/20/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [AsyncPG Documentation](https://magicstack.github.io/asyncpg/)

## Support

For issues or questions:
1. Check existing documentation
2. Review test files for examples
3. Check the main README.md
4. Open an issue on GitHub

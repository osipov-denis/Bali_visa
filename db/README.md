# Database Module

PostgreSQL database schema and operations for Visa Assistant Bot.

## 📁 Structure

```
db/
├── __init__.py              # Module exports
├── models.py                # SQLAlchemy models (7 tables)
├── operations.py            # CRUD operations
├── init.sql                 # Manual schema creation script
├── requirements.txt         # Database dependencies
├── README.md               # This file
└── migrations/             # Alembic migrations
    ├── alembic.ini         # Alembic configuration
    ├── env.py              # Migration environment
    ├── script.py.mako      # Migration template
    └── versions/
        └── 001_initial_schema.py  # Initial migration
```

## 📊 Database Schema

7 tables with full foreign key relationships:

1. **users** - Telegram user information
2. **passport_data** - OCR-scanned passport details
3. **visas** - Visa applications and statuses
4. **visa_extensions** - Extension requests (max 4 per visa)
5. **visa_documents** - File references (tickets, photos, customs forms)
6. **group_applications** - Batch visa applications for groups (2-10 people)
7. **group_participants** - Members of group applications
8. **notifications** - Notification audit trail (expiry reminders)

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r db/requirements.txt
```

### 2. Generate Encryption Key

```bash
python -c "from utils.crypto import generate_encryption_key; print(generate_encryption_key())"
```

Add to `.env`:
```env
ENCRYPTION_KEY=<generated_key>
DATABASE_URL=postgresql://user:password@localhost:5432/visa_bot
```

### 3. Run Migrations

```bash
# Initialize database
cd db/migrations
alembic upgrade head
```

Or use the SQL script:
```bash
psql -U user -d visa_bot -f db/init.sql
```

## 📖 Usage Examples

### Creating a User

```python
from db import create_user, get_session

session = get_session()

user = create_user(
    session=session,
    telegram_id=123456789,
    username="john_doe",
    language="ru"
)
print(f"Created user: {user.telegram_id}")
```

### Storing Passport Data (from OCR)

```python
from db import create_passport_data
from datetime import date

passport = create_passport_data(
    session=session,
    user_id=123456789,
    full_name="JOHN DOE",
    passport_number="AB1234567",
    birth_date=date(1990, 1, 15),
    nationality="USA",  # ISO 3166-1 alpha-3
    gender="M",
    passport_expiry=date(2030, 12, 31),
    passport_photo_file_id="AgACAgIAAxkB...",  # Telegram file_id
    ocr_confidence=0.92
)
```

### Creating a Visa Application

```python
from db import create_visa
from utils.crypto import encrypt_password

visa = create_visa(
    session=session,
    user_id=123456789,
    passport_data_id=passport.id,
    country_code="ID",
    visa_type="e-visa-b211a",
    status="pending",
    email="temp_email@mail.tm",
    password_encrypted=encrypt_password("secretpass123"),
    payment_link="https://payment.example.com/xyz"
)
```

### Querying Expiring Visas (for Scheduler)

```python
from db import get_expiring_visas

# Get visas expiring in next 15 days
expiring_visas = get_expiring_visas(session, days_threshold=15)

for visa in expiring_visas:
    print(f"Visa {visa.id} expires in {visa.days_remaining} days")
```

### Creating a Group Application

```python
from db import create_group_application, add_group_participant

group = create_group_application(
    session=session,
    created_by_user_id=123456789,
    participant_count=3,
    total_cost=450.00
)

# Add participants
for i in range(1, 4):
    add_group_participant(
        session=session,
        group_id=group.group_id,
        participant_number=i,
        passport_data_id=passport_ids[i-1]
    )
```

## 🔒 Password Encryption

All visa website passwords are encrypted using Fernet (AES-128-CBC).

```python
from utils.crypto import encrypt_password, decrypt_password

# Encrypt before storing
encrypted = encrypt_password("my_password")
visa.password_encrypted = encrypted

# Decrypt when needed
password = decrypt_password(visa.password_encrypted)
```

## 🔄 Alembic Migrations

### Create a New Migration

```bash
cd db/migrations
alembic revision --autogenerate -m "Add new column"
```

### Apply Migrations

```bash
alembic upgrade head
```

### Rollback Migration

```bash
alembic downgrade -1
```

### Check Current Version

```bash
alembic current
```

## 📝 Environment Variables

Required in `.env`:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/visa_bot

# Encryption (generate with: python utils/crypto.py)
ENCRYPTION_KEY=<your_fernet_key>
```

## 🧪 Testing

```python
# Example test
from db import get_engine, init_db, get_session
from db import create_user, get_user

# Initialize test database
engine = get_engine("postgresql://test:test@localhost:5432/visa_bot_test")
init_db(engine)

# Run tests
session = get_session(engine)
user = create_user(session, telegram_id=999, username="test_user")
assert get_user(session, 999).username == "test_user"
```

## 🎯 Key Features

- **Full ORM Support**: SQLAlchemy models with relationships
- **Migration Management**: Alembic for schema versioning
- **Password Encryption**: Fernet symmetric encryption
- **Cascading Deletes**: Proper foreign key constraints
- **Indexed Queries**: Optimized for common queries
- **Date Calculations**: `days_remaining` property on visas
- **UUID Support**: For group applications
- **Audit Trail**: Timestamps on all tables

## 📊 Indexes

All tables have optimized indexes for common queries:

- `users`: created_at
- `passport_data`: user_id, passport_number
- `visas`: user_id, status, expiry_date (WHERE active)
- `visa_extensions`: visa_id, status
- `visa_documents`: visa_id
- `group_applications`: created_by_user_id
- `group_participants`: group_id
- `notifications`: user_id, sent_at

## 🔍 Common Queries

See `operations.py` for full CRUD API:

- `create_user()`, `get_user()`, `update_user()`
- `create_passport_data()`, `get_passport_data()`
- `create_visa()`, `get_visa()`, `update_visa_status()`
- `get_expiring_visas()` - for scheduler notifications
- `create_visa_extension()`, `get_visa_extensions()`
- `create_group_application()`, `add_group_participant()`
- `create_notification()`, `acknowledge_notification()`

## ⚠️ Important Notes

1. **Never commit `.env`** - Add to `.gitignore`
2. **Never hardcode ENCRYPTION_KEY** - Always use environment variable
3. **Use transactions** - Pass session to operations, commit when done
4. **Connection pooling** - Use `get_session()` for each request
5. **Index maintenance** - Monitor slow queries and add indexes as needed

## 📚 Dependencies

- `sqlalchemy==2.0.25` - ORM
- `psycopg2-binary==2.9.9` - PostgreSQL driver
- `alembic==1.13.1` - Migrations
- `cryptography==41.0.7` - Password encryption

## 🎯 Next Steps

1. Install dependencies: `pip install -r db/requirements.txt`
2. Generate encryption key: `python utils/crypto.py`
3. Set environment variables in `.env`
4. Run migrations: `cd db/migrations && alembic upgrade head`
5. Test connection: `python -c "from db import get_session; print(get_session())"`

---

**Created:** 2026-01-24
**Version:** 1.0
**Status:** Production Ready ✅

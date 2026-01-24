# TDD Test Specifications

**Project:** Visa Assistant Bot
**Date:** 2026-01-24
**Purpose:** Define test requirements for Test-Driven Development approach

---

## 📋 Testing Philosophy

**Approach:** Write tests BEFORE implementation
**Coverage Target:** 60% minimum for MVP, 80% for production
**Test Types:**
- **Unit Tests** (60% of all tests) - Individual functions/classes
- **Integration Tests** (30%) - Component interactions
- **E2E Tests** (10%) - Full user flows (manual for MVP)

**Tools:**
- pytest (test runner)
- pytest-asyncio (async tests)
- pytest-cov (coverage)
- Factory Boy (test data)
- httpx (API client testing)

---

## 1. Database Module (`db/`)

### 1.1 Models Tests (`tests/unit/test_models.py`)

#### Test Suite: User Model
```python
def test_user_creation():
    """User can be created with telegram_id and username"""
    user = User(telegram_id=123456, username="testuser", language="ru")
    assert user.telegram_id == 123456
    assert user.language == "ru"
    assert user.created_at is not None

def test_user_language_default():
    """User language defaults to 'ru'"""
    user = User(telegram_id=123456)
    assert user.language == "ru"

def test_user_language_validation():
    """User language must be 'ru' or 'en'"""
    with pytest.raises(ValueError):
        User(telegram_id=123456, language="fr")
```

#### Test Suite: PassportData Model
```python
def test_passport_creation():
    """Passport data can be created with required fields"""
    passport = PassportData(
        user_id=123456,
        full_name="IVANOV IVAN",
        passport_number="123456789",
        birth_date=date(1990, 3, 15),
        nationality="RUS",
        gender="M",
        passport_expiry=date(2030, 5, 20),
        ocr_confidence=0.94
    )
    assert passport.full_name == "IVANOV IVAN"
    assert passport.ocr_confidence == 0.94

def test_passport_gender_validation():
    """Gender must be 'M' or 'F'"""
    with pytest.raises(ValueError):
        PassportData(..., gender="X")

def test_passport_number_format():
    """Passport number must be 6-20 characters"""
    with pytest.raises(ValueError):
        PassportData(..., passport_number="12345")  # Too short
```

#### Test Suite: Visa Model
```python
def test_visa_creation():
    """Visa can be created with user and passport references"""
    visa = Visa(
        user_id=123456,
        passport_data_id=1,
        country_code="ID",
        visa_type="e-visa-b211a",
        status="pending"
    )
    assert visa.status == "pending"
    assert visa.country_code == "ID"

def test_visa_days_remaining_calculation():
    """days_remaining computed correctly from expiry_date"""
    visa = Visa(
        ...,
        expiry_date=date.today() + timedelta(days=30)
    )
    assert visa.days_remaining == 30

def test_visa_password_encryption():
    """Visa password is encrypted in database"""
    visa = Visa(..., password_encrypted="plain_password")
    # Password should be encrypted using Fernet
    assert visa.password_encrypted != "plain_password"
    assert visa.password_encrypted.startswith(b"gAAAAA")  # Fernet signature
```

#### Test Suite: VisaExtension Model
```python
def test_extension_creation():
    """Extension can be created with visa reference"""
    ext = VisaExtension(
        visa_id=1,
        extension_number=1,
        status="pending",
        new_expiry_date=date.today() + timedelta(days=30)
    )
    assert ext.extension_number == 1

def test_extension_number_validation():
    """Extension number must be 1-4 (Indonesia B211A limit)"""
    with pytest.raises(ValueError):
        VisaExtension(visa_id=1, extension_number=5)

def test_unique_extension_per_visa():
    """Cannot create duplicate extension_number for same visa"""
    # First extension
    ext1 = VisaExtension(visa_id=1, extension_number=1, ...)
    db.session.add(ext1)
    db.session.commit()

    # Duplicate should fail
    ext2 = VisaExtension(visa_id=1, extension_number=1, ...)
    with pytest.raises(IntegrityError):
        db.session.add(ext2)
        db.session.commit()
```

### 1.2 Operations Tests (`tests/unit/test_operations.py`)

#### Test Suite: User CRUD
```python
async def test_create_user():
    """create_user creates new user in database"""
    user = await create_user(db, telegram_id=123456, username="test")
    assert user.id is not None
    assert user.telegram_id == 123456

async def test_get_user_by_telegram_id():
    """get_user retrieves user by telegram_id"""
    await create_user(db, telegram_id=123456)
    user = await get_user(db, telegram_id=123456)
    assert user is not None
    assert user.telegram_id == 123456

async def test_get_user_not_found():
    """get_user returns None if user doesn't exist"""
    user = await get_user(db, telegram_id=999999)
    assert user is None

async def test_update_user_language():
    """update_user can change language"""
    user = await create_user(db, telegram_id=123456, language="ru")
    updated = await update_user(db, telegram_id=123456, language="en")
    assert updated.language == "en"
```

#### Test Suite: Passport CRUD
```python
async def test_create_passport():
    """create_passport creates passport data"""
    user = await create_user(db, telegram_id=123456)
    passport = await create_passport(
        db,
        user_id=user.telegram_id,
        full_name="IVANOV IVAN",
        passport_number="123456789",
        ...
    )
    assert passport.id is not None
    assert passport.user_id == user.telegram_id

async def test_get_passport_by_user():
    """get_passport retrieves passport for user"""
    user = await create_user(db, telegram_id=123456)
    await create_passport(db, user_id=user.telegram_id, ...)
    passport = await get_passport(db, user_id=user.telegram_id)
    assert passport is not None
```

#### Test Suite: Visa CRUD
```python
async def test_create_visa():
    """create_visa creates visa record"""
    visa = await create_visa(
        db,
        user_id=123456,
        country_code="ID",
        visa_type="e-visa-b211a",
        ...
    )
    assert visa.id is not None

async def test_get_active_visas():
    """get_active_visas returns only active visas"""
    await create_visa(db, ..., status="active")
    await create_visa(db, ..., status="expired")
    active = await get_active_visas(db, user_id=123456)
    assert len(active) == 1
    assert active[0].status == "active"

async def test_get_expiring_visas():
    """get_expiring_visas returns visas expiring within threshold"""
    # Visa expiring in 10 days
    await create_visa(
        db,
        ...,
        expiry_date=date.today() + timedelta(days=10)
    )
    # Visa expiring in 30 days
    await create_visa(
        db,
        ...,
        expiry_date=date.today() + timedelta(days=30)
    )

    expiring = await get_expiring_visas(db, days_threshold=15)
    assert len(expiring) == 1  # Only the 10-day one
```

### 1.3 Migrations Tests (`tests/integration/test_migrations.py`)

```python
def test_alembic_upgrade():
    """Alembic can upgrade to head"""
    alembic_cfg = Config("alembic.ini")
    command.upgrade(alembic_cfg, "head")
    # No exceptions = success

def test_alembic_downgrade():
    """Alembic can downgrade to base"""
    alembic_cfg = Config("alembic.ini")
    command.downgrade(alembic_cfg, "base")
    # No exceptions = success

def test_migration_idempotent():
    """Running migrations twice doesn't break"""
    alembic_cfg = Config("alembic.ini")
    command.upgrade(alembic_cfg, "head")
    command.upgrade(alembic_cfg, "head")  # Second run
    # Should succeed
```

### 1.4 Encryption Tests (`tests/unit/test_crypto.py`)

```python
def test_encrypt_password():
    """encrypt_password returns encrypted string"""
    encrypted = encrypt_password("SecurePass123")
    assert encrypted != "SecurePass123"
    assert isinstance(encrypted, str)

def test_decrypt_password():
    """decrypt_password recovers original"""
    original = "SecurePass123"
    encrypted = encrypt_password(original)
    decrypted = decrypt_password(encrypted)
    assert decrypted == original

def test_encryption_different_each_time():
    """Same password encrypts to different ciphertext (IV randomization)"""
    enc1 = encrypt_password("SecurePass123")
    enc2 = encrypt_password("SecurePass123")
    assert enc1 != enc2  # Due to random IV

def test_decrypt_invalid_ciphertext():
    """decrypt_password raises error on invalid input"""
    with pytest.raises(InvalidToken):
        decrypt_password("invalid_ciphertext")
```

---

## 2. OCR Service (`services/ocr_service.py`)

### 2.1 Unit Tests (`tests/unit/test_ocr_service.py`)

```python
@pytest.mark.asyncio
async def test_scan_passport_async():
    """scan_passport_async returns OCR results"""
    result = await scan_passport_async("tests/fixtures/passport_sample.jpg")
    assert result["success"] is True
    assert "data" in result
    assert "full_name" in result["data"]

@pytest.mark.asyncio
async def test_scan_passport_async_cached():
    """Repeated scan uses Redis cache"""
    file_path = "tests/fixtures/passport_sample.jpg"

    # First call - cache miss
    with patch("redis.Redis.get", return_value=None):
        result1 = await scan_passport_async(file_path)

    # Second call - cache hit
    with patch("redis.Redis.get", return_value=json.dumps(result1)):
        result2 = await scan_passport_async(file_path)

    assert result1 == result2
    # Verify OCR engine NOT called second time
    # (mock/spy on OCR call count)

@pytest.mark.asyncio
async def test_scan_passport_async_timeout():
    """scan_passport_async raises timeout after 30s"""
    with pytest.raises(asyncio.TimeoutError):
        await scan_passport_async("/fake/path.jpg", timeout=0.01)

@pytest.mark.asyncio
async def test_scan_passport_async_invalid_file():
    """scan_passport_async returns error for invalid file"""
    result = await scan_passport_async("/nonexistent/file.jpg")
    assert result["success"] is False
    assert "error" in result

@pytest.mark.asyncio
async def test_scan_passport_pdf():
    """scan_passport_async handles PDF files"""
    result = await scan_passport_async("tests/fixtures/passport.pdf")
    assert result["success"] is True
```

### 2.2 Integration Tests (`tests/integration/test_ocr.py`)

```python
@pytest.mark.asyncio
async def test_ocr_with_redis():
    """Full OCR flow with real Redis"""
    redis_client = Redis(host="localhost", port=6379)
    file_path = "tests/fixtures/passport_sample.jpg"
    file_id = "test_file_123"

    # Clear cache
    redis_client.delete(f"ocr:{file_id}")

    # First call
    result1 = await scan_passport_async(file_path, file_id=file_id)

    # Verify cached
    cached = redis_client.get(f"ocr:{file_id}")
    assert cached is not None

    # Second call (should use cache)
    result2 = await scan_passport_async(file_path, file_id=file_id)
    assert result1 == result2

@pytest.mark.slow
@pytest.mark.asyncio
async def test_ocr_accuracy():
    """OCR achieves >85% accuracy on test set"""
    test_files = Path("tests/fixtures/passports/").glob("*.jpg")
    results = []

    for file_path in test_files:
        result = await scan_passport_async(str(file_path))
        results.append(result["success"])

    accuracy = sum(results) / len(results)
    assert accuracy >= 0.85, f"OCR accuracy {accuracy:.1%} < 85%"
```

---

## 3. eVisa API Service (`evisa-api/`)

### 3.1 API Endpoint Tests (`tests/integration/test_api.py`)

```python
@pytest.mark.asyncio
async def test_submit_visa_success(httpx_mock):
    """POST /evisa/submit returns payment URL"""
    # Mock successful automation
    httpx_mock.add_response(
        url="http://testserver/evisa/submit",
        json={
            "status": "success",
            "email": "auto_test@mail.tm",
            "password": "TestPass123",
            "application_id": "IND123456",
            "payment_url": "https://evisa.imigrasi.go.id/payment/123"
        }
    )

    async with AsyncClient(app=app, base_url="http://testserver") as client:
        response = await client.post("/evisa/submit", json={
            "full_name": "IVANOV IVAN",
            "passport_number": "123456789",
            ...
        })

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "payment_url" in data

@pytest.mark.asyncio
async def test_submit_visa_validation_error():
    """POST /evisa/submit returns 422 for invalid data"""
    async with AsyncClient(app=app, base_url="http://testserver") as client:
        response = await client.post("/evisa/submit", json={
            "full_name": "AB",  # Too short
            ...
        })

    assert response.status_code == 422
    assert "validation" in response.json()["detail"][0]["type"]

@pytest.mark.asyncio
async def test_health_check():
    """GET /health returns healthy status"""
    async with AsyncClient(app=app, base_url="http://testserver") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

@pytest.mark.asyncio
async def test_readiness_check():
    """GET /health/ready checks dependencies"""
    async with AsyncClient(app=app, base_url="http://testserver") as client:
        response = await client.get("/health/ready")

    assert response.status_code == 200
    data = response.json()
    assert "checks" in data
    assert data["checks"]["database"]["status"] == "healthy"
```

### 3.2 CAPTCHA Solver Tests (`tests/unit/test_captcha_solver.py`)

```python
@pytest.mark.asyncio
async def test_solve_recaptcha_success():
    """solve_recaptcha returns solution code"""
    with patch("twocaptcha.TwoCaptcha.recaptcha") as mock_solver:
        mock_solver.return_value = {"code": "03AGdBq2..."})

        code = await solve_recaptcha(
            site_key="6LdXXXXXXXXXXXX",
            url="https://evisa.imigrasi.go.id/login"
        )

    assert code.startswith("03AGdBq")

@pytest.mark.asyncio
async def test_solve_recaptcha_timeout():
    """solve_recaptcha times out after 60s"""
    with patch("twocaptcha.TwoCaptcha.recaptcha", side_effect=TimeoutError):
        with pytest.raises(TimeoutError):
            await solve_recaptcha(..., timeout=60)

@pytest.mark.asyncio
async def test_solve_recaptcha_invalid_key():
    """solve_recaptcha raises error for invalid API key"""
    with patch("twocaptcha.TwoCaptcha.recaptcha", side_effect=ValidationError):
        with pytest.raises(ValidationError):
            await solve_recaptcha(...)
```

### 3.3 Automation Tests (`tests/integration/test_evisa_parser.py`)

```python
@pytest.mark.slow
@pytest.mark.asyncio
async def test_full_visa_submission_flow():
    """Full automation: login → form fill → upload → payment link"""
    # This is expensive (runs real Playwright)
    # Only run in staging/pre-production

    parser = EvisaParser()
    result = await parser.run(EvisaData(
        full_name="IVANOV IVAN",
        passport_number="123456789",
        ...
    ))

    assert result["status"] == "success"
    assert "payment_url" in result
    assert "email" in result
    assert "password" in result

@pytest.mark.asyncio
async def test_login_with_wrong_credentials():
    """Login fails with incorrect credentials"""
    parser = EvisaParser()

    with pytest.raises(AuthenticationError):
        await parser.login("wrong@email.com", "WrongPassword")

@pytest.mark.asyncio
async def test_captcha_solving_integration():
    """CAPTCHA is solved automatically"""
    parser = EvisaParser()

    # Navigate to page with CAPTCHA
    await parser.goto_url("https://evisa.imigrasi.go.id/login")

    # Should solve CAPTCHA and proceed
    result = await parser.solve_captcha_and_login(...)
    assert result is True
```

---

## 4. Telegram Bot (`telegram_bot/`)

### 4.1 Handler Tests (`tests/unit/test_handlers.py`)

```python
@pytest.mark.asyncio
async def test_start_command_new_user():
    """/start creates new user and shows welcome"""
    update = MockUpdate(message=MockMessage(text="/start"))
    context = MockContext()

    await start(update, context)

    # Verify welcome message sent
    assert update.message.reply_text.called
    message = update.message.reply_text.call_args[0][0]
    assert "Welcome" in message or "Добро пожаловать" in message

@pytest.mark.asyncio
async def test_start_command_existing_user():
    """/start for existing user shows main menu"""
    # Create user first
    await create_user(db, telegram_id=123456)

    update = MockUpdate(message=MockMessage(text="/start"))
    await start(update, context)

    message = update.message.reply_text.call_args[0][0]
    assert "Welcome back" in message or "С возвращением" in message

@pytest.mark.asyncio
async def test_passport_upload_triggers_ocr():
    """Uploading passport photo triggers OCR"""
    update = MockUpdate(
        message=MockMessage(
            photo=[MockPhoto(file_id="ABC123")],
            document=None
        )
    )

    with patch("services.ocr_service.scan_passport_async") as mock_ocr:
        mock_ocr.return_value = {
            "success": True,
            "data": {"full_name": "IVANOV IVAN", ...}
        }

        await receive_passport(update, context)

    assert mock_ocr.called
    # Verify results shown to user
    assert update.message.reply_text.called

@pytest.mark.asyncio
async def test_language_selection():
    """User can select language (RU/EN)"""
    update = MockUpdate(callback_query=MockCallbackQuery(data="lang_en"))

    await select_language(update, context)

    # Verify user language updated in DB
    user = await get_user(db, telegram_id=update.effective_user.id)
    assert user.language == "en"
```

### 4.2 Conversation Flow Tests (`tests/integration/test_conversation.py`)

```python
@pytest.mark.asyncio
async def test_full_registration_flow():
    """Complete registration: start → passport → photo → ticket → confirm"""
    # Start
    update = MockUpdate(message=MockMessage(text="/start"))
    state = await start(update, context)
    assert state == WAITING_PASSPORT

    # Upload passport
    update = MockUpdate(message=MockMessage(photo=[MockPhoto(...)]))
    state = await receive_passport(update, context)
    assert state == WAITING_PHOTO

    # Upload photo
    update = MockUpdate(message=MockMessage(photo=[MockPhoto(...)]))
    state = await receive_photo(update, context)
    assert state == WAITING_TICKET

    # Upload ticket
    update = MockUpdate(message=MockMessage(document=MockDocument(...)))
    state = await receive_ticket(update, context)
    assert state == CONFIRM_DATA

    # Confirm
    update = MockUpdate(callback_query=MockCallbackQuery(data="confirm"))
    state = await confirm_data(update, context)
    assert state == ConversationHandler.END

    # Verify data saved
    user = await get_user(db, telegram_id=update.effective_user.id)
    assert user.passport_photo_file_id is not None

@pytest.mark.asyncio
async def test_batch_mode_flow():
    """Batch mode: select group → upload N passports → confirm all"""
    # Select batch mode
    update = MockUpdate(callback_query=MockCallbackQuery(data="mode_batch"))
    await select_mode(update, context)

    # Enter participant count
    update = MockUpdate(message=MockMessage(text="3"))
    await enter_participant_count(update, context)

    # Upload 3 passports
    for i in range(3):
        update = MockUpdate(message=MockMessage(photo=[MockPhoto(...)]))
        await receive_passport_batch(update, context)

    # Verify group created with 3 participants
    group = await get_group(db, created_by_user_id=update.effective_user.id)
    assert group.participant_count == 3
```

---

## 5. Scheduler Service (`scheduler/`)

### 5.1 Cron Job Tests (`tests/unit/test_scheduler.py`)

```python
@pytest.mark.asyncio
async def test_check_expiring_visas():
    """check_expiring_visas finds visas expiring soon"""
    # Create test visas
    await create_visa(db, ..., expiry_date=date.today() + timedelta(days=15))
    await create_visa(db, ..., expiry_date=date.today() + timedelta(days=7))
    await create_visa(db, ..., expiry_date=date.today() + timedelta(days=30))

    expiring = await check_expiring_visas(db)

    assert len(expiring) == 2  # 15-day and 7-day

@pytest.mark.asyncio
async def test_send_expiry_notifications():
    """send_expiry_notifications sends to correct users"""
    user = await create_user(db, telegram_id=123456)
    visa = await create_visa(
        db,
        user_id=user.telegram_id,
        expiry_date=date.today() + timedelta(days=7)
    )

    with patch("telegram.Bot.send_message") as mock_send:
        await send_expiry_notifications(db, bot)

    assert mock_send.called
    # Verify message sent to correct user
    call_args = mock_send.call_args
    assert call_args[1]["chat_id"] == user.telegram_id

@pytest.mark.asyncio
async def test_notification_not_duplicated():
    """Notification sent only once per threshold"""
    user = await create_user(db, telegram_id=123456)
    visa = await create_visa(
        db,
        user_id=user.telegram_id,
        expiry_date=date.today() + timedelta(days=15)
    )

    # Send notification
    await send_expiry_notifications(db, bot)

    # Check notification logged
    notif = await get_notification(db, visa_id=visa.id, type="expiry_15d")
    assert notif is not None

    # Try sending again - should skip
    with patch("telegram.Bot.send_message") as mock_send:
        await send_expiry_notifications(db, bot)

    assert not mock_send.called  # Already sent
```

---

## 6. E2E Tests (Manual for MVP)

### 6.1 User Journey Tests

**Test Case 1: First-time visa application**
```
Given I am a new user
When I start the bot with /start
And I select language "Russian"
And I select mode "Individual"
And I upload my passport photo
Then I see OCR results within 20 seconds
And I can confirm or edit the data

When I select country "Indonesia"
And I upload visa photo
And I upload return ticket
And I confirm submission
Then I see automation progress bar
And I receive payment link within 5 minutes
And I receive eVisa credentials (email/password)
```

**Test Case 2: Batch application (family)**
```
Given I am a registered user
When I select mode "Group"
And I enter participant count "3"
And I upload 3 passport photos
Then I see OCR results for all 3 participants
And I see summary table with all members

When I confirm all participants
And I submit application
Then I see combined payment amount ($105 = $35 × 3)
And all 3 applications are submitted
```

**Test Case 3: Visa expiry notification**
```
Given I have an active visa expiring in 14 days
When the daily cron job runs
Then I receive push notification "Visa expires in 15 days"
And I see extension option in notification

When my visa has 6 days remaining
Then I receive urgent notification "Visa expires in 7 days"

When my visa has 2 days remaining
Then I receive critical alert "URGENT: 3 days left"
```

---

## 7. Test Data Fixtures

### 7.1 Factory Definitions (`tests/factories.py`)

```python
from factory import Factory, Faker, SubFactory
from factory.alchemy import SQLAlchemyModelFactory

class UserFactory(SQLAlchemyModelFactory):
    class Meta:
        model = User
        sqlalchemy_session = db.session

    telegram_id = Faker("random_int", min=100000, max=999999)
    username = Faker("user_name")
    language = "ru"

class PassportDataFactory(SQLAlchemyModelFactory):
    class Meta:
        model = PassportData
        sqlalchemy_session = db.session

    user = SubFactory(UserFactory)
    full_name = Faker("name")
    passport_number = Faker("bothify", text="## #######")
    birth_date = Faker("date_of_birth")
    nationality = "RUS"
    gender = "M"
    passport_expiry = Faker("future_date", end_date="+10y")
    ocr_confidence = 0.94

class VisaFactory(SQLAlchemyModelFactory):
    class Meta:
        model = Visa
        sqlalchemy_session = db.session

    user = SubFactory(UserFactory)
    passport_data = SubFactory(PassportDataFactory)
    country_code = "ID"
    visa_type = "e-visa-b211a"
    status = "active"
    issue_date = Faker("past_date", start_date="-30d")
    expiry_date = Faker("future_date", end_date="+60d")
```

### 7.2 Test Fixtures (`tests/fixtures/`)

```
tests/fixtures/
├── passports/           # 10 sample passport images
│   ├── russian_01.jpg
│   ├── russian_02.jpg
│   ├── european_01.jpg
│   └── ...
├── photos/              # Visa photos
│   ├── photo_01.jpg
│   └── ...
├── tickets/             # Flight tickets (PDF)
│   ├── ticket_01.pdf
│   └── ...
└── api_responses/       # Mock API responses
    ├── evisa_success.json
    ├── evisa_error.json
    └── captcha_response.json
```

---

## 8. Coverage Requirements

### 8.1 Minimum Coverage by Module

| Module | Minimum Coverage | Critical Functions |
|--------|:----------------:|-------------------|
| `db/models.py` | 90% | Model definitions, validators |
| `db/operations.py` | 85% | CRUD operations |
| `services/ocr_service.py` | 80% | OCR async wrapper, caching |
| `evisa-api/parsers/` | 70% | Automation flows |
| `telegram_bot/handlers.py` | 70% | User interaction handlers |
| `scheduler/` | 75% | Cron jobs, notifications |
| `utils/crypto.py` | 95% | Encryption/decryption |

### 8.2 Test Execution

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run only unit tests (fast)
pytest tests/unit/ -v

# Run only integration tests
pytest tests/integration/ -v

# Run specific module tests
pytest tests/unit/test_models.py -v

# Run slow tests (marked with @pytest.mark.slow)
pytest tests/ -m slow

# Skip slow tests
pytest tests/ -m "not slow"
```

### 8.3 CI/CD Integration

```yaml
# .github/workflows/test.yml
- name: Run tests
  run: |
    pytest tests/ --cov=src --cov-report=xml --cov-report=term

- name: Upload coverage
  uses: codecov/codecov-action@v3
  with:
    files: coverage.xml
    fail_ci_if_error: true
```

---

## 9. Testing Best Practices

### 9.1 Naming Conventions
- Test files: `test_<module>.py`
- Test functions: `test_<what_it_does>()`
- Test classes: `Test<Feature>`
- Fixtures: descriptive names (`user_factory`, `db_session`)

### 9.2 Test Structure (AAA Pattern)
```python
def test_something():
    # Arrange - setup test data
    user = UserFactory()

    # Act - perform action
    result = do_something(user)

    # Assert - verify outcome
    assert result.success is True
```

### 9.3 Async Tests
```python
@pytest.mark.asyncio
async def test_async_function():
    result = await async_function()
    assert result is not None
```

### 9.4 Mocking External Services
```python
@patch("services.captcha_solver.solve_recaptcha")
async def test_with_mock_captcha(mock_solve):
    mock_solve.return_value = "03AGdBq..."
    result = await submit_visa(...)
    assert result.success is True
```

---

*Document created: 2026-01-24*
*All tests should be implemented BEFORE writing production code (TDD approach)*

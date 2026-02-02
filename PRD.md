# PRD: Bali Visa Auto-Extension Application

## Обзор проекта

**Название:** Indonesia Visa Auto-Renewal System  
**Версия:** 1.0  
**Дата:** 18 января 2026

### Цель
Создание приложения для автоматического мониторинга и продления визы в Индонезию через официальный портал e-Visa (evisa.imigrasi.go.id).

### Non-Goals

Что НЕ входит в scope текущего проекта:

- ❌ **Автоматическая оплата** - требует интеграции payment gateway и финансовых рисков
- ❌ **Мобильное приложение** - фокус на desktop automation
- ❌ **Поддержка множественных аккаунтов** в одной сессии - один пользователь за раз
- ❌ **OCR для автоматического извлечения данных** из документов - документы загружаются вручную
- ❌ **Полная автоматизация reCAPTCHA** - используем manual fallback для надежности
- ❌ **Обработка других типов виз** - только Stay Permit (B211A)
- ❌ **Интеграция с календарем** - простые уведомления без calendar sync
- ❌ **Multi-language support** - интерфейс только на русском/английском
- ❌ **Cloud deployment** в MVP - работает локально на машине пользователя
- ❌ **Web dashboard** - CLI/автоматический режим без веб-интерфейса

---

## Success Metrics

### MVP Success Criteria (Phase 1)

**Technical Performance:**
- ✅ 90%+ успешная авторизация при отсутствии CAPTCHA
- ✅ < 10 секунд на проверку статуса визы после логина
- ✅ 100% точность извлечения Expired Date из таблицы
- ✅ 0 false negatives - всегда обнаруживать визу с истечением < 15 дней

**User Success:**
- ✅ Уведомление получено минимум за 15 дней до истечения визы
- ✅ Zero false positives - не отправлять уведомления для действительных виз (> 15 дней)
- ✅ Корректное определение последней (актуальной) визы при наличии нескольких записей
- ✅ Пользователь может успешно перейти на страницу продления (EXTEND link работает)

**Reliability:**
- ✅ Graceful degradation при недоступности портала (retry mechanism)
- ✅ Полное логирование всех шагов для debugging
- ✅ Безопасное хранение credentials (не в коде, только в .env)

### Phase 2+ Success Criteria (Future)
- 95%+ успешное заполнение формы продления
- < 5 минут на полный цикл проверки и продления
- Telegram/Email уведомления доставляются в течение 1 минуты
- Scheduled checks работают стабильно 30+ дней без вмешательства

---

## Функциональные требования

### 1. Авторизация на портале

**Цель:** Автоматический вход на сайт e-Visa с учетными данными пользователя.

**URL входа:**  
```
https://evisa.imigrasi.go.id/front/login
```

**Шаги:**
1. Открыть страницу логина
2. Ввести логин (email) пользователя
3. Ввести пароль
4. Активировать чекбокс "Remember me"
5. Пройти проверку reCAPTCHA "Я не робот"
6. Нажать кнопку входа

**Конфигурация учетных данных:**
- Credentials должны быть настроены в файле `.env` (см. `.env.example` для шаблона)
- Email и пароль загружаются из переменных окружения `EVISA_EMAIL` и `EVISA_PASSWORD`

**Важно:**
- Требуется обработка reCAPTCHA (возможные решения: ручной ввод, сервисы распознавания капчи)
- Необходимо безопасное хранение учетных данных (НИКОГДА не коммитить .env файл в git)

---

### 2. Проверка статуса визы

**Цель:** Мониторинг даты истечения текущей визы и уведомление о необходимости продления.

**URL страницы:**  
```
https://evisa.imigrasi.go.id/front/applications/stay-permit
```

**Навигация:**
- MY APPLICATION → Staypermit

**Логика работы:**
1. Перейти на страницу Stay Permit
2. Найти все записи в таблице
3. Отсортировать по полю "Arrival Date" (дата прибытия)
4. Взять последнюю (самую свежую) запись
5. Извлечь значение поля "Expired Date"
6. Вычислить количество дней до истечения

**Условие уведомления:**
```
IF (Expired Date - Current Date) < 15 дней
THEN отобразить сообщение: "Необходимо продлить визу до даты: {Expired Date}"
```

**Выходные данные:**
- Статус проверки
- Количество дней до истечения
- Рекомендация к действию

---

### 3. Продление визы (Extend)

**Цель:** Автоматизация процесса продления визы.

**Предварительные проверки:**
1. **Status** записи должен быть = `"TERBIT"` (выдана)
2. В выпадающем списке **Action** должна быть доступна опция `"EXTEND"`

**Шаги выполнения:**
1. Пользователь подтверждает намерение продлить визу
2. Повторная проверка статуса записи
3. Проверка доступности опции "EXTEND" в меню Action
4. Клик по ссылке "EXTEND"
5. Переход на страницу выбора продукта для продления

**URL страницы продления (пример):**
```
https://evisa.imigrasi.go.id/front/stay-permit/product-selection/{visa-id}/{application-id}
```

**Текущий статус реализации:**  
⚠️ **Остановиться на этом шаге** — открытие страницы product-selection

---

## Технические требования

### Технологический стек (рекомендации)

| Компонент | Технология |
|-----------|------------|
| Язык | Python 3.11+ |
| Автоматизация браузера | Playwright / Selenium |
| Обработка reCAPTCHA | 2Captcha / Anti-Captcha / Ручной режим |
| Хранение данных | SQLite / JSON config |
| Уведомления | Telegram Bot / Email |
| Планировщик | APScheduler / Cron |

### Безопасность

- [ ] Хранение credentials в переменных окружения или зашифрованном файле
- [ ] Не хранить пароли в открытом виде в коде
- [ ] Логирование без sensitive data

### Обработка ошибок

- [ ] Таймауты загрузки страниц
- [ ] Изменение структуры сайта
- [ ] Неудачный логин
- [ ] Отсутствие записей в таблице
- [ ] reCAPTCHA не пройдена

---

## Структура проекта (предварительная)

```
Bali_visa/
├── PRD.md                    # Этот документ
├── config/
│   ├── config.yaml           # Конфигурация приложения
│   └── .env                  # Переменные окружения (credentials)
├── src/
│   ├── __init__.py
│   ├── main.py               # Точка входа
│   ├── auth.py               # Модуль авторизации
│   ├── visa_checker.py       # Проверка статуса визы
│   ├── visa_extender.py      # Продление визы
│   └── notifications.py      # Уведомления
├── tests/
│   └── test_visa_checker.py
├── requirements.txt
└── README.md
```

---

## User Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                        ЗАПУСК ПРИЛОЖЕНИЯ                        │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │   Авторизация на      │
                    │   evisa.imigrasi.go.id │
                    └───────────────────────┘
                                │
                    ┌───────────┴───────────┐
                    │    Капча пройдена?    │
                    └───────────┬───────────┘
                       Да │           │ Нет
                          ▼           ▼
            ┌──────────────────┐  ┌─────────────────┐
            │ Переход в        │  │ Ожидание ручного│
            │ MY APPLICATION   │  │ ввода капчи     │
            └──────────────────┘  └─────────────────┘
                    │
                    ▼
            ┌──────────────────┐
            │ Открыть StayPermit│
            └──────────────────┘
                    │
                    ▼
            ┌──────────────────────────────────┐
            │ Найти последнюю запись по        │
            │ Arrival Date                      │
            └──────────────────────────────────┘
                    │
                    ▼
            ┌──────────────────────────────────┐
            │ Проверить Expired Date           │
            │ (менее 15 дней до истечения?)    │
            └──────────────────────────────────┘
                    │
          ┌─────────┴─────────┐
          │ Да                │ Нет
          ▼                   ▼
┌──────────────────┐  ┌──────────────────────┐
│ Уведомление:     │  │ "Виза действительна" │
│ "Продлить визу   │  │ Завершение работы    │
│ до: {date}"      │  └──────────────────────┘
└──────────────────┘
          │
          ▼
┌──────────────────────────────────┐
│ Пользователь выбрал "Продлить"? │
└──────────────────────────────────┘
          │
    Да    │
          ▼
┌──────────────────────────────────┐
│ Проверка: Status = "TERBIT"      │
│ Action содержит "EXTEND"         │
└──────────────────────────────────┘
          │
          ▼
┌──────────────────────────────────┐
│ Открыть страницу                 │
│ product-selection                │
│ ⚠️ ОСТАНОВКА ЗДЕСЬ               │
└──────────────────────────────────┘
```

---

## Data Flow

```
┌─────────────┐
│ config.yaml │──┐
└─────────────┘  │
                 │  ┌─────────────┐
                 ├─▶│   .env      │
                 │  └─────────────┘
                 ▼
         ┌──────────────┐
         │   main.py    │◀── Entry point
         └──────────────┘
                 │
                 ├── Load config
                 └── Initialize modules
                 │
                 ▼
         ┌──────────────┐
         │   auth.py    │
         │ VisaAuth     │
         └──────────────┘
                 │
                 ├── Email/Password (from .env)
                 ├── Handle reCAPTCHA
                 └── Create session
                 │
                 ▼
         ┌──────────────┐
         │ E-Visa Portal│ (External)
         │evisa.imigrasi│
         └──────────────┘
                 │
                 ├── Authenticate
                 └── Return session cookies
                 │
                 ▼
         ┌──────────────┐
         │visa_checker  │
         │   .py        │
         └──────────────┘
                 │
                 ├── Navigate to /stay-permit
                 ├── Parse HTML table
                 ├── Extract latest visa record
                 └── Calculate days remaining
                 │
                 ▼
         [Expired Date < 15 days?]
                 │
          ┌──────┴──────┐
          │             │
         Yes           No
          │             │
          ▼             ▼
    ┌─────────┐   ┌─────────┐
    │visa_    │   │  Log    │
    │extender │   │ "OK"    │
    └─────────┘   └─────────┘
          │             │
          ├── Check    Exit
          │   Status
          │   ="TERBIT"
          ├── Find EXTEND
          └── Navigate to
              product-selection
                 │
                 ▼
         ┌──────────────┐
         │notifications │ (Future: Phase 3)
         │   .py        │
         └──────────────┘
                 │
          ┌──────┴──────┐
          │             │
      Telegram        Email
          │             │
          ▼             ▼
       [User]        [User]
```

**Data Models Flow:**

```python
Config (.env) → VisaAuthenticator → Session
Session → VisaChecker → VisaRecord
VisaRecord → ExpiryCalculator → Notification Decision
```

---

## Этапы разработки

### Phase 1: MVP Foundation

#### Phase 1.1: Environment Setup (5 min)
**Dependencies:** None
**Outcomes:**
- [ ] Python 3.11+ installed and verified
- [ ] Virtual environment created and activated
- [ ] Dependencies from `requirements.txt` installed
- [ ] Playwright browsers installed via `playwright install chromium`
- [ ] `.env` file created from `.env.example` template
- [ ] `config/config.yaml` verified and loaded

**Verification:**
```bash
python --version  # Returns 3.11+
playwright --version  # Command succeeds
python -c "from dotenv import load_dotenv; load_dotenv(); import os; assert os.getenv('EVISA_EMAIL')"
```

**Success Criteria:**
- All verification commands run without errors
- `.env` file contains valid email/password (not committed to git)

---

#### Phase 1.2: Data Models (10 min)
**Dependencies:** Phase 1.1
**Outcomes:**
- [ ] `src/models.py` created with dataclasses
- [ ] `VisaRecord` model: arrival_date, expired_date, status, visa_id, application_id
- [ ] `Config` model for app settings
- [ ] Type hints for all fields
- [ ] `__str__` methods for debugging

**Verification:**
```python
from src.models import VisaRecord
from datetime import datetime

visa = VisaRecord(
    arrival_date=datetime(2025, 12, 15),
    expired_date=datetime(2026, 6, 15),
    status="TERBIT",
    visa_id="V123",
    application_id="A456"
)
assert visa.status == "TERBIT"
print(visa)  # Outputs readable string
```

**Success Criteria:**
- Models import without errors
- All required fields present
- Type hints validated by mypy (if used)

---

#### Phase 1.3: Authentication Module - Setup (15 min)
**Dependencies:** Phase 1.1, 1.2
**Outcomes:**
- [ ] `src/auth.py` created with `VisaAuthenticator` class
- [ ] `__init__()` method initializes Playwright browser
- [ ] `async login(email, password)` method skeleton
- [ ] Logging configured (INFO level)
- [ ] Error handling structure (try/except with logging)
- [ ] Page load timeout set to 30 seconds

**Verification:**
```python
from src.auth import VisaAuthenticator
import asyncio

async def test():
    auth = VisaAuthenticator()
    # Should not crash
    await auth.browser.close()

asyncio.run(test())
```

**Success Criteria:**
- Module imports successfully
- Playwright browser initializes
- No syntax errors

---

#### Phase 1.4: Authentication - Login Flow (15 min)
**Dependencies:** Phase 1.3
**Outcomes:**
- [ ] Navigate to `https://evisa.imigrasi.go.id/front/login`
- [ ] Fill email input field
- [ ] Fill password input field
- [ ] Check "Remember me" checkbox
- [ ] Detect reCAPTCHA presence
- [ ] Pause for manual CAPTCHA solving (print message to console)
- [ ] Wait for successful login redirect

**Verification:**
```python
# Manual test - run main.py
# Expected: Browser opens, fills fields, waits for CAPTCHA
# User solves CAPTCHA manually
# Script proceeds after successful login
```

**Acceptance Criteria (BDD):**
```gherkin
Scenario: Successful login without CAPTCHA
  Given the e-Visa portal login page is loaded
  When I provide valid email and password
  And there is no CAPTCHA challenge
  Then I should be redirected to the dashboard
  And session cookies should be stored

Scenario: Login with manual CAPTCHA
  Given the e-Visa portal login page is loaded
  When I provide valid email and password
  And reCAPTCHA is present
  Then the script should pause
  And display message "Please solve CAPTCHA manually"
  And wait for user to complete CAPTCHA
  And proceed after successful authentication
```

**Success Criteria:**
- Login page loads within 10 seconds
- Email/password fields filled correctly
- Script waits for manual CAPTCHA completion
- Successfully logged in after CAPTCHA solved

---

#### Phase 1.5: Visa Checker - Table Parsing (15 min)
**Dependencies:** Phase 1.4
**Outcomes:**
- [ ] `src/visa_checker.py` created with `VisaChecker` class
- [ ] Navigate to `/front/applications/stay-permit`
- [ ] Locate visa table in DOM
- [ ] Parse all table rows
- [ ] Extract: Arrival Date, Expired Date, Status, Action dropdown
- [ ] Convert dates to `datetime` objects
- [ ] Handle empty table gracefully (log warning, return None)

**Verification:**
```python
# Unit test with mock HTML
from src.visa_checker import VisaChecker

html_sample = '''
<table>
  <tr>
    <td>2025-12-15</td>
    <td>2026-06-15</td>
    <td>TERBIT</td>
  </tr>
</table>
'''
# Mock parse_table() should return VisaRecord
```

**Acceptance Criteria (BDD):**
```gherkin
Scenario: Parse table with one visa
  Given I am on the stay-permit page
  When the table contains one visa record
  Then I should extract arrival_date, expired_date, and status
  And dates should be parsed as datetime objects

Scenario: Handle empty table
  Given I am on the stay-permit page
  When the table is empty
  Then I should log a warning
  And return None without crashing
```

**Success Criteria:**
- Table parsing succeeds for valid HTML
- Dates converted to datetime correctly
- Empty table handled without errors

---

#### Phase 1.6: Visa Checker - Expiration Logic (10 min)
**Dependencies:** Phase 1.5
**Outcomes:**
- [ ] `calculate_days_remaining(expired_date)` function
- [ ] Returns integer days until expiration
- [ ] Negative values for expired visas
- [ ] Compare with threshold (15 days from config)
- [ ] Return boolean `should_notify`

**Verification:**
```python
from datetime import datetime, timedelta
from src.visa_checker import calculate_days_remaining

# Test case 1: Expires in 10 days
expired_date = datetime.now() + timedelta(days=10)
days = calculate_days_remaining(expired_date)
assert days == 10

# Test case 2: Already expired
expired_date = datetime.now() - timedelta(days=5)
days = calculate_days_remaining(expired_date)
assert days == -5
```

**Acceptance Criteria (BDD):**
```gherkin
Scenario: Visa expiring in 10 days
  Given the expired_date is 10 days from now
  When I calculate days remaining
  Then it should return 10
  And should_notify should be True (10 < 15)

Scenario: Visa valid for 30 days
  Given the expired_date is 30 days from now
  When I calculate days remaining
  Then it should return 30
  And should_notify should be False (30 > 15)
```

**Success Criteria:**
- Calculation accurate to the day
- Threshold comparison correct
- Edge cases handled (today, yesterday, tomorrow)

---

#### Phase 1.7: Visa Checker - Latest Record Selection (10 min)
**Dependencies:** Phase 1.5
**Outcomes:**
- [ ] `get_latest_visa()` function
- [ ] Parse all visa records from table
- [ ] Sort by `arrival_date` descending
- [ ] Return most recent visa (first in sorted list)
- [ ] Handle multiple visas correctly

**Verification:**
```python
# Unit test with multiple records
visas = [
    VisaRecord(arrival_date=datetime(2024, 1, 1), ...),
    VisaRecord(arrival_date=datetime(2025, 12, 15), ...),  # Latest
    VisaRecord(arrival_date=datetime(2023, 6, 1), ...),
]
latest = get_latest_visa(visas)
assert latest.arrival_date == datetime(2025, 12, 15)
```

**Success Criteria:**
- Correctly identifies latest visa
- Handles single visa (returns it)
- Handles multiple visas (sorts correctly)

---

#### Phase 1.8: Visa Extender - Status Validation (10 min)
**Dependencies:** Phase 1.6
**Outcomes:**
- [ ] `src/visa_extender.py` created with `VisaExtender` class
- [ ] `validate_extend_eligibility(visa_record)` function
- [ ] Check `status == "TERBIT"`
- [ ] Locate Action dropdown
- [ ] Verify "EXTEND" option present
- [ ] Return boolean eligibility result

**Verification:**
```python
from src.visa_extender import validate_extend_eligibility
from src.models import VisaRecord

visa = VisaRecord(status="TERBIT", ...)
# Mock: Action dropdown contains "EXTEND"
eligible = validate_extend_eligibility(visa)
assert eligible == True

visa_invalid = VisaRecord(status="PENDING", ...)
eligible = validate_extend_eligibility(visa_invalid)
assert eligible == False
```

**Acceptance Criteria (BDD):**
```gherkin
Scenario: Valid visa for extension
  Given visa status is "TERBIT"
  And Action dropdown contains "EXTEND"
  When I validate extend eligibility
  Then it should return True

Scenario: Invalid visa status
  Given visa status is "PENDING"
  When I validate extend eligibility
  Then it should return False
  And log reason "Status is not TERBIT"
```

**Success Criteria:**
- Status check accurate
- EXTEND option detection works
- Invalid cases rejected with clear logging

---

#### Phase 1.9: Visa Extender - Navigate to Product Selection (10 min)
**Dependencies:** Phase 1.8
**Outcomes:**
- [ ] Click "EXTEND" link in Action dropdown
- [ ] Wait for navigation to product-selection page
- [ ] Verify URL matches pattern: `/stay-permit/product-selection/{visa-id}/{application-id}`
- [ ] Take screenshot for verification
- [ ] Log success message
- [ ] **STOP HERE** (do not proceed with form filling)

**Verification:**
```python
# Manual test: Run with valid expiring visa
# Expected: Browser navigates to product-selection page
# Script logs: "Successfully navigated to product selection"
# Script exits gracefully
```

**Acceptance Criteria (BDD):**
```gherkin
Scenario: Navigate to product selection
  Given I have a valid TERBIT visa
  And EXTEND option is available
  When I click the EXTEND link
  Then I should navigate to product-selection page
  And URL should contain "/product-selection/"
  And page should load within 10 seconds
```

**Success Criteria:**
- Navigation successful
- Correct URL reached
- Screenshot captured
- Script stops execution (MVP boundary)

---

#### Phase 1.10: Integration & End-to-End Testing (15 min)
**Dependencies:** Phase 1.1-1.9
**Outcomes:**
- [ ] `src/main.py` orchestrates all modules
- [ ] Full flow: Login → Check Visa → Validate → Navigate to Extend
- [ ] Comprehensive logging at each step
- [ ] Error handling for each phase
- [ ] Graceful exit on failure (don't crash)

**Verification:**
```bash
python src/main.py
# Expected output:
# [INFO] Starting Bali Visa Checker...
# [INFO] Logging in...
# [INFO] Login successful
# [INFO] Checking visa status...
# [INFO] Found visa: expires in X days
# [INFO] Navigating to extension page...
# [INFO] Successfully reached product-selection page
# [INFO] MVP Phase 1 complete - stopping here
```

**Acceptance Criteria (BDD):**
```gherkin
Scenario: Complete MVP flow
  Given I have valid credentials in .env
  When I run the main script
  Then it should login successfully
  And check visa status
  And navigate to extension page if eligible
  And log all steps clearly
  And exit gracefully

Scenario: Handle login failure
  Given I have invalid credentials
  When I run the main script
  Then it should log "Login failed"
  And exit with error code 1
  And not crash
```

**Success Criteria:**
- Full flow runs end-to-end
- All logs clear and informative
- Errors handled gracefully
- No crashes or unhandled exceptions

---

### Phase 2: Extension Automation (Future)

#### Phase 2.1: Product Selection (15 min)
- [ ] Parse available products on product-selection page
- [ ] Select appropriate product (e.g., "B211A Extension")
- [ ] Click "Next" button
- [ ] Verify navigation to form page

#### Phase 2.2: Form Automation (30 min)
- [ ] Fill personal information fields
- [ ] Upload required documents (passport, photo, etc.)
- [ ] Validate form before submission
- [ ] Submit form
- [ ] Handle validation errors

#### Phase 2.3: Payment Flow (20 min)
- [ ] Navigate to payment page
- [ ] Display payment instructions to user
- [ ] **Manual payment** (out of scope for automation)
- [ ] Verify payment completion

---

### Phase 3: Monitoring & Notifications (Future)

#### Phase 3.1: Scheduled Checks (15 min)
- [ ] Implement APScheduler cron job
- [ ] Run visa check every 24 hours
- [ ] Log all automated runs
- [ ] Error recovery mechanism

#### Phase 3.2: Telegram Notifications (20 min)
- [ ] Create Telegram bot
- [ ] Send notification on visa expiry < 15 days
- [ ] Include: days remaining, expiry date, action link
- [ ] Handle Telegram API errors

#### Phase 3.3: Email Notifications (20 min)
- [ ] Configure SMTP client
- [ ] Send email notification (alternative to Telegram)
- [ ] HTML email template with clear call-to-action
- [ ] Handle SMTP errors

#### Phase 3.4: History & Dashboard (30 min)
- [ ] Log all checks to SQLite database
- [ ] Create simple web dashboard (Flask)
- [ ] Display: check history, current visa status, next check time
- [ ] Export logs as CSV

---

## Риски и ограничения

| Риск | Вероятность | Влияние | Митигация |
|------|-------------|---------|-----------|
| Изменение структуры сайта | Средняя | Высокое | Регулярные проверки, адаптивные селекторы |
| Блокировка за автоматизацию | Низкая | Высокое | Использование реалистичных задержек |
| reCAPTCHA усложнение | Средняя | Среднее | Fallback на ручной режим |
| Двухфакторная аутентификация | Низкая | Среднее | Интерактивный режим |

---

## Контакты

**Владелец проекта:** Denis Osipov

---

*Документ создан: 18.01.2026*
*Последнее обновление: 01.02.2026*
*Версия: 2.0 (AI-First Modernization)*

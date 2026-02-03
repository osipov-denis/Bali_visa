# Передача работы: Telegram Bot для Bali Visa Assistant

**Дата передачи:** 03.02.2026
**От:** Denis + Claude Code
**Кому:** [Имя коллеги]
**Статус проекта:** Этап 1 в процессе (60% завершен)

---

## 📋 Краткое резюме

Начата разработка Telegram бота для мониторинга виз в Индонезии. Цель MVP v1.0:
- Онбординг с OCR-сканированием паспорта (WOW-эффект)
- Проверка статуса виз через e-Visa портал
- Архивирование виз
- Локализация RU+EN
- Menu-driven интерфейс

---

## 🎯 Текущий статус

### Что уже сделано ✅

#### 1. Документация (100%)
- ✅ `docs/TELEGRAM_BOT_DESIGN.md` - UI/UX дизайн, все экраны, state machine
- ✅ `docs/TELEGRAM_BOT_REQUIREMENTS.md` - Детальные требования
- ✅ `docs/TELEGRAM_BOT_IMPLEMENTATION_PLAN.md` - Полный план реализации (10 этапов)
- ✅ `docs/TELEGRAM_BOT_BEADS_TRACKING.md` - Отслеживание через Beads issues
- ✅ `PRD.md` - Общие требования к проекту

#### 2. Beads Issues (100%)
Созданы 7 issues для отслеживания прогресса:

**Приоритет P1:**
- `Bali_visa-m61` - Этап 1: Инфраструктура (🟡 в работе)
- `Bali_visa-nhg` - Этап 2: Backend API + OCR
- `Bali_visa-5ra` - Этап 4: Онбординг
- `Bali_visa-8ws` - Этап 10: Тестирование и деплой

**Приоритет P2:**
- `Bali_visa-4k5` - Этап 3: Telegram Bot Core
- `Bali_visa-jat` - Этап 5: Главное меню и визы
- `Bali_visa-qho` - Этап 8: Настройки и локализация

#### 3. Инфраструктура (60%)
В директории `telegram_bot/`:

**Docker окружение:**
- ✅ `Dockerfile` - Python 3.11 slim
- ✅ `docker-compose.yml` - bot, postgres, redis, api
- ✅ `.dockerignore`
- ✅ `.env.example` - шаблон переменных окружения

**База данных:**
- ✅ `migrations/init.sql` - полная схема БД (6 таблиц)
  - users, participants, visas, documents, events, localization
  - Начальные данные локализации (50+ фраз RU+EN)
  - Triggers для auto-update

**Модели SQLAlchemy:**
- ✅ `src/models/base.py` - базовый класс + TimestampMixin
- ✅ `src/models/user.py` - модель User
- ✅ `src/models/participant.py` - модель Participant
- ✅ `src/models/visa.py` - модель Visa (с property methods)
- ✅ `src/models/document.py` - модель Document
- ✅ `src/models/event.py` - модель Event (audit log)
- ✅ `src/models/__init__.py` - exports

**Конфигурация:**
- ✅ `requirements.txt` - все зависимости (aiogram, FastAPI, OCR движки, etc.)

### Что нужно завершить для Этапа 1 ⏳

1. **Alembic миграции** (1-2 часа)
   - Инициализировать Alembic
   - Создать первую миграцию из моделей
   - Протестировать apply/downgrade

2. **Connection pooling** (30 мин)
   - Настроить SQLAlchemy engine с pool_size=20
   - Добавить в конфигурацию

3. **Redis setup** (30 мин)
   - Проверить docker-compose.yml (уже есть)
   - Добавить клиент Redis в utils

4. **TDD Tests** (2-3 часа)
   - `tests/conftest.py` - pytest fixtures (БД, клиенты)
   - `tests/unit/test_models.py` - тесты моделей
   - `tests/integration/test_database.py` - тесты БД подключения
   - Запустить и убедиться что все проходят

**Оценка времени для завершения Этапа 1:** 4-6 часов

---

## 📂 Структура проекта

```
Bali_visa/
├── telegram_bot/              # НОВАЯ директория для бота
│   ├── src/
│   │   ├── models/           # ✅ SQLAlchemy модели
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── user.py
│   │   │   ├── participant.py
│   │   │   ├── visa.py
│   │   │   ├── document.py
│   │   │   └── event.py
│   │   ├── routers/          # ⏳ Telegram handlers (Этап 3)
│   │   ├── middleware/       # ⏳ Middleware (Этап 3)
│   │   ├── services/         # ⏳ Business logic
│   │   ├── utils/            # ⏳ Helpers
│   │   └── api/              # ⏳ FastAPI endpoints (Этап 2)
│   ├── tests/
│   │   ├── unit/             # ⏳ Unit tests
│   │   ├── integration/      # ⏳ Integration tests
│   │   └── fixtures/         # Mock данные
│   ├── config/               # Конфигурация
│   ├── migrations/
│   │   └── init.sql          # ✅ Схема БД
│   ├── Dockerfile            # ✅
│   ├── docker-compose.yml    # ✅
│   ├── .dockerignore         # ✅
│   ├── .env.example          # ✅
│   └── requirements.txt      # ✅
│
├── docs/                      # Документация
│   ├── TELEGRAM_BOT_DESIGN.md              # ✅ UI/UX дизайн
│   ├── TELEGRAM_BOT_REQUIREMENTS.md        # ✅ Требования
│   ├── TELEGRAM_BOT_IMPLEMENTATION_PLAN.md # ✅ План реализации
│   └── TELEGRAM_BOT_BEADS_TRACKING.md      # ✅ Beads tracking
│
├── src/                       # Существующий код (интеграция)
│   ├── auth.py               # Для использования
│   └── visa_checker.py       # Для использования
│
├── HANDOFF.md                # ✅ Этот документ
└── PRD.md                    # ✅ Product Requirements

Легенда:
✅ - Готово
⏳ - В процессе / Ожидает
```

---

## 🚀 Быстрый старт

### 1. Клонирование и setup

```bash
# Клонировать репозиторий (если еще не сделано)
git clone [repository_url]
cd Bali_visa

# Проверить текущую ветку
git status
# Должна быть: brainstorm-v1

# Перейти в директорию бота
cd telegram_bot
```

### 2. Настройка окружения

```bash
# Скопировать шаблон .env
cp .env.example .env

# Отредактировать .env (ОБЯЗАТЕЛЬНО!)
# Нужно добавить:
# - TELEGRAM_BOT_TOKEN (получить от @BotFather)
# - EVISA_EMAIL и EVISA_PASSWORD (существующий аккаунт)
# - FERNET_KEY (сгенерировать: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
```

### 3. Запуск Docker окружения

```bash
# Поднять все сервисы (postgres, redis, bot, api)
docker-compose up -d

# Проверить что все запустилось
docker-compose ps

# Посмотреть логи
docker-compose logs -f bot
```

### 4. Проверка БД

```bash
# Подключиться к PostgreSQL
docker-compose exec postgres psql -U bot_user -d bali_visa_bot

# Проверить таблицы
\dt

# Проверить локализацию
SELECT * FROM localization LIMIT 5;

# Выйти
\q
```

### 5. Beads tracking

```bash
# Просмотреть все issues
bd list

# Просмотреть детали Этапа 1
bd show Bali_visa-m61

# Начать работу над Этапом 1
bd claim Bali_visa-m61

# После завершения задач - закрыть issue
bd close Bali_visa-m61 -r "Этап 1 завершен"
```

---

## 📝 Следующие шаги (приоритизировано)

### Этап 1: Завершение инфраструктуры (4-6 часов)

1. **Alembic миграции**
   ```bash
   cd telegram_bot
   alembic init alembic
   # Настроить alembic.ini и env.py
   alembic revision --autogenerate -m "Initial schema"
   alembic upgrade head
   ```

2. **Connection pooling**
   - Создать `src/database.py` с engine и session factory
   - Настроить pool_size=20, max_overflow=0

3. **Redis клиент**
   - Создать `src/utils/redis_client.py`
   - Тесты подключения

4. **TDD Tests**
   - `tests/conftest.py` - фикстуры
   - `tests/unit/test_models.py` - тесты моделей
   - `tests/integration/test_database.py` - БД
   - Запустить: `pytest tests/ -v --cov=src`

### Этап 2: Backend API + OCR Pipeline (2-3 дня)

См. детали в `docs/TELEGRAM_BOT_IMPLEMENTATION_PLAN.md`

**Ключевые задачи:**
- FastAPI приложение
- Интеграция 3 OCR движков (Tesseract, EasyOCR, PaddleOCR)
- Ensemble voting для 95%+ точности
- API endpoints
- TDD tests

**Issue:** `Bali_visa-nhg`

### Этап 3: Telegram Bot Core (1-2 дня)

**Ключевые задачи:**
- aiogram 3.x setup
- State machine FSM
- Middleware (Logging, Auth, Language)
- Роутеры

**Issue:** `Bali_visa-4k5`

---

## 🔧 Технологический стек

### Core
- **Python:** 3.11+
- **Telegram Bot:** aiogram 3.4.1
- **Backend:** FastAPI 0.109.0 + Uvicorn
- **Database:** PostgreSQL 14 + SQLAlchemy 2.0
- **State Storage:** Redis 7
- **Migrations:** Alembic

### OCR (для Этапа 2)
- Tesseract-OCR (pytesseract)
- EasyOCR
- PaddleOCR

### Security
- Fernet encryption (cryptography)
- JWT (python-jose)
- bcrypt (passlib)

### Testing
- pytest + pytest-asyncio + pytest-mock
- Coverage.py

### Infrastructure
- Docker + docker-compose
- Volume mounting для hot reload

---

## 📚 Ключевые документы (ОБЯЗАТЕЛЬНО К ПРОЧТЕНИЮ)

1. **docs/TELEGRAM_BOT_IMPLEMENTATION_PLAN.md**
   - Полный план реализации (10 этапов)
   - Технологический стек с обоснованиями
   - Риски и митигация
   - MVP Success Criteria

2. **docs/TELEGRAM_BOT_DESIGN.md**
   - UI/UX дизайн всех экранов
   - State machine диаграмма
   - Навигация
   - Breadcrumbs система

3. **docs/TELEGRAM_BOT_REQUIREMENTS.md**
   - Детальные требования
   - Решения и компромиссы
   - Разрешенные конфликты

4. **docs/TELEGRAM_BOT_BEADS_TRACKING.md**
   - Beads issues
   - Команды для управления
   - Метрики прогресса

---

## ⚠️ Важные замечания

### Критические решения

1. **Гибридная локализация**
   - Backend только английский
   - Бот хранит переводы в своей БД (таблица localization)

2. **OCR как WOW-эффект**
   - Онбординг начинается с загрузки паспорта
   - 3 движка ensemble для 95%+ точности

3. **Ввод существующих credentials**
   - НЕ создаем новые аккаунты на e-Visa
   - Пользователь вводит email + password от существующего аккаунта
   - Шифрование через Fernet

4. **Docker First Approach**
   - Вся разработка в Docker
   - Volume mounting для hot reload (БЕЗ rebuild)

5. **TDD Mandatory**
   - Каждый этап начинается с тестов
   - Завершается test-pass

### MVP Scope

**Включено в v1.0:**
- Этапы 1-5, 8, 10

**Отложено:**
- Этап 6: Управление группой → v2.0
- Этап 7: Модуль документов → v1.2
- Этап 9: Уведомления и расписание → v1.1+

---

## 🐛 Известные проблемы / TODO

1. **Нет Alembic миграций** (приоритет!)
   - init.sql создан, но Alembic не настроен
   - Нужно для версионирования схемы

2. **Нет тестов** (приоритет!)
   - Структура тестов создана, но файлы пустые
   - Нужно написать для завершения Этапа 1

3. **Нет Bot Token**
   - Нужно создать через @BotFather
   - 2 токена: dev и prod

4. **Нет e-Visa credentials**
   - Нужны для тестирования интеграции (Этап 2)

---

## 💡 Полезные команды

### Docker

```bash
# Поднять все сервисы
docker-compose up -d

# Пересобрать после изменений в Dockerfile
docker-compose up -d --build

# Посмотреть логи
docker-compose logs -f [service_name]

# Остановить все
docker-compose down

# Удалить volumes (ОСТОРОЖНО! Удалит БД)
docker-compose down -v

# Зайти в контейнер
docker-compose exec bot bash
docker-compose exec postgres psql -U bot_user -d bali_visa_bot
```

### Тестирование

```bash
# Запустить все тесты
pytest tests/ -v

# С покрытием
pytest tests/ -v --cov=src --cov-report=html

# Только unit тесты
pytest tests/unit/ -v

# Только integration тесты
pytest tests/integration/ -v
```

### Beads

```bash
# Список issues
bd list

# Детали issue
bd show Bali_visa-m61

# Claim issue (начать работу)
bd claim Bali_visa-m61

# Обновить статус
bd update Bali_visa-m61 --status in-progress

# Закрыть issue
bd close Bali_visa-m61 -r "Completed"

# Статистика
bd stats
```

### Database

```bash
# Подключиться к PostgreSQL
docker-compose exec postgres psql -U bot_user -d bali_visa_bot

# Полезные SQL команды
\dt                    # Список таблиц
\d users               # Структура таблицы users
\l                     # Список БД
\q                     # Выйти

# Backup БД
docker-compose exec postgres pg_dump -U bot_user bali_visa_bot > backup.sql

# Restore БД
docker-compose exec -T postgres psql -U bot_user bali_visa_bot < backup.sql
```

---

## 🤝 Контакты и вопросы

- **Предыдущий разработчик:** Denis
- **Документация:** `docs/` директория
- **Beads issues:** `bd list` или `docs/TELEGRAM_BOT_BEADS_TRACKING.md`

### При возникновении вопросов:

1. Проверить `docs/TELEGRAM_BOT_IMPLEMENTATION_PLAN.md`
2. Проверить `docs/TELEGRAM_BOT_REQUIREMENTS.md`
3. Посмотреть Beads issue детали: `bd show [issue_id]`
4. Проверить существующий код в `telegram_bot/src/models/`

---

## ✅ Checklist для коллеги

Перед началом работы убедитесь что:

- [ ] Клонирован репозиторий
- [ ] Изучены документы в `docs/`
- [ ] Создан `.env` файл с необходимыми переменными
- [ ] Получен Telegram Bot Token от @BotFather
- [ ] Запущен `docker-compose up -d` и все сервисы работают
- [ ] Проверено подключение к PostgreSQL
- [ ] Проверен список Beads issues: `bd list`
- [ ] Claimed Этап 1 issue: `bd claim Bali_visa-m61`

**Следующий шаг:** Завершить Этап 1 (Alembic + Tests)

---

**Дата создания:** 03.02.2026 05:00
**Версия:** 1.0
**Статус:** Готово к передаче

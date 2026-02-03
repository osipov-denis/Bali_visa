# План реализации Telegram Bot для Bali Visa Assistant

**Актуальность:** Текущая разработка (03.02.2026)
**Статус:** Утвержден и готов к реализации
**Версия:** 1.0

---

## История изменений

```
03.02.2026 04:49 - План утвержден, создан документ для отслеживания, настроены Beads issues
03.02.2026 04:02 - Обновлен план: добавлены OCR движки, TDD, Docker, mock data, обоснования стека
02.02.2026 - Создан initial high-level план для Telegram бота (Denis + Claude brainstorming)
```

---

## Контекст

Создаем Telegram бота для мониторинга виз в Индонезии. Дизайн и требования полностью проработаны в документах `TELEGRAM_BOT_DESIGN.md` и `TELEGRAM_BOT_REQUIREMENTS.md`. Бот должен работать асинхронно от всех других модулей, синхронизироваться только через БД.

---

## Цель

Реализовать MVP v1.0 Telegram бота со следующим функционалом:
- Онбординг с OCR-сканированием паспорта (WOW-эффект)
- Автоматическое создание аккаунта на e-Visa портале (ИЗМЕНЕНО: ввод существующих credentials)
- Проверка статуса виз
- Архивирование неактуальных виз
- Гибридная локализация (английский + русский)
- Menu-driven интерфейс с inline кнопками

---

## Основные этапы реализации

### Этап 1: Инфраструктура, база данных и Docker setup
**Приоритет:** 1 (Критический)
**Статус:** В работе

**Docker First Approach:** С этого этапа весь dev идет в Docker контейнерах.
**TDD Requirement:** Unit tests для моделей, integration tests для БД подключения.

**Задачи:**
- ✅ Создать `Dockerfile` для бота (Python 3.11+ slim image)
- ✅ Создать `docker-compose.yml` с сервисами (bot, postgres, redis)
- ✅ Настроить volume mounting для hot reload
- ✅ Создать `.dockerignore`
- ✅ Настроить PostgreSQL 14+ в Docker контейнере
- ✅ Разработать схему БД (users, participants, visas, documents, events, localization)
- ✅ Создать базовые модели данных (SQLAlchemy 2.0 ORM)
- ⏳ Настроить Alembic миграции
- ⏳ Настроить connection pooling (max 20 connections)
- ⏳ Настроить Redis 7 в Docker контейнере
- ⏳ Заполнить локализацию начальными данными (RU + EN)
- ⏳ Написать автотесты (DB connection, models CRUD, localization queries)

---

### Этап 2: Backend API + OCR Pipeline (КРИТИЧЕСКИЙ)
**Приоритет:** 1 (Критический - WOW-эффект)
**Статус:** Ожидает

**TDD Requirement:** Начинать с автотестов для каждой функции, завершать test-pass.

**Задачи:**

**OCR Pipeline (WOW-эффект):**
- Интегрировать 3 OCR движка из мастер-ветки:
  - Движок 1: точность ~90% (приоритетный)
  - Движок 2: точность ~90% (для кросс-проверки)
  - Движок 3: точность 70-90% (фолбек)
- Реализовать ensemble voting для суммарной точности 95%+
- Добавить логику выбора лучшего результата (confidence scoring)
- Протестировать на реальных паспортах

**Backend API:**
- Создать FastAPI приложение
- Реализовать эндпоинты согласно API contract
- Добавить проверку статуса виз через интеграцию с visa_checker.py
- Настроить JWT авторизацию
- Добавить обработку ошибок и retry логику

**Автотесты:**
- Unit tests для каждого OCR движка
- Integration tests для ensemble voting
- Mock tests для API endpoints
- Performance tests (OCR < 60 секунд)

---

### Этап 3: Telegram Bot - Core
**Приоритет:** 2 (Высокий)
**Статус:** Ожидает

**TDD Requirement:** Mock Telegram API для тестов, unit tests для state transitions.

**Задачи:**
- Настроить aiogram 3.x для работы с Telegram API
- Создать Bot token через @BotFather (dev и prod)
- Выбрать polling для dev, webhook для production
- Реализовать state machine (все states в enum)
- FSM storage: Redis (prod) / MemoryStorage (dev)
- Создать middleware:
  - LoggingMiddleware
  - AuthMiddleware
  - LanguageMiddleware
- Настроить роутеры:
  - routers/onboarding.py
  - routers/visas.py
  - routers/settings.py
  - routers/common.py

**Автотесты:**
- Mock aiogram handlers
- Test state transitions
- Test middleware chain
- Test роутеры изоляционно

---

### Этап 4: Онбординг (WOW-эффект)
**Приоритет:** 1 (Критический - первое впечатление)
**Статус:** Ожидает

**TDD Requirement:** E2E тесты для полного флоу онбординга с mock данными.

**Задачи:**
- Разработать команду /start с выбором языка
- Создать wizard онбординга (4 шага):
  1. Приветствие + выбор языка
  2. Загрузка паспорта → OCR → подтверждение данных
  3. Ввод существующих e-Visa credentials (email + password)
  4. Первая проверка визы → завершение
- Интегрировать загрузку паспорта через Telegram File API
- Подключить OCR обработку (3 движка ensemble)
- Реализовать ввод и шифрование credentials (Fernet)
- Первая проверка визы через visa_checker.py
- Экран завершения онбординга

**Автотесты:**
- Mock Telegram file download
- Mock OCR backend
- E2E тест полного онбординга
- Test ошибок (OCR timeout, invalid passport, etc.)

---

### Этап 5: Главное меню и модули виз
**Приоритет:** 2 (Высокий)
**Статус:** Ожидает

**TDD Requirement:** Integration tests для всех операций с визами через БД.

**Задачи:**

**Главное меню (динамическое):**
- Breadcrumbs: "🏠 ГЛАВНОЕ МЕНЮ"
- Language switcher
- Текущая виза card (самая срочная)
- Индикаторы: ✅ (>30 дней), ⚠️ (15-30), 🚨 (<15)
- Быстрые действия (context-aware)
- Модули: [📄 Мои визы] [⚙️ Настройки]

**Модуль "Мои визы":**
- Список всех виз (sorted by expiration date ASC)
- Для каждой визы: статус, дни до истечения, кнопки действий
- Разделение: "✅ Активные" + "📦 Архив"
- Архивные визы: collapsed по умолчанию

**Детальный просмотр визы:**
- Breadcrumbs навигация
- Полная информация о визе
- Кнопки действий
- Кнопка "📦 Архивировать"

**Архивирование виз:**
- Confirmation dialog
- UPDATE visas SET is_archived = TRUE
- Автоматическое убирание из расписания проверок
- Кнопка восстановления для archived

**Автотесты:**
- Test CRUD операций с визами
- Test фильтрация active/archived
- Test сортировка по expiration date
- Test архивирование и восстановление

---

### Этап 6: Управление группой
**Приоритет:** 3 (Низкий)
**Статус:** ОТЛОЖЕН на v2.0

**Пропускаем в MVP.** Реализация запланирована на Phase 2 (v2.0).

---

### Этап 7: Модуль документов
**Приоритет:** 3 (Низкий)
**Статус:** ОТЛОЖЕН на v1.2

**Пропускаем в MVP.** Реализация запланирована на Phase 1.2.

---

### Этап 8: Настройки и локализация
**Приоритет:** 2 (Высокий)
**Статус:** Ожидает

**TDD Requirement:** Tests для всех settings operations, тест локализации на RU+EN.

**Задачи:**

**Упрощенное меню настроек (MVP):**
- Breadcrumbs: "⚙️ НАСТРОЙКИ"
- Переключение языка (RU/EN inline кнопки)
- Toggle уведомлений
- Автопроверка виз (read-only в MVP)

**Информационные секции:**
- Помощь и FAQ
- Политика конфиденциальности

**Удаление данных:**
- Кнопка "🗑️ Удалить все мои данные"
- Confirmation dialog (требует ввода "DELETE")
- Cascade delete
- После удаления → /start

**Гибридная локализация:**
- Все тексты из таблицы localization
- Функция get_text(key, lang) в middleware
- Fallback на английский
- Coverage: минимум 50 ключевых фраз

**Автотесты:**
- Test переключения языка
- Test toggle уведомлений
- Test удаления данных (cascade)
- Test локализации (существование всех ключей)

---

### Этап 9: Уведомления и расписание
**Приоритет:** 3 (Низкий)
**Статус:** ОТЛОЖЕН на v1.1+

**Пропускаем в MVP.** APScheduler и автоматические уведомления реализуются на следующем этапе.

---

### Этап 10: Тестирование, деплой и документация (КРИТИЧЕСКИЙ!)
**Приоритет:** 1 (Критический)
**Статус:** Ожидает

**Задачи:**

**Pre-deploy Checklist:**
- Unit tests (coverage > 80%)
- Integration tests для OCR pipeline
- E2E tests для онбординга
- Performance tests (OCR < 60s, API < 1s)
- Load tests (100+ одновременных пользователей)
- Ручное тестирование (5+ реальных паспортов)
- Security audit

**Staging Environment:**
- Production-like окружение
- Отдельный Telegram bot token
- Real-world тестирование 2-3 дня

**Deployment Strategy:**
- Blue-Green Deployment
- Health checks
- Smoke tests
- Rollback plan

**Мониторинг:**
- Error rate < 1%
- Response time (API < 1s, OCR < 60s)
- OCR успешность > 90%
- Memory leaks monitoring
- Database connections

**Документация:**
- README.md (Quick start, Environment variables)
- DEPLOYMENT.md
- API.md (Swagger + пояснения)
- ARCHITECTURE.md
- RUNBOOK.md

---

## Критически важные решения

1. **Гибридная локализация** - бекенд только английский, бот хранит переводы в своей БД
2. **OCR как WOW-эффект** - онбординг начинается с загрузки паспорта, 3 движка ensemble (95%+ accuracy)
3. **Ввод существующих credentials** - вместо автосоздания аккаунтов
4. **Архивирование виз** - вместо удаления
5. **Асинхронная архитектура** - синхронизация только через БД
6. **Menu-driven UI** - inline кнопки, минимум текстовых команд
7. **Упрощенные настройки** - дефолтные значения в MVP
8. **Docker First** - вся разработка в Docker с volume mounting
9. **TDD Mandatory** - каждый этап начинается с тестов
10. **MVP Scope** - этапы 6, 7, 9 отложены на v1.2+/v2.0

---

## Технологический стек

### Core
- **Telegram Bot:** aiogram 3.x (async, FSM из коробки)
- **Backend:** FastAPI + Uvicorn (async, auto OpenAPI docs)
- **Database:** PostgreSQL 14+ (ACID, JSONB support)
- **State Storage:** Redis 7 (production) / In-memory (dev)

### OCR
- **Движок 1:** Tesseract-OCR (pytesseract)
- **Движок 2:** EasyOCR
- **Движок 3:** PaddleOCR
- **Ensemble:** Voting algorithm для 95%+ accuracy

### Security
- **Encryption:** Fernet (cryptography)
- **JWT:** python-jose
- **Passwords:** passlib[bcrypt]

### Testing
- **Framework:** pytest + pytest-asyncio + pytest-mock
- **Coverage:** coverage.py
- **Approach:** TDD (Test-Driven Development)

### Infrastructure
- **Containerization:** Docker + docker-compose
- **Migrations:** Alembic
- **Scheduler:** APScheduler (v1.1+)

---

## Риски и митигация

| Риск | Вероятность | Митигация |
|------|-------------|-----------|
| OCR нестабильность | Средняя | Ensemble из 3 движков, ручное редактирование, retry |
| E-Visa портал изменится | Высокая | Использовать visa_checker.py, мониторинг, версионирование селекторов |
| Масштабирование state storage | Низкая | Redis с TTL, distributed setup |
| Утечка credentials | Средняя | Fernet encryption, env variables, never log |
| Таймауты OCR/API | Средняя | Лимиты (60s OCR, 30s API), понятные ошибки, fallback |
| Docker на Windows | Низкая | Тестировать на WSL2, документировать проблемы |
| Деплой ломает production | Высокая | Blue-Green deployment, staging, rollback план, мониторинг |

---

## MVP v1.0 Success Criteria

✅ **Onboarding:**
- Пользователь проходит онбординг за 3 минуты
- OCR извлекает данные с точностью 90%+

✅ **Visa Management:**
- Проверка визы возвращает актуальные данные
- Архивирование визы отключает уведомления

✅ **Localization:**
- Переключение языка работает мгновенно
- Все тексты обновляются

✅ **Performance:**
- Бот обрабатывает 100+ пользователей одновременно
- OCR < 60 секунд
- API < 1 секунда latency

---

## Следующие шаги

1. ✅ Создать структуру проекта telegram_bot/
2. ✅ Настроить Docker окружение
3. ✅ Создать схему БД и модели
4. ⏳ Настроить Alembic миграции
5. ⏳ Написать тесты для моделей
6. ⏳ Реализовать Этап 2 (Backend API + OCR Pipeline)

---

## Связанные документы

- [TELEGRAM_BOT_DESIGN.md](./TELEGRAM_BOT_DESIGN.md) - UI/UX дизайн, все экраны, state machine
- [TELEGRAM_BOT_REQUIREMENTS.md](./TELEGRAM_BOT_REQUIREMENTS.md) - Детальные требования
- [PRD.md](../PRD.md) - Общие требования к проекту

---

**Последнее обновление:** 03.02.2026 04:49
**Статус:** Этап 1 в работе, остальные ожидают

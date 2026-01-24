# Visa Assistant Bot - Бот-помощник для виз

**Версия:** 2.0 (Unified MVP)
**Статус:** Подготовка к разработке
**Язык:** Python 3.12+
**Telegram:** @iozik_killer_bot

---

## 📋 Описание проекта

Telegram-бот для автоматизации подачи виз и продления виз в Индонезию, Индию, Таиланд, Вьетнам, Египет.

**Ключевые возможности:**
- ✅ **5-минутная подача** - от сканирования паспорта до ссылки на оплату
- 🤖 **OCR за 20 секунд** - автоматическое распознавание данных из паспорта
- 🔄 **Продление в 1 клик** - используем сохранённые данные
- 🔔 **Умные уведомления** - напоминания за 15/7/3 дня до истечения
- 👨‍👩‍👧‍👦 **Групповая подача** - до 10 человек за раз

---

## 🎯 Бизнес-цели

**Целевая аудитория:** Русскоязычные digital nomads (Россия, СНГ)

**Монетизация:**
- Первая виза: $0-1 (привлечение пользователей)
- Продления: $0-1 + допуслуги
- Временные билеты: $10
- Другие услуги: страховки, отели и т.д.

**Метрики успеха (8 недель):**
- 500+ пользователей
- >80% завершают подачу
- >25% платят за 2-ю услугу
- <5% ошибок в автоподаче

---

## 🏗️ Архитектура

### Сервисы

```
┌─────────────────────────────────────┐
│  Telegram Bot                       │ ← Взаимодействие с пользователями
│  (python-telegram-bot)              │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  eVisa API Service                  │ ← Автоматизация подачи
│  (FastAPI + Playwright)             │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  Scheduler Service                  │ ← Уведомления и мониторинг
│  (Cron jobs)                        │
└─────────────────────────────────────┘

┌─────────────┐  ┌─────────────┐
│ PostgreSQL  │  │   Redis     │
│ (данные)    │  │   (кеш)     │
└─────────────┘  └─────────────┘
```

### Технологии

| Компонент | Технология |
|-----------|------------|
| Язык | Python 3.12+ |
| Бот | python-telegram-bot 21.x |
| Автоматизация | Playwright 1.40+ |
| БД | PostgreSQL 15+ |
| Кеш | Redis 7+ |
| API | FastAPI 0.110+ |
| OCR | EasyOCR + Tesseract + PassportEye |
| Деплой | Docker Compose |

---

## 📁 Структура проекта

```
Bali_visa/
├── PRD.md                    # Полный PRD (English)
├── PRD_RU.md                 # TODO: Русская версия
├── CODE_INVENTORY.md         # Анализ готового кода
├── TDD_SPECS.md              # Спецификации тестов
├── progress.txt              # Журнал прогресса
│
├── src/                      # ✅ Готовые модули (v1.0)
│   ├── auth.py               # Авторизация на evisa.imigrasi.go.id
│   ├── visa_checker.py       # Проверка статуса визы
│   └── visa_extender.py      # Продление визы (85% готово)
│
├── OCR/                      # ✅ OCR модуль (90% готов) 🌟
│   └── passport_ocr.py       # 3 движка: EasyOCR, Surya, Tesseract
│
├── telegram_bot/             # ⚠️ Требует рефакторинга
│   ├── bot.py                # Скелет бота
│   ├── handlers.py           # Обработчики (старая версия)
│   └── database.py           # SQLite → нужна миграция на PostgreSQL
│
├── db/                       # ❌ TODO: Новая БД схема
├── evisa-api/                # ❌ TODO: FastAPI сервис
├── scheduler/                # ❌ TODO: Cron jobs
├── services/                 # ❌ TODO: OCR async wrapper
│
├── tests/                    # ❌ TODO: Тесты (TDD)
│   ├── unit/
│   ├── integration/
│   └── fixtures/
│
└── docker-compose.yml        # ❌ TODO: Multi-service deployment
```

---

## 🚀 Быстрый старт

### Предварительные требования

- Python 3.12+
- PostgreSQL 15+
- Redis 7+
- Docker (опционально)

### Установка

```bash
# 1. Клонируйте репозиторий
cd Bali_visa

# 2. Создайте виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate      # Windows

# 3. Установите зависимости
pip install -r requirements.txt
playwright install chromium

# 4. Настройте .env
cp .env.example .env
# Отредактируйте .env (добавьте токены, пароли)

# 5. Инициализируйте БД
alembic upgrade head

# 6. Запустите бота (когда готов)
python telegram_bot/bot.py
```

---

## 📊 Текущий статус

**Готовность:** 60% (на основе v1.0)

### ✅ Завершено (из v1.0)
- [x] OCR модуль (3 движка, 80% точность)
- [x] Авторизация на evisa.imigrasi.go.id
- [x] Проверка статуса визы
- [x] Telegram бот (скелет)
- [x] Базовая обработка паспортов

### 🚧 В работе (неделя 1)
- [ ] **Task 1:** PostgreSQL schema (7 таблиц)
- [ ] **Task 2:** OCR async wrapper + Redis
- [ ] **Task 3:** eVisa API сервис (FastAPI)

### 📝 Запланировано (недели 2-4)
- [ ] Task 4: Рефакторинг Telegram бота
- [ ] Task 5: Завершение продления виз
- [ ] Task 6: Интеграция временных билетов
- [ ] Task 7: Сервис планировщика (cron)
- [ ] Task 8: Система уведомлений
- [ ] Task 9: Docker Compose
- [ ] Task 10: CI/CD pipeline
- [ ] Task 11: Тестирование и баги

---

## 🔄 Процесс разработки (ralph-once.sh)

Используется AI-assisted разработка с помощью Claude Code:

```bash
# Запустить один цикл разработки
./ralph-once.sh

# Что происходит:
# 1. Claude читает PRD.md и progress.txt
# 2. Находит следующую незавершённую задачу
# 3. Реализует её (TDD подход)
# 4. Делает commit
# 5. Обновляет progress.txt
```

**Текущая задача:** Task 1 - PostgreSQL Database Schema

---

## 📚 Документация

| Документ | Описание |
|----------|----------|
| [PRD.md](PRD.md) | Полный Product Requirements Document (English) |
| [CODE_INVENTORY.md](CODE_INVENTORY.md) | Анализ готового кода, что можно переиспользовать |
| [TDD_SPECS.md](TDD_SPECS.md) | Спецификации тестов для всех модулей |
| [progress.txt](progress.txt) | Журнал прогресса, текущие задачи |
| [RECOMMENDATIONS.md](RECOMMENDATIONS.md) | Рекомендации (старая версия) |

---

## 🎯 MVP Цели (2-4 недели)

### Обязательные возможности

1. ✅ **Telegram бот** - регистрация, выбор языка (RU/EN)
2. ✅ **OCR паспорта** - распознавание за ≤20 сек
3. ✅ **Автоподача Индонезия** - e-Visa B211A
4. ✅ **Продление визы** - один клик с сохранёнными данными
5. ✅ **Групповая подача** - 2-10 человек
6. ✅ **Уведомления** - за 15/7/3 дня до истечения
7. ✅ **Статус визы** - дашборд с днями до истечения
8. ✅ **Управление данными** - просмотр/удаление (GDPR)
9. ✅ **Временные билеты** - интеграция dummy ticket сервиса
10. ✅ **Поддержка** - связь с визовым агентством

### За рамками MVP (v2.0+)

- ❌ Другие страны (Индия, Таиланд и т.д.) - если успеем
- ❌ Таможенная декларация
- ❌ Реферальная программа
- ❌ Платежи внутри бота
- ❌ Расширенный мониторинг (Grafana, Prometheus)
- ❌ Мобильное приложение
- ❌ Экспорт данных

---

## 🧪 Тестирование

**Подход:** Test-Driven Development (TDD)

**Покрытие:**
- Цель MVP: 60%
- Цель production: 80%

**Запуск тестов:**
```bash
# Все тесты
pytest tests/ -v

# С покрытием
pytest tests/ --cov=src --cov-report=html

# Только unit тесты
pytest tests/unit/ -v

# Только медленные тесты
pytest tests/ -m slow
```

См. [TDD_SPECS.md](TDD_SPECS.md) для полных спецификаций.

---

## 🚢 Деплой

### Docker Compose (когда готов)

```bash
# Поднять все сервисы
docker-compose up -d

# Посмотреть логи
docker-compose logs -f visa-bot

# Остановить
docker-compose down
```

### Ручной деплой (MVP)

```bash
# На VPS
ssh user@your-vps

# Установка
git clone ...
cd Bali_visa
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Настройка
cp .env.example .env
nano .env

# Запуск
python telegram_bot/bot.py
```

---

## 🤝 Команда

- **PM + Dev:** Вы (AI-assisted разработка)
- **IT Manager:** Федор
- **AI Assistant:** Claude Code

---

## 📞 Контакты

- **Telegram бот:** @iozik_killer_bot
- **Email:** osipov.denis.v@gmail.com

---

## 📝 Лицензия

Proprietary - все права защищены

---

## 🔗 Ссылки

- [evisa.imigrasi.go.id](https://evisa.imigrasi.go.id) - Официальный портал виз Индонезии
- [Playwright Docs](https://playwright.dev/python/) - Документация по автоматизации
- [python-telegram-bot](https://docs.python-telegram-bot.org/) - Документация по боту

---

*Последнее обновление: 2026-01-24*

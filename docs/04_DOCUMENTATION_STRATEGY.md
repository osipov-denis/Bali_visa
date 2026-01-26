# Стратегия Документирования: Как Хранить Знания для ИИ и Людей

## 🎯 Философия: Living Documentation

**Принцип:**
> Документация — это не артефакт, а живой организм. Она должна эволюционировать вместе с кодом и быть удобной как для ИИ, так и для людей.

**Ключевые Принципы:**

1. **Single Source of Truth** - одна версия правды
2. **Progressive Disclosure** - от простого к сложному
3. **Searchable & Linkable** - легко найти и процитировать
4. **Context-Rich** - достаточно контекста для понимания
5. **AI-Friendly** - структурированная для ИИ

---

## 📁 Структура Документации (Recommended)

### Уровень 1: Project Root (Входная Точка)

```
project/
├── README.md                    # 🎯 START HERE - 5-минутный обзор
├── QUICK_START.md              # 🚀 Запуск за 10 минут
├── ARCHITECTURE.md             # 🏗️ Архитектура (high-level)
├── CONTRIBUTING.md             # 🤝 Как контрибьютить
├── CHANGELOG.md                # 📝 История изменений (semver)
├── .claude/                    # 🤖 ИИ-specific документация
│   ├── context.md              # Контекст проекта для Claude
│   ├── coding_standards.md     # Стандарты кодирования
│   └── common_tasks.md         # Частые задачи с примерами
├── docs/                       # 📚 Глубокая документация
│   ├── 01_DEVELOPMENT_ANALYSIS.md
│   ├── 02_QUICK_START_GUIDE.md
│   ├── 03_MARKET_RESEARCH.md
│   ├── 04_DOCUMENTATION_STRATEGY.md
│   └── 05_TOKEN_OPTIMIZATION.md
└── progress.txt                # 📊 Живой трекинг прогресса
```

### Уровень 2: Module Level (Каждый Компонент)

```
telegram_bot/
├── README.md                   # Обзор модуля
├── ARCHITECTURE.md             # Архитектура бота
├── API.md                      # API reference (functions, classes)
├── TESTING.md                  # Как тестировать
├── handlers/
│   ├── README.md               # Обзор handlers
│   └── visa_application.py     # Docstrings в коде
└── tests/
    └── README.md               # Testing guide
```

---

## 📝 Шаблоны Документации

### Template 1: README.md (Project Root)

```markdown
# Project Name v2.0

**One-line description** - What does this do in 10 words?

[![Build Status](badge)](link)
[![Coverage](badge)](link)
[![License](badge)](link)

## 🎯 Quick Start (5 minutes)

\`\`\`bash
git clone ...
cp .env.example .env
docker-compose up -d
\`\`\`

**Result:** Bot running at http://localhost:8000

## 📖 Documentation

- 🚀 [Quick Start Guide](docs/02_QUICK_START_GUIDE.md)
- 🏗️ [Architecture](ARCHITECTURE.md)
- 🧪 [Testing](tests/README.md)
- 🤝 [Contributing](CONTRIBUTING.md)

## 🌟 Features

- ✅ Feature 1 with key benefit
- ✅ Feature 2 with key benefit
- ✅ Feature 3 with key benefit

## 🛠️ Tech Stack

- Python 3.12
- Telegram PTB 21.0
- PostgreSQL 16
- Docker

## 📊 Status

- **Version:** 2.0.0
- **Status:** Production Ready
- **Last Updated:** 2026-01-26

## 📄 License

MIT © [Your Name]
```

---

### Template 2: .claude/context.md (AI Context)

Это **критический файл** для работы с Claude Code!

```markdown
# Project Context for Claude

## Project Overview

**Name:** Visa Assistant Bot v2.0
**Purpose:** Automate Indonesian visa applications via Telegram
**Status:** MVP Complete, Production Ready
**Stack:** Python 3.12, Telegram PTB, PostgreSQL, Docker

## Architecture (High-Level)

\`\`\`
telegram-bot ←→ PostgreSQL
     ↓              ↓
scheduler ←→ Redis ←→ evisa-api
     ↓
notifications
\`\`\`

**Key Components:**
- telegram_bot/ - Main bot with 29 user stories
- scheduler/ - Daily visa monitoring (9:00 AM UTC)
- evisa-api/ - FastAPI service for visa submissions
- db/ - PostgreSQL schema (7 tables)
- services/ - OCR, dummy tickets

## Key Decisions & Rationale

### Why PostgreSQL over MongoDB?
- **Decision:** Use PostgreSQL
- **Reason:** ACID guarantees for visa data (money involved)
- **Trade-off:** Less flexible schema, but more reliable

### Why 3 OCR Engines?
- **Decision:** EasyOCR (primary) + Surya + Tesseract
- **Reason:** Majority voting increases accuracy to 85%+
- **Trade-off:** Slower (15-20s), but acceptable for visa use case

## Common Tasks

### Add New Bot Handler
\`\`\`bash
# 1. Add handler function in telegram_bot/handlers.py
async def my_new_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # implementation

# 2. Register in telegram_bot/bot.py
conv_handler.add_handler(MessageHandler(..., my_new_handler))

# 3. Add tests in tests/test_handlers.py
async def test_my_new_handler():
    # test implementation
\`\`\`

### Add Database Migration
\`\`\`bash
cd db
alembic revision -m "add new column"
# Edit generated file in db/migrations/versions/
alembic upgrade head
\`\`\`

## Code Conventions

- **Async/await:** Use async for I/O operations
- **Type hints:** All functions have type annotations
- **Docstrings:** Google style for public APIs
- **Error handling:** Catch specific exceptions, log with context
- **Naming:** snake_case for functions, PascalCase for classes

## Current Issues & TODO

- [ ] Add Prometheus dashboards
- [ ] Implement rate limiting for API
- [ ] Add E2E tests for bot flows
- [x] Database migrations ✅
- [x] CI/CD pipeline ✅

## Useful Context for AI

**When editing handlers.py:**
- Remember: 29 user stories (US-001 to US-029)
- All handlers are async
- Use i18n for RU/EN support (see keyboard_builders.py)

**When editing database.py:**
- Wraps db/operations.py (don't duplicate logic)
- Always use transactions for multi-table updates
- Encrypt passwords with utils/crypto.py

**When editing tests:**
- Use pytest fixtures from conftest.py
- Mock external services (OCR, eVisa API)
- Aim for 60%+ coverage (current: 65-70%)
```

---

### Template 3: Module README.md

```markdown
# telegram_bot/ - Telegram Bot Module

## Overview

Main Telegram bot handling user interactions for visa applications.

**Responsibilities:**
- User registration and authentication
- Passport OCR via services/ocr_service.py
- Visa submission via evisa-api
- Notifications and reminders

## Architecture

\`\`\`
bot.py (entry point)
  ├── handlers.py (29 user stories)
  ├── database.py (DB wrapper)
  ├── keyboards.py (UI components)
  └── config.py (settings)
\`\`\`

## Key Files

| File | Purpose | Lines |
|------|---------|-------|
| bot.py | Entry point, conversation handler setup | 200 |
| handlers.py | 29 user stories implementation | 1,465 |
| database.py | PostgreSQL wrapper | 250 |
| config.py | Environment configuration | 50 |

## How It Works

1. User sends `/start` → `start_command()` handler
2. Bot asks for language → `language_select()` handler
3. User uploads passport → `passport_upload()` handler
4. OCR processes → `services/ocr_service.py`
5. User confirms data → `data_confirmation()` handler
6. Bot submits to eVisa API → `evisa_client.py`
7. Return payment URL → User completes payment

## Common Operations

### Run Bot Locally
\`\`\`bash
cd telegram_bot
export BOT_TOKEN=your_token
export DATABASE_URL=postgresql://localhost/visa_db
python bot.py
\`\`\`

### Run Tests
\`\`\`bash
pytest tests/test_handlers.py -v
\`\`\`

### Add New Handler
See `.claude/context.md` → "Common Tasks" section

## Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| BOT_TOKEN | Telegram bot token | 7890:AAHdq... |
| DATABASE_URL | PostgreSQL connection | postgresql://... |
| REDIS_URL | Redis connection | redis://... |

## Dependencies

See `requirements.txt` for full list.

Key dependencies:
- python-telegram-bot==21.0
- sqlalchemy==2.0
- redis==5.0
- httpx==0.27.0

## Troubleshooting

### Bot not responding
1. Check bot is running: `docker-compose ps telegram-bot`
2. Check logs: `docker-compose logs telegram-bot`
3. Verify BOT_TOKEN is correct

### OCR failing
1. Check Redis is running: `docker-compose ps redis`
2. Check OCR service logs
3. Verify tesseract is installed

## Related Documentation

- [Quick Start Guide](../docs/02_QUICK_START_GUIDE.md)
- [API Reference](API.md)
- [Testing Guide](../tests/README.md)
```

---

## 🤖 Оптимизация Документации для ИИ

### Принцип 1: Структурированные Заголовки

ИИ лучше парсит документацию с четкой иерархией.

**BAD:**
```markdown
This is some documentation about the bot. It does various things.
We have handlers and database stuff. Also there's an API.
```

**GOOD:**
```markdown
# Overview
Brief 1-paragraph summary.

## Architecture
System components diagram.

## Key Components
### Component 1: Bot
Description, responsibilities, files.

### Component 2: Database
Description, responsibilities, files.

## Common Tasks
### Task 1: Add Handler
Step-by-step with code examples.
```

---

### Принцип 2: Code Examples с Комментариями

ИИ учится на примерах быстрее, чем на описаниях.

**BAD:**
```markdown
To add a new handler, you need to create a function and register it.
```

**GOOD:**
```markdown
To add a new handler:

\`\`\`python
# 1. Define handler in handlers.py
async def my_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle user input for [purpose]."""
    user_id = update.effective_user.id
    text = update.message.text

    # Process input
    result = await some_service(text)

    # Send response
    await update.message.reply_text(f"Result: {result}")

    return NEXT_STATE

# 2. Register in bot.py conversation handler
conv_handler.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, my_handler),
    state=MY_STATE
)

# 3. Add test in test_handlers.py
async def test_my_handler():
    update = MockUpdate(text="test input")
    result = await my_handler(update, context)
    assert result == NEXT_STATE
\`\`\`
```

---

### Принцип 3: Decision Logs

ИИ должен понимать **почему** принято решение, чтобы не предлагать плохие альтернативы.

**Format:**
```markdown
## Decision Log

### Decision 001: Use Redis for OCR Caching (2026-01-25)

**Context:**
- OCR takes 15-20 seconds per passport
- Users often re-upload same passport (typos, retries)
- 50%+ cache hit rate expected

**Options Considered:**
1. No caching (simple, but slow)
2. In-memory cache (fast, but lost on restart)
3. Redis cache (persistent, shared across instances)

**Decision:** Use Redis with 24-hour TTL

**Rationale:**
- Persistent across restarts (better UX)
- Shared cache for multiple bot instances (scalable)
- Redis has built-in TTL (no manual cleanup)

**Trade-offs:**
- ✅ Faster responses (15s → 100ms for cache hits)
- ✅ Lower OCR costs (fewer API calls)
- ❌ Additional dependency (Redis required)
- ❌ Slight complexity (cache invalidation logic)

**Status:** Implemented ✅

**Related Files:**
- services/ocr_service.py (caching logic)
- docker-compose.yml (Redis container)
```

---

### Принцип 4: API Reference с Type Signatures

ИИ нужны четкие сигнатуры функций для автокомплита.

**BAD:**
```markdown
`create_user(telegram_id, username)` - Creates a user
```

**GOOD:**
```markdown
### `create_user()`

Creates a new user in the database.

**Signature:**
\`\`\`python
def create_user(
    telegram_id: int,
    username: str | None = None,
    language: str = "en"
) -> User:
\`\`\`

**Parameters:**
- `telegram_id` (int): Unique Telegram user ID
- `username` (str | None): Telegram username (optional)
- `language` (str): UI language, "en" or "ru" (default: "en")

**Returns:**
- `User`: Database user object with fields:
  - `id` (int): Internal user ID
  - `telegram_id` (int): Telegram ID
  - `created_at` (datetime): Registration timestamp

**Raises:**
- `ValueError`: If telegram_id already exists
- `DatabaseError`: If database connection fails

**Example:**
\`\`\`python
user = create_user(
    telegram_id=123456789,
    username="john_doe",
    language="ru"
)
print(f"Created user {user.id}")
\`\`\`
```

---

## 📂 Организация Знаний (Knowledge Base)

### Метод 1: Zettelkasten для Проекта

Идея: Атомарные заметки с линками (как Obsidian).

```
.claude/knowledge/
├── concepts/
│   ├── 001_visa_types.md
│   ├── 002_ocr_engines.md
│   └── 003_telegram_states.md
├── decisions/
│   ├── 001_use_redis.md
│   ├── 002_postgres_vs_mongo.md
│   └── 003_3_ocr_engines.md
├── howtos/
│   ├── 001_add_handler.md
│   ├── 002_database_migration.md
│   └── 003_deploy_production.md
└── INDEX.md  # Map of knowledge base
```

**INDEX.md:**
```markdown
# Knowledge Base Index

## Concepts
- [[001_visa_types]] - Types of Indonesian visas (B211A, VOA, etc.)
- [[002_ocr_engines]] - Why 3 OCR engines and how they work
- [[003_telegram_states]] - Bot conversation states explained

## Decisions
- [[001_use_redis]] - Why Redis for OCR caching
- [[002_postgres_vs_mongo]] - Database choice rationale

## How-Tos
- [[001_add_handler]] - Step-by-step: adding new bot handler
- [[002_database_migration]] - Creating and applying migrations
```

**Benefits:**
- ✅ Easy to link related concepts
- ✅ ИИ может traverso граф знаний
- ✅ Reusable across projects

---

### Метод 2: ADR (Architecture Decision Records)

Формальный способ документировать решения.

**Template: .claude/adr/001-use-redis-for-caching.md**

```markdown
# ADR 001: Use Redis for OCR Result Caching

**Date:** 2026-01-25
**Status:** Accepted
**Deciders:** [Your Name], Claude Agent

## Context

OCR processing takes 15-20 seconds per passport scan using 3 engines (EasyOCR, Surya, Tesseract). Users often re-upload same passport due to:
- Typos in confirmation
- Unclear instructions
- Testing/demos

Estimated cache hit rate: 50%+ (based on similar products).

## Decision

Implement Redis caching with:
- Key: Telegram file_id (unique per file)
- Value: OCR result JSON
- TTL: 24 hours
- Fallback: Re-run OCR if cache miss

## Consequences

### Positive
- 99% faster responses for cache hits (15s → 100ms)
- Lower OCR costs (fewer Tesseract API calls)
- Better UX (instant results for retries)
- Scalable (shared cache across bot instances)

### Negative
- Additional infrastructure dependency (Redis)
- Complexity in cache invalidation (if passport changes)
- Memory usage (~2MB per cached result × 1000 users = 2GB)

### Neutral
- Need monitoring for cache hit rate
- Need periodic cache cleanup (auto-handled by TTL)

## Alternatives Considered

### 1. No Caching
- **Pro:** Simplest, no dependencies
- **Con:** Slow (15s every time), high costs
- **Verdict:** Rejected (poor UX)

### 2. In-Memory Cache
- **Pro:** Fast, no external dependencies
- **Con:** Lost on restart, not shared across instances
- **Verdict:** Rejected (not scalable)

### 3. PostgreSQL as Cache
- **Pro:** Already using PostgreSQL
- **Con:** Slower than Redis, adds load to DB
- **Verdict:** Rejected (wrong tool for the job)

## Implementation

See: `services/ocr_service.py` lines 100-150

## Validation

After 1 week, validate:
- Cache hit rate > 40% (success)
- P95 latency < 200ms for cache hits (success)
- Redis memory usage < 5GB (success)

If metrics not met, revisit decision.

## References

- [Redis Caching Best Practices](link)
- [OCR Service Implementation](link)
```

---

## 🔄 Процесс Поддержки Документации

### Daily: Quick Updates

После каждой significant change:

```bash
# 1. Update CHANGELOG.md
echo "- feat: added batch mode for group visas" >> CHANGELOG.md

# 2. Update progress.txt
# (already automated by ralph-once.sh)

# 3. Update module README if architecture changed
nano telegram_bot/README.md
```

**Time:** 2-3 minutes

---

### Weekly: Review & Refactor

Раз в неделю (например, каждое воскресенье):

```bash
# 1. Review progress.txt
# - Archive completed tasks
# - Update next priorities

# 2. Update .claude/context.md
# - Add new architectural changes
# - Update "Current Issues & TODO"

# 3. Review and merge ADRs
# - Move draft ADRs to accepted/rejected
```

**Time:** 15-20 minutes

---

### Monthly: Deep Dive

Раз в месяц (например, 1-го числа):

```bash
# 1. Generate architecture diagrams
# - Use tools like mermaid, draw.io
# - Update ARCHITECTURE.md

# 2. Review and update API docs
# - Check if all public APIs documented
# - Update examples

# 3. Write blog post / changelog summary
# - What shipped this month
# - Key learnings

# 4. AI knowledge base refresh
# - Review .claude/knowledge/ for outdated info
# - Add new concepts/decisions
```

**Time:** 1-2 hours

---

## 🤖 ИИ-Assisted Documentation Workflow

### Workflow 1: Auto-Generate API Docs

```bash
# Use Claude to generate API docs from code

# 1. Read code
claude --permission-mode acceptEdits "Read telegram_bot/handlers.py and generate API documentation in docs/API_REFERENCE.md. Include all public functions with signatures, parameters, return types, and examples."

# 2. Review and commit
git add docs/API_REFERENCE.md
git commit -m "docs: auto-generated API reference"
```

---

### Workflow 2: Update Context After Major Change

```bash
# After major refactor, update context for future AI sessions

claude "I just refactored the database layer. Please:
1. Read db/models.py and db/operations.py
2. Update .claude/context.md section 'Key Components > Database'
3. Create ADR in .claude/adr/ explaining the refactor
4. Update telegram_bot/README.md with new database usage patterns"
```

---

### Workflow 3: Documentation QA

Регулярно проверять документацию через ИИ:

```bash
claude "Review all documentation in docs/ folder and .claude/ folder. Check for:
1. Outdated information (doesn't match current code)
2. Broken links
3. Missing examples
4. Inconsistent formatting
5. Unclear explanations

Provide a report with specific line numbers and suggested fixes."
```

---

## 🎓 Best Practices Summary

### DO ✅

1. **Write docs BEFORE code** (at least high-level design)
2. **Update docs WITH code** (in same commit)
3. **Use templates** (consistency)
4. **Add examples** (code speaks louder)
5. **Link related docs** (create knowledge graph)
6. **Keep context.md updated** (AI's main reference)
7. **Document decisions** (ADRs)
8. **Version docs** (changelog)
9. **Review monthly** (prevent drift)
10. **Ask AI for help** (generate, review, update)

### DON'T ❌

1. ❌ Write docs after project (will never happen)
2. ❌ Duplicate information (DRY principle)
3. ❌ Write novels (progressive disclosure)
4. ❌ Ignore AI's needs (structure matters)
5. ❌ Skip decision logs (future you will regret)
6. ❌ Use vague language ("maybe", "probably")
7. ❌ Forget to link (docs in isolation are useless)
8. ❌ Overcomplicate (simple > complex)
9. ❌ Skip examples (show, don't tell)
10. ❌ Let docs drift (schedule reviews)

---

## 📊 Documentation Metrics (Track These!)

### Coverage Metrics
- [ ] Every public function has docstring (target: 100%)
- [ ] Every module has README (target: 100%)
- [ ] Every decision has ADR (target: 80%)
- [ ] Every user story has documentation (target: 100%)

### Quality Metrics
- [ ] AI can find answer in <30 seconds (test with Claude)
- [ ] New developer onboards in <1 hour (time the process)
- [ ] Docs up-to-date (last updated <30 days ago)
- [ ] Zero broken links (run automated checker)

### Usage Metrics
- [ ] Docs visited 10+ times/week (track with analytics)
- [ ] Search queries resolved (if using doc search)
- [ ] Support tickets reduced by 50% (docs answer questions)

---

## 🚀 Рекомендации для Следующего Проекта

1. **Start with .claude/context.md** - создать в первый день
2. **Use templates** - не изобретать wheel каждый раз
3. **Automate** - git hooks для проверки docs на каждый commit
4. **Schedule reviews** - календарь для weekly/monthly reviews
5. **Ask AI for help** - делегировать routine tasks ИИ

**Time Investment:**
- Setup (templates, structure): 2-3 hours
- Daily maintenance: 5 minutes
- Weekly review: 15 minutes
- Monthly deep dive: 1-2 hours

**ROI:**
- 50% faster onboarding
- 80% fewer "how do I..." questions
- 90% faster AI-assisted development
- ∞% better than no docs 😊

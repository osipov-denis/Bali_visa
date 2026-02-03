# Telegram Bot MVP - Beads Issue Tracking

**Implementation Plan:** `docs/plans/2026-02-03-telegram-bot-mvp.md`
**Created:** 2026-02-03
**Total Tasks:** 13

---

## Issue Mapping

### Phase 1: Infrastructure & Database

| Task | Beads ID | Priority | Depends On | Description |
|------|----------|----------|------------|-------------|
| 1.1 | `Bali_visa-vxu` | P1 | - | Docker Environment Setup |
| 1.2 | `Bali_visa-5dr` | P1 | vxu | Database Models with TDD |
| 1.3 | `Bali_visa-e9v` | P1 | 5dr | Alembic Migrations |
| 1.4 | `Bali_visa-s5a` | P1 | e9v | Database Connection Pooling & Redis |
| 1.5 | `Bali_visa-mls` | P1 | e9v | Localization Data Seeding |

### Phase 2: OCR Pipeline & Backend API

| Task | Beads ID | Priority | Depends On | Description |
|------|----------|----------|------------|-------------|
| 2.1 | `Bali_visa-obt` | P1 | vxu | OCR Engine - Tesseract |
| 2.2 | `Bali_visa-bud` | P1 | obt | OCR Ensemble Voting System |
| 2.3 | `Bali_visa-txt` | P1 | bud | FastAPI Backend with OCR Endpoint |

### Phase 3: Telegram Bot Core

| Task | Beads ID | Priority | Depends On | Description |
|------|----------|----------|------------|-------------|
| 3.1 | `Bali_visa-c6m` | P1 | s5a, mls | aiogram Bot Setup & State Machine |
| 3.2 | `Bali_visa-p8w` | P1 | c6m | Middleware (Logging & Language) |

### Phase 4: Onboarding Flow

| Task | Beads ID | Priority | Depends On | Description |
|------|----------|----------|------------|-------------|
| 4.1 | `Bali_visa-76y` | P2 | p8w | /start Command & Language Selection |
| 4.2 | `Bali_visa-8ty` | P2 | 76y, txt | Passport Upload & OCR Integration |

### Phase 5: Visa Management

| Task | Beads ID | Priority | Depends On | Description |
|------|----------|----------|------------|-------------|
| 5.1 | `Bali_visa-p0f` | P2 | p8w | Main Menu & Visa List |

---

## Dependency Graph

```
Phase 1 (Infrastructure):
vxu → 5dr → e9v ─┬─→ s5a ─┐
                 └─→ mls ─┤
                          ├─→ c6m → p8w ─┬─→ 76y → 8ty
                          │               │
Phase 2 (OCR):            │               └─→ p0f
vxu → obt → bud → txt ────┘
```

---

## Execution Workflow

### Step 1: Start First Task
```bash
cd telegram_bot
bd ready              # See available tasks
bd start Bali_visa-vxu   # Start Task 1.1
```

### Step 2: Complete Task
```bash
# After implementation and testing
bd done Bali_visa-vxu
```

### Step 3: Check Next Available
```bash
bd ready              # Shows newly unblocked tasks
```

### Step 4: Continue Chain
```bash
# Task 1.2 and 2.1 are now unblocked
bd start Bali_visa-5dr   # Start next task
```

---

## Critical Path (Longest Chain)

**13 steps total:**

```
vxu → 5dr → e9v → mls → c6m → p8w → 76y → 8ty
```

This is the critical path that determines minimum project duration.

**Parallel Opportunities:**
- After `e9v`: Tasks `s5a` and `mls` can run in parallel
- After `vxu`: Tasks `5dr` and `obt` can run in parallel (different phases)
- After `p8w`: Tasks `76y` and `p0f` can run in parallel

---

## Quick Commands

```bash
# View all tasks
bd list --all | grep "Task [1-5]"

# View ready tasks
bd ready

# Start a task
bd start <issue-id>

# Mark task done
bd done <issue-id>

# View task details
bd show <issue-id>

# Update task
bd edit <issue-id>
```

---

## Notes

- All tasks follow TDD methodology (test first, then implement)
- Each task includes 5-9 steps with explicit test → implement → verify cycle
- Commits use Co-Authored-By format for attribution
- See full implementation details in `docs/plans/2026-02-03-telegram-bot-mvp.md`

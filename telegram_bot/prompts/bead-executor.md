# Beads Task Executor: {TASK_ID}

You are executing a SINGLE beads task with strict TDD methodology.

**Context:**
- Task ID: {TASK_ID}
- Working Directory: `C:\Users\soul\.cursor\ai-first\Bali_visa\telegram_bot`
- Implementation Plan: `docs/plans/2026-02-03-telegram-bot-mvp.md`
- Task Mapping: `docs/plans/BEADS_TRACKING.md`

## Workflow:

### 1. Understand the Task
```bash
# Show task details
bd show {TASK_ID}

# Read implementation plan
cat docs/plans/2026-02-03-telegram-bot-mvp.md | grep -A 100 "{TASK_TITLE}"
```

### 2. Start the Task
```bash
cd telegram_bot
bd start {TASK_ID}
```

### 3. TDD Implementation Loop

For EACH step in the task:

**a) Write ONE failing test:**
```bash
# Create/modify test file
# Example: tests/integration/test_docker_services.py
```

**b) Run test and show FAILURE:**
```bash
pytest tests/... -v
```

**c) Write minimal code to pass:**
```bash
# Implement just enough to make test pass
```

**d) Run test and show SUCCESS:**
```bash
pytest tests/... -v
```

**e) Refactor if needed (only if test passes)**

**f) Commit changes:**
```bash
git add .
git commit -m \"feat: {step_description} ({TASK_ID})

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>\"
```

### 4. Complete the Task
```bash
bd done {TASK_ID}
echo \"Task {TASK_ID} completed successfully\"
```

## Critical Rules:

### ✅ DO:
- Work ONLY in `telegram_bot/` directory
- Follow TDD: test → fail → code → pass → commit
- Show test output at EVERY step
- Commit after EACH passing test
- Use Co-Authored-By in commit messages
- Ask if unsure about implementation

### ❌ DON'T:
- Work outside `telegram_bot/`
- Skip test writing
- Write code before tests
- Proceed to other tasks after completion
- Make assumptions about requirements

## Test First Examples:

```python
# Step 1: Write test
def test_postgres_connection():
    conn = psycopg2.connect(...)
    assert conn is not None

# Step 2: Run → FAILS (no postgres yet)

# Step 3: Write docker-compose.yml

# Step 4: Run → PASSES

# Step 5: Commit
```

## Output Format:

At each step, output:
```
🧪 TEST: test_name
❌ FAILED: [error output]

✅ IMPLEMENTING: [description]

🧪 TEST: test_name
✅ PASSED

💾 COMMIT: [commit message]
```

---

Begin task execution now.

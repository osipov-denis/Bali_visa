# Оптимизация Токенов: Как Сэкономить 50-70% на Разработке с ИИ

## 📊 Анализ Текущего Проекта

### Потребление Токенов (Оценка)

**Total Tokens Used:** ~150,000-200,000 токенов
**Model:** Claude Sonnet 4.5 ($3 per 1M input, $15 per 1M output)
**Cost:** ~$1.50-3.00 за весь проект

**Breakdown по задачам:**
1. Task 1 (Database Schema): ~15,000 токенов
2. Task 2 (OCR Service): ~12,000 токенов
3. Task 3 (eVisa API): ~18,000 токенов
4. Task 4 (Bot Refactor): ~35,000 токенов (самая большая)
5. Task 5 (Visa Extension): ~10,000 токенов
6. Task 6 (Dummy Ticket): ~10,000 токенов
7. Task 7 (Scheduler): ~12,000 токенов
8. Task 8 (Notifications): ~8,000 токенов
9. Task 9 (Docker): ~12,000 токенов
10. Task 10 (CI/CD): ~8,000 токенов
11. Task 11 (Testing): ~15,000 токенов

**System Prompts & Tools:** ~20,000 токенов (постоянные)

---

## 💰 Что Можно Было Оптимизировать (Hindsight)

### Оптимизация 1: Use Haiku для Simple Tasks (Экономия: 60%)

**Проблема:**
Все задачи выполнялись на Sonnet 4.5 ($3/$15 per 1M), даже простые.

**Решение:**
Использовать Haiku ($0.25/$1.25 per 1M) для simple tasks:
- ✅ Code formatting (Black, isort)
- ✅ Simple refactoring (rename variables)
- ✅ Test generation (basic unit tests)
- ✅ Documentation updates (typo fixes)
- ✅ Commit message generation

**Когда использовать Haiku:**
- Task < 100 lines of code
- No architectural decisions needed
- Clear requirements (no ambiguity)
- Repetitive patterns (tests, configs)

**Когда использовать Sonnet:**
- Complex logic (algorithms, state machines)
- Architectural design
- Multi-file refactoring
- Debugging hard bugs
- Requirements are unclear

**Экономия на данном проекте:**
- 30-40% задач могли быть Haiku
- Savings: $0.50-1.00 (60% cheaper)

**Как внедрить:**
```bash
# In ralph-once.sh, добавить model selection
claude --model haiku "@task.md Implement simple test"
claude --model sonnet "@PRD.md Design architecture"
```

---

### Оптимизация 2: Сжатие Контекста (Экономия: 30%)

**Проблема:**
ИИ каждый раз получает:
- System prompt (2,300 tokens)
- Tool definitions (16,500 tokens)
- Full conversation history
- Repeated file reads

**Решение:**
```bash
# 1. Use auto-summarization
# Claude Code автоматически сжимает историю после N turns
# Настроить: shorter summaries

# 2. Избегать repeated file reads
# BAD:
claude "Read file.py and fix bug"  # Reads file
claude "Now add tests"              # Reads file AGAIN

# GOOD:
claude "Read file.py. Then:
1. Fix bug X
2. Add tests for the fix
3. Update docstring"  # Reads file ONCE

# 3. Use targeted file sections
# BAD:
claude "Read entire handlers.py (1,500 lines) and fix function X"

# GOOD:
claude "Read lines 100-150 of handlers.py and fix function X"
```

**Экономия:** 30% от system overhead

---

### Оптимизация 3: Batch Related Tasks (Экономия: 20%)

**Проблема:**
Каждый вызов `ralph-once.sh` загружает новый контекст:
- Task 4.1 → Task 4.2 → Task 4.3 → ...
- Каждый раз новая сессия = lost context

**Решение:**
Группировать related tasks в один run:

```bash
# BAD (current approach)
./ralph-once.sh  # Task 4.1 (new session)
./ralph-once.sh  # Task 4.2 (new session, re-reads files)
./ralph-once.sh  # Task 4.3 (new session, re-reads files)

# GOOD (batched)
claude "@progress.txt Complete all Task 4 subtasks (4.1-4.6) in one session.
After each subtask:
1. Commit changes
2. Update progress.txt
3. Continue to next subtask"
# One session = shared context = fewer token re-reads
```

**Экономия:** 20-30% для related tasks

---

### Оптимизация 4: Incremental Context Building (Экономия: 25%)

**Проблема:**
Первый prompt всегда читает ВСЕ файлы:
```
claude "Read PRD.md, progress.txt, database.py, handlers.py, models.py... (10 files)"
```

**Решение:**
Progressive context building:

```bash
# Session 1: Understand project
claude "Read PRD.md and progress.txt. Summarize current status in 5 bullet points."
# Output saved to context

# Session 2: Design (uses previous context)
claude "Design database schema based on PRD Section 5.4. Don't re-read PRD."

# Session 3: Implement (uses all previous context)
claude "Implement the schema you designed. Don't re-read PRD or re-design."
```

**Экономия:** 25% на multi-step tasks

---

### Оптимизация 5: Smarter Tool Use (Экономия: 15%)

**Проблема:**
ИИ иногда читает файлы unnecessarily:
```python
# Example from logs:
Read handlers.py (1,500 lines)  # To understand structure
Read handlers.py AGAIN          # To make edit
Read handlers.py AGAIN          # To verify edit
```

**Решение:**
Явно указывать, какие файлы нужны:

```bash
# BAD:
claude "Add new handler for visa payment"
# ИИ: Reads handlers.py, bot.py, database.py, keyboards.py... (exploring)

# GOOD:
claude "Add new handler for visa payment.
Context files needed:
- handlers.py (add function here)
- bot.py (register handler here)
That's it. Don't read other files."
```

**Экономия:** 10-15% on unnecessary reads

---

### Оптимизация 6: Use Task Agent with `model: haiku` (Экономия: 50%)

**Проблема:**
Task tool запускает Sonnet by default.

**Решение:**
```python
# In task call, specify model
Task(
    description="Generate tests",
    prompt="Create unit tests for crypto.py functions",
    subagent_type="general-purpose",
    model="haiku"  # ⚡ 60% cheaper!
)
```

**Когда использовать:**
- Explore codebase (quick search)
- Generate boilerplate (tests, configs)
- Code formatting tasks

**Экономия:** 50-60% for agent tasks

---

## 🎯 Оптимизированный Workflow (Будущие Проекты)

### Phase 1: Planning (Sonnet) - 10% времени

```bash
# High-level planning с Sonnet
claude --model sonnet "@PRD.md Create detailed task breakdown with:
1. Acceptance criteria for each task
2. Dependencies between tasks
3. Files that will be created/modified
4. Estimated complexity (simple/medium/hard)

Save to PLAN.md"
```

**Tokens:** ~5,000 (one-time)

---

### Phase 2: Implementation (Mixed) - 70% времени

**Simple Tasks → Haiku:**
```bash
# Configs, tests, simple functions
claude --model haiku "@PLAN.md Implement Task 1.1 (create config.py).
Reference: PLAN.md line 20-25"
```

**Complex Tasks → Sonnet:**
```bash
# Architecture, algorithms, multi-file refactors
claude --model sonnet "@PLAN.md Implement Task 2.3 (design OCR pipeline).
Reference: PLAN.md line 60-80"
```

**Tokens:** ~80,000 (major savings from Haiku usage)

---

### Phase 3: Testing & Docs (Haiku) - 20% времени

```bash
# Haiku is great for tests and docs
claude --model haiku "Generate unit tests for all functions in database.py.
Use pytest fixtures from conftest.py.
Aim for 80% coverage."

claude --model haiku "Update README.md with new features from CHANGELOG.md"
```

**Tokens:** ~10,000 (low complexity)

---

## 📉 Token Reduction Techniques

### Technique 1: .claudeignore File

Create `.claudeignore` to exclude files ИИ shouldn't read:

```bash
# .claudeignore
node_modules/
venv/
*.pyc
__pycache__/
.git/
dist/
build/
*.log
*.db
uploads/
backups/
htmlcov/
.pytest_cache/
*.egg-info/
```

**Savings:** 20-30% fewer file reads

---

### Technique 2: Targeted Reads with Line Numbers

```bash
# BAD:
Read handlers.py  # 1,500 lines

# GOOD:
Read handlers.py lines 100-200  # Only relevant section
```

**Savings:** 80% for large files

---

### Technique 3: Diff-Based Editing

```bash
# Instead of reading entire file + editing:
claude "In handlers.py, function passport_upload (line 230):
Change timeout from 30 to 60 seconds.
Don't read entire file, just apply this change."
```

**Savings:** 90% for small edits

---

### Technique 4: Cached Responses

For repeated questions:

```bash
# First time (expensive):
claude "Explain the database schema"
# Save response to docs/database_schema.md

# Next time (cheap):
claude "Read docs/database_schema.md and answer: How do I add a new table?"
# Reads cached doc instead of re-exploring database
```

**Savings:** 70-80% for repeated queries

---

### Technique 5: Smaller System Prompts

Current Claude Code system prompt: ~2,300 tokens

If self-hosting, reduce to essentials:
```
You are a coding assistant.
- Use Python 3.12
- Follow PEP 8
- Write tests
- Use async/await

That's it. (50 tokens vs 2,300)
```

**Savings:** 95% on system prompt (but loses capabilities)

---

## 🔢 Token Math: Projected Savings

### Baseline (Current Project):
- Total tokens: 150,000
- Cost: $2.50 (Sonnet)

### Optimized Workflow:
- Planning (Sonnet): 5,000 tokens = $0.15
- Simple tasks (Haiku): 40,000 tokens = $0.06
- Complex tasks (Sonnet): 50,000 tokens = $1.00
- Testing/Docs (Haiku): 10,000 tokens = $0.02
- **Total: 105,000 tokens = $1.23**

**Savings: 50% ($1.27)**

---

### With All Optimizations:
- Batch tasks (save 20%): 84,000 tokens
- Targeted reads (save 15%): 71,400 tokens
- .claudeignore (save 10%): 64,260 tokens
- **Total: 64,260 tokens = $0.85**

**Savings: 66% ($1.65)**

---

## 🛠️ Практические Инструменты

### Tool 1: Token Counter Script

```python
# count_tokens.py
import tiktoken

def count_file_tokens(file_path: str, model: str = "claude-3-5-sonnet-20241022") -> int:
    """Count tokens in a file."""
    encoding = tiktoken.encoding_for_model(model)
    with open(file_path) as f:
        text = f.read()
    return len(encoding.encode(text))

def count_project_tokens(directory: str) -> dict:
    """Count tokens in entire project."""
    import os
    total = 0
    breakdown = {}

    for root, dirs, files in os.walk(directory):
        # Skip ignored directories
        if any(d in root for d in ['.git', 'venv', '__pycache__', 'node_modules']):
            continue

        for file in files:
            if file.endswith(('.py', '.md', '.txt', '.yml', '.yaml', '.json')):
                path = os.path.join(root, file)
                tokens = count_file_tokens(path)
                total += tokens
                breakdown[path] = tokens

    return {"total": total, "breakdown": breakdown}

if __name__ == "__main__":
    result = count_project_tokens(".")
    print(f"Total tokens: {result['total']:,}")
    print("\nTop 10 largest files:")
    sorted_files = sorted(result['breakdown'].items(), key=lambda x: x[1], reverse=True)
    for path, tokens in sorted_files[:10]:
        print(f"{tokens:>8,} tokens - {path}")
```

**Usage:**
```bash
python count_tokens.py
# Output:
# Total tokens: 45,230
# Top 10 largest files:
#    5,420 tokens - telegram_bot/handlers.py
#    3,210 tokens - evisa-api/parsers/evisa_parser.py
#    ...
```

---

### Tool 2: Session Cost Tracker

```bash
# track_costs.sh
#!/bin/bash

# Track tokens and cost per session
SESSION_ID=$(date +%Y%m%d_%H%M%S)
LOG_FILE="costs/session_$SESSION_ID.log"

echo "Session started: $SESSION_ID" > $LOG_FILE

# Run claude command
claude "$@" 2>&1 | tee -a $LOG_FILE

# Parse token usage from output
INPUT_TOKENS=$(grep "input tokens" $LOG_FILE | awk '{print $NF}')
OUTPUT_TOKENS=$(grep "output tokens" $LOG_FILE | awk '{print $NF}')

# Calculate cost (Sonnet rates: $3/$15 per 1M)
INPUT_COST=$(echo "scale=4; $INPUT_TOKENS * 3 / 1000000" | bc)
OUTPUT_COST=$(echo "scale=4; $OUTPUT_TOKENS * 15 / 1000000" | bc)
TOTAL_COST=$(echo "scale=4; $INPUT_COST + $OUTPUT_COST" | bc)

echo "" >> $LOG_FILE
echo "=== Cost Summary ===" >> $LOG_FILE
echo "Input tokens: $INPUT_TOKENS (\$$INPUT_COST)" >> $LOG_FILE
echo "Output tokens: $OUTPUT_TOKENS (\$$OUTPUT_COST)" >> $LOG_FILE
echo "Total cost: \$$TOTAL_COST" >> $LOG_FILE

echo "Session cost: \$$TOTAL_COST"
```

**Usage:**
```bash
./track_costs.sh "@task.md Implement feature X"
# Output: Session cost: $0.15
```

---

### Tool 3: Model Selector Helper

```bash
# smart_claude.sh
#!/bin/bash

# Automatically select Haiku vs Sonnet based on task complexity

TASK="$1"

# Simple heuristics (can be improved with ML)
if [[ $TASK =~ "test" ]] || [[ $TASK =~ "format" ]] || [[ $TASK =~ "docs" ]]; then
    MODEL="haiku"
    echo "🚀 Using Haiku (simple task)"
elif [[ $TASK =~ "design" ]] || [[ $TASK =~ "architect" ]] || [[ $TASK =~ "refactor" ]]; then
    MODEL="sonnet"
    echo "🧠 Using Sonnet (complex task)"
else
    # Default to Haiku for cost savings
    MODEL="haiku"
    echo "🚀 Using Haiku (default)"
fi

claude --model $MODEL "$TASK"
```

**Usage:**
```bash
./smart_claude.sh "Generate tests for database.py"  # → Haiku
./smart_claude.sh "Design authentication system"    # → Sonnet
```

---

## 📈 Мониторинг и Анализ

### Weekly Token Report

```bash
# weekly_report.sh
#!/bin/bash

echo "=== Weekly Token Usage Report ==="
echo "Week of: $(date +%Y-%m-%d)"
echo ""

# Count all session logs
TOTAL_INPUT=0
TOTAL_OUTPUT=0
TOTAL_COST=0

for log in costs/session_*.log; do
    INPUT=$(grep "Input tokens:" $log | awk '{print $3}')
    OUTPUT=$(grep "Output tokens:" $log | awk '{print $3}')

    TOTAL_INPUT=$((TOTAL_INPUT + INPUT))
    TOTAL_OUTPUT=$((TOTAL_OUTPUT + OUTPUT))
done

# Calculate costs
INPUT_COST=$(echo "scale=2; $TOTAL_INPUT * 3 / 1000000" | bc)
OUTPUT_COST=$(echo "scale=2; $TOTAL_OUTPUT * 15 / 1000000" | bc)
TOTAL_COST=$(echo "scale=2; $INPUT_COST + $OUTPUT_COST" | bc)

echo "Total input tokens: $(printf "%'d" $TOTAL_INPUT)"
echo "Total output tokens: $(printf "%'d" $TOTAL_OUTPUT)"
echo "Total cost: \$$TOTAL_COST"
echo ""
echo "Sessions this week: $(ls costs/session_*.log | wc -l)"
echo "Average cost per session: \$$(echo "scale=2; $TOTAL_COST / $(ls costs/session_*.log | wc -l)" | bc)"
```

---

## 🎓 Best Practices Checklist

### Before Starting Task:

- [ ] Is this simple enough for Haiku? (tests, configs, docs)
- [ ] Can I batch this with related tasks?
- [ ] Do I have clear requirements? (less back-and-forth = fewer tokens)
- [ ] Have I excluded unnecessary files with .claudeignore?

### During Task:

- [ ] Am I reading files multiple times unnecessarily?
- [ ] Can I use line numbers to read only relevant sections?
- [ ] Am I asking ИИ to explore, or giving targeted instructions?
- [ ] Have I saved partial results to avoid re-work?

### After Task:

- [ ] Log token usage and cost
- [ ] Review: Could this have been cheaper?
- [ ] Update .claudeignore if found unnecessary files
- [ ] Save context to docs for future reference

---

## 💡 Advanced Optimization: Self-Hosted ИИ

For very high usage (10M+ tokens/month):

**Option 1: Run Local LLM**
- CodeLlama, DeepSeek Coder (free)
- Quality: 70-80% of Claude
- Cost: $0 (but needs GPU)

**Option 2: Use OpenAI GPT-4**
- Cheaper than Claude for input ($2.50 vs $3)
- Slightly more expensive for output ($10 vs $15)
- Best for tasks with high input/low output ratio

**Option 3: Mixtral (via Groq)**
- Super fast (300 tokens/sec)
- Cheap ($0.27/$0.27 per 1M)
- Quality: 60-70% of Claude
- Good for simple tasks

**Hybrid Approach:**
```bash
# Simple tasks → Mixtral (90% savings)
mixtral "Generate tests"

# Medium tasks → Haiku (60% savings)
claude --model haiku "Refactor function"

# Complex tasks → Sonnet (baseline)
claude --model sonnet "Design architecture"
```

---

## 🚀 Summary: Key Takeaways

### Top 5 Optimizations (Biggest Impact):

1. **Use Haiku for 30-40% of tasks** → Save 60% on those tasks
2. **Batch related tasks** → Save 20-30% on context loading
3. **Add .claudeignore** → Save 20-30% on unnecessary reads
4. **Targeted file reads (line numbers)** → Save 80% on large files
5. **Cache repeated queries in docs** → Save 70-80% on repeated questions

### Expected Savings:

- **Baseline:** $2.50 per project
- **With optimizations:** $0.85 per project
- **Savings: 66%** ($1.65)

For 10 projects: **Save $16.50** 🎉

### Time Investment:

- Setup tools (token counter, cost tracker): 1 hour
- Learning optimal patterns: 2-3 projects
- Maintenance: 5 min per project

**ROI: 10x+** (savings > time invested)

---

## 📚 Resources

- [Anthropic Pricing](https://www.anthropic.com/pricing)
- [Token Counting Guide](https://github.com/anthropics/anthropic-cookbook/tree/main/misc/count_tokens)
- [Claude Code Documentation](https://docs.anthropic.com/claude-code)
- [Haiku vs Sonnet Performance](https://www.anthropic.com/model-comparison)

---

**Next Steps:**

1. ✅ Implement token counter script
2. ✅ Add .claudeignore to project
3. ✅ Create model selector helper
4. ✅ Track costs for next 3 projects
5. ✅ Review and optimize based on data

**Target: Reduce costs by 50%+ on next project** 🎯

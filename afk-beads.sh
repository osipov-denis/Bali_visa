#!/bin/bash
set -e

# ============================================================
# AFK Beads Task Executor - Single Task Per Run
# ============================================================
# Executes ONE beads task per run
# Usage: ./afk-beads.sh [iterations]
#   Without args: runs ONCE and exits
#   With number: loops that many times
# ============================================================

cd "$(dirname "$0")"

echo "╔════════════════════════════════════════════════════════════╗"
echo "║     Beads Task Executor                                    ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "📁 Working: $(pwd)"
echo "📋 Beads: .beads/metadata.json"
echo ""

# Check prerequisites
if ! command -v bd &> /dev/null; then
    echo "❌ 'bd' not found. Install: https://github.com/Beclotide/beads"
    exit 1
fi

# Get iterations (default: 1)
ITERATIONS=${1:-1}
echo "🔄 Will execute up to $ITERATIONS task(s)"
echo ""

# Main loop
for ((i=1; i<=$ITERATIONS; i++)); do
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  Iteration $i of $ITERATIONS"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""

    cd telegram_bot

    # Check ready tasks
    READY=$(bd ready)
    echo "$READY" > ../.bd_ready.txt

    # Show ready tasks
    echo "📋 Ready tasks:"
    cat ../.bd_ready.txt
    echo ""

    # Check if empty
    if ! grep -q "Bali_visa-" ../.bd_ready.txt; then
        echo ""
        echo "╔════════════════════════════════════════════════════════════╗"
        echo "║     ✅ ALL TASKS COMPLETE!                                ║"
        echo "╚════════════════════════════════════════════════════════════╝"
        echo ""
        rm ../.bd_ready.txt
        exit 0
    fi

    # Extract first task ID
    TASK_ID=$(grep "Bali_visa-" ../.bd_ready.txt | head -1 | sed 's/.*]\[task\] //' | sed 's/:.*//')
    echo "🎯 Task to execute: $TASK_ID"
    echo ""

    # Get task details
    bd show "$TASK_ID" > ../.bd_task.txt 2>&1

    # Create comprehensive prompt
    cat > ../.claude_prompt.txt << EOF
# Execute Beads Task: $TASK_ID

**Task ID**: $TASK_ID
**Working Directory**: $(pwd)
**Iteration**: $i of $ITERATIONS

## Task Details:
$(cat ../.bd_task.txt)

## Implementation Plan:
Read: \`cat docs/plans/2026-02-03-telegram-bot-mvp.md | grep -A 200 "$TASK_ID"\`

## TDD Workflow (STRICT):

For EACH step in task:
1. **Write ONE test** → Run: \`pytest tests/... -v\` → Show: ❌ FAILED
2. **Write minimal code** → Run: \`pytest tests/... -v\` → Show: ✅ PASSED
3. **Refactor** if needed (only if test passes)
4. **Commit**: \`git commit -m "feat: description ($TASK_ID)\n\nCo-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>"\`

## Completion:
\`\`\`bash
bd update $TASK_ID --status closed
echo "✅ Task $TASK_ID completed"
\`\`\`

## Critical Rules:
- Work ONLY in \`telegram_bot/\` directory
- Follow TDD: test → fail → code → pass → commit
- Show test output at EACH step
- Reference task ID: ($TASK_ID)
- STOP after this task - wait for next run

---

Execute this task now. Follow TDD strictly.
EOF

    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║     📝 PROMPT GENERATED                                    ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo ""
    echo "Copy the prompt below to Claude Code:"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    cat ../.claude_prompt.txt
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "Files created:"
    echo "  - .bd_task.txt (task details)"
    echo "  - .claude_prompt.txt (prompt for Claude)"
    echo ""

    cd ..

    # If not last iteration, wait
    if [ $i -lt $ITERATIONS ]; then
        echo "Press ENTER to continue to next task..."
        read
    fi
done

# Cleanup
rm -f .bd_ready.txt .bd_task.txt .claude_prompt.txt

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║     Completed $ITERATIONS iteration(s)                          ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

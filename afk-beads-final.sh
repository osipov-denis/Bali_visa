#!/bin/bash
set -e

# ============================================================
# AFK Beads Agent Runner - Final Version
# ============================================================
# Executes ALL beads tasks autonomously with TDD methodology
#
# Usage: ./afk-beads-final.sh
#
# Architecture:
#   This script → Claude Agent → /superpowers:execute-plan → Subagents
#   Each subagent executes ONE beads task independently
# ============================================================

cd "$(dirname "$0")"

echo "╔════════════════════════════════════════════════════════════╗"
echo "║     🤖 AFK Beads Development Agent - Starting...          ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "📁 Working directory: $(pwd)"
echo "📦 Telegram bot:    telegram_bot/"
echo "📋 Beads database:  .beads/metadata.json"
echo ""

# Check prerequisites
if ! command -v bd &> /dev/null; then
    echo "❌ Error: 'bd' command not found"
    echo "   Install beads: https://github.com/Beclotide/beads"
    exit 1
fi

if ! command -v docker &> /dev/null; then
    echo "❌ Error: 'docker' command not found"
    exit 1
fi

echo "✅ Prerequisites check passed"
echo ""

# Show initial state
echo "🔍 Checking ready tasks..."
cd telegram_bot
bd ready || echo "No ready tasks found"
echo ""

# Run Claude orchestrator agent
docker sandbox run claude --permission-mode acceptEdits -p '# Autonomous Beads Task Orchestrator

You are the primary orchestrator. Execute ALL beads tasks by spawning subagents.

## Environment:
- Working: `C:\Users\soul\.cursor\ai-first\Bali_visa\telegram_bot`
- Beads DB: `C:\Users\soul\.cursor\ai-first\Bali_visa\.beads\metadata.json`
- Plan: `telegram_bot/docs/plans/2026-02-03-telegram-bot-mvp.md`
- Tracking: `telegram_bot/docs/plans/BEADS_TRACKING.md`

## Orchestration Loop (repeat until done):

### 1. Check Ready Tasks
```bash
cd telegram_bot
bd ready
```

### 2. If No Tasks Ready
Output: `<promise>ALL_BEADS_TASKS_COMPLETE</promise>` and STOP.

### 3. For EACH Ready Task
**CRITICAL**: Use `/superpowers:execute-plan` skill to spawn subagent:
- Use `Skill` tool with:
  * `skill`: "superpowers:execute-plan"
  * `args`: "Task: bd-{task_id}"

The execute-plan skill will handle agent spawning automatically following TDD methodology.

### 4. Monitor Progress
- Wait for subagent to complete
- Verify task was marked done

### 5. Repeat Loop
Go back to step 1 to check for newly unblocked tasks

## Example:
```python
Skill(
  skill="superpowers:execute-plan",
  args="Task: bd-Bali_visa-vxu"
)
```

## Success:
- `bd ready` returns empty
- Output: `<promise>ALL_BEADS_TASKS_COMPLETE</promise>`

Begin now. Start with `cd telegram_bot && bd ready`'

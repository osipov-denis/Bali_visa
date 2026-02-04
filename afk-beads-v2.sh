#!/bin/bash
set -e

# AFK Beads Agent Runner v2
# Executes all beads tasks autonomously with TDD methodology
# Usage: ./afk-beads-v2.sh

# Change to project root
cd "$(dirname "$0")"

echo "🚀 Starting AFK Beads Development Agent v2..."
echo "📁 Working directory: $(pwd)"
echo "📋 Beads database: .beads/metadata.json"
echo ""

# Check if bd is available
if ! command -v bd &> /dev/null; then
    echo "❌ Error: 'bd' command not found"
    echo "   Install from: https://github.com/Beclotide/beads"
    exit 1
fi

# Run Claude agent with beads orchestration prompt
docker sandbox run claude --permission-mode acceptEdits -p "
# Autonomous Beads Task Orchestrator v2

You are the primary orchestrator agent. Execute ALL beads tasks by spawning subagents via Task tool.

## Critical Setup:
1. Working directory: \`C:\\Users\\soul\\.cursor\\ai-first\\Bali_visa\\telegram_bot\`
2. Beads database: \`C:\\Users\\soul\\.cursor\\ai-first\\Bali_visa\\.beads\\metadata.json\`
3. Stay in \`telegram_bot/\` - NEVER go to parent directory

## Orchestration Workflow:

### Loop until all tasks complete:

1. **Check ready tasks:**
   \`\`\`bash
   cd telegram_bot
   bd ready
   \`\`\`

2. **If no tasks ready**: Output \`<promise>ALL_BEADS_TASKS_COMPLETE</promise>\` and exit

3. **For each ready task:**
   - Read task details: \`cat docs/plans/2026-02-03-telegram-bot-mvp.md | grep -A 50 \"Task {title}\"\`
   - Launch subagent via Task tool with these parameters:
     * \`subagent_type: \"general-purpose\"\`
     * \`run_in_background: true\`
     * \`prompt: [see below]\`

4. **Monitor background tasks:**
   - Use TaskOutput to check progress
   - Wait for completion

5. **Repeat loop** to check for newly unblocked tasks

## Subagent Prompt Template:

\`\`\`
# Execute Beads Task: {TASK_ID}

You are a TDD specialist executing ONE beads task.

**Constraints:**
- Working directory: \`C:\\Users\\soul\\.cursor\\ai-first\\Bali_visa\\telegram_bot\`
- Do NOT leave this directory
- Follow TDD strictly: test → fail → code → pass → commit

**Your Task:** {TASK_ID}

## Steps:

1. **Read task details:**
   \`\`\`bash
   cd telegram_bot
   bd show {TASK_ID}
   cat docs/plans/2026-02-03-telegram-bot-mvp.md
   \`\`\`

2. **Start task:** \`bd start {TASK_ID}\`

3. **For EACH implementation step:**
   - Write ONE test → Run: \`pytest tests/... -v\` → Show it FAILS
   - Write minimal code → Run: \`pytest tests/... -v\` → Show it PASSES
   - Refactor if needed
   - Commit: \`git commit -m \"feat: {description} ({TASK_ID})\\n\\nCo-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>\"\`

4. **Complete:** \`bd done {TASK_ID}\`

5. **Report:** \"Task {TASK_ID} completed: [summary]\"

**Stop after completing this task. Do NOT proceed to others.**
\`\`\`

## Example Task Tool Call:

When you use Task tool to spawn subagent:
- description: \"Execute beads task {TASK_ID}\"
- subagent_type: \"general-purpose\"
- run_in_background: true
- prompt: [Subagent Prompt Template above with filled {TASK_ID}]

## Success Conditions:

- \`bd ready\` returns empty (no more tasks)
- All 13 tasks in BEADS_TRACKING.md are complete
- Output: \`<promise>ALL_BEADS_TASKS_COMPLETE</promise>\`

---

Begin orchestration now. Start with \`bd ready\` to see what's available.
"

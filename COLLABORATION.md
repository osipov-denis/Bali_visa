# Collaborative Development Guidelines

**Project:** Bali Visa Auto-Extension - Telegram Bot
**Last Updated:** 2026-02-03
**Workflow:** AI-First with Beads Issue Tracking

---

## 🚀 Quick Start for New Developer

### Prerequisites
- Python 3.11+
- Git
- Beads (bd) v0.49.3+
- Claude Code or AI agent with MCP tools

### Setup Steps

```bash
# 1. Clone repository
git clone <repo-url>
cd Bali_visa

# 2. Install Python dependencies
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. Install Playwright browsers
playwright install chromium

# 4. Setup configuration
cp config/.env.example config/.env
# Edit config/.env with your credentials

# 5. Initialize beads (if not already initialized)
bd sync

# 6. View current issues
bd ready
```

---

## 📋 Workflow with Beads

### Daily Workflow

```bash
# Morning: Start session
bd prime              # Get workflow context
bd ready              # Find unblocked work

# During work: Track progress
bd start <id>         # Start working on issue
bd close <id>         # Complete issue
bd create "Title"     # Create new issue

# End of day: Sync changes
git add .
bd sync               # Commit beads changes
git commit -m "..."
git push
```

---

## 🔄 Beads Sync Workflow

### Critical Rules

**✅ DO:**
- Run `bd sync` BEFORE `git commit`
- Run `bd sync` AFTER `git commit`
- Pull before starting new work
- Push after completing work

**❌ DON'T:**
- Commit without `bd sync`
- Push unresolved merge conflicts
- Work on issues without `bd start`

### Conflict Resolution

If you get merge conflicts in `.beads/issues.jsonl`:

```bash
# Beads provides automatic merge tools
bd merge --auto
# Or use git's merge driver (configured in .gitattributes)
```

---

## 🤝 AI Agent Collaboration

### When Working with AI Agents

**Provide Context:**
1. Run `bd prime` and share output with agent
2. Share relevant issue IDs
3. Share section of TELEGRAM_BOT_REQUIREMENTS.md

**Example Prompt:**
```
I'm working on Bali_visa-i123: "Implement Telegram bot authentication"

Context from bd prime:
[PASTE bd prime OUTPUT]

Context from TELEGRAM_BOT_REQUIREMENTS.md:
[PASTE RELEVANT SECTION]

Please implement the authentication flow.
```

---

## 📂 File Conventions

### Shared Files (in Git)
- `.beads/issues.jsonl` - Issue database
- `docs/TELEGRAM_BOT_*.md` - Requirements & Design
- `src/` - Source code
- `config/config.yaml` - Configuration
- `config/.env.example` - Environment template

### Local Files (NOT in Git)
- `.beads/beads.db` - Local database
- `config/.env` - 🔐 CREDENTIALS (NEVER commit!)
- `.claude/` - Personal Claude settings
- `__pycache__/` - Python cache

---

## 🌳 Branch Strategy

```
master        - Main development branch
beads-sync    - Beads data branch (auto-created)
feature/*     - Feature branches (optional)
```

### Creating Feature Branch

```bash
git checkout master
git pull
git checkout -b feature/my-feature
# Work...
git checkout master
git merge feature/my-feature
git push
```

---

## 🚨 Security Rules

**NEVER COMMIT:**
- `config/.env` - Contains credentials!
- API keys
- Personal access tokens
- Passwords

**ALWAYS USE:**
- `config/.env.example` as template
- Environment variables for secrets
- `.env` in `.gitignore`

---

## 📞 Getting Help

### Troubleshooting
- Check `docs/TROUBLESHOOTING.md`
- Run `bd doctor` for diagnostics
- Check `bd prime` for workflow context

### Documentation
- `README.md` - Project overview
- `AGENTS.md` - AI agent workflow
- `PRD.md` - Product requirements
- `docs/TELEGRAM_BOT_REQUIREMENTS.md` - Technical specs

---

## 📊 Progress Tracking

Current sprint status:
```bash
bd status          # Overall status
bd ready           # Unblocked work
bd blocked         # Blocked issues
bd in-progress     # Work in progress
```

---

*Last updated: 2026-02-03*
*For questions, consult the team or check `docs/TROUBLESHOOTING.md`*

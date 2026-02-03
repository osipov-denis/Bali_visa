# Developer Onboarding Guide

**Project:** Bali Visa Auto-Extension - Telegram Bot
**For:** New developers joining the project
**Time to Complete:** ~30 minutes

---

## 🎯 What This Project Does

Automates Bali visa extension process through:
1. **Telegram Bot** - User interface for visa management
2. **Backend API** - Business logic for visa checking
3. **Notifications** - Alerts when visa expires soon

**Current Status:** Design Phase (brainstorm v1 complete)

---

## 📚 Documentation Map

### Must Read (First 30 min)
| File | Time | Why |
|------|------|-----|
| `README.md` | 5 min | Project overview |
| `docs/TELEGRAM_BOT_REQUIREMENTS.md` | 15 min | **KEY** - All requirements |
| `COLLABORATION.md` | 10 min | Team workflow |

### Reference (Read as needed)
| File | When to read |
|------|--------------|
| `docs/TELEGRAM_BOT_DESIGN.md` | Before coding architecture |
| `PRD.md` | Understanding product vision |
| `AGENTS.md` | When using AI agents |
| `docs/TROUBLESHOOTING.md` | When debugging |

---

## 🛠️ Development Environment Setup

### Step 1: Install Dependencies (5 min)

```bash
# Python 3.11+ required
python --version

# Clone repository
git clone <repo-url>
cd Bali_visa

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install Python packages
pip install -r requirements.txt

# Install Playwright browser
playwright install chromium
```

### Step 2: Configure Environment (3 min)

```bash
# Copy environment template
cp config/.env.example config/.env

# Edit config/.env with your settings:
# - EVISA_EMAIL=your_email@example.com
# - EVISA_PASSWORD=your_password
# - TELEGRAM_BOT_TOKEN=your_bot_token
# - TELEGRAM_CHAT_ID=your_chat_id

# ⚠️ NEVER commit config/.env to git!
```

### Step 3: Setup Beads Issue Tracker (5 min)

```bash
# Beads should already be initialized
bd sync

# View current issues
bd list

# Find work to do
bd ready

# Get workflow context
bd prime
```

---

## 🚀 Your First Task

### Option A: Pick an Issue
```bash
# See available issues
bd ready

# Start working on an issue
bd start Bali_visa-i123

# Mark as complete when done
bd close Bali_visa-i123
```

### Option B: Create New Issue
```bash
bd create "Implement user authentication" --type feature --priority 1
```

---

## 🤖 Working with AI Agents

### Recommended Workflow

1. **Get Context**
```bash
bd prime > context.txt
cat context.txt
```

2. **Prepare Prompt**
```
I'm working on Bali Visa Telegram Bot project.

Current issue: Bali_visa-i123 - "Implement auth flow"

Requirements:
[PASTE relevant section from TELEGRAM_BOT_REQUIREMENTS.md]

Context from beads:
[PASTE bd prime OUTPUT]

Please implement this feature.
```

3. **Use AI Agent**
- Paste prompt to Claude / ChatGPT / etc.
- Review generated code
- Test locally
- Commit changes

---

## 📂 Project Structure

```
Bali_visa/
├── src/                    # Source code
│   ├── main.py            # Entry point
│   ├── auth.py            # Authentication (skeleton)
│   ├── models.py          # Data models (archived)
│   └── ...
├── docs/                   # Documentation
│   ├── TELEGRAM_BOT_REQUIREMENTS.md  ⭐ KEY FILE
│   ├── TELEGRAM_BOT_DESIGN.md
│   ├── PROMPTS.md
│   └── TROUBLESHOOTING.md
├── config/
│   ├── config.yaml        # App configuration
│   ├── .env.example       # Template
│   └── .env               # 🔐 YOUR LOCAL FILE (not in git)
├── .beads/                 # Issue tracking
│   ├── issues.jsonl       # Shared issues database
│   └── beads.db           # Local database (not in git)
├── archive/                # Legacy docs
└── COLLABORATION.md        # Team workflow
```

---

## 🧪 Testing Your Setup

### Verify Installation

```bash
# 1. Check Python
python --version    # Should be 3.11+

# 2. Check dependencies
pip list | grep playwright

# 3. Check beads
bd --version        # Should be 0.49.3+

# 4. Check configuration
python -c "from dotenv import load_dotenv; load_dotenv('config/.env'); print('✓ .env loaded')"

# 5. Test project import
python -c "import sys; sys.path.insert(0, 'src'); from main import load_config; print('✓ Imports work')"
```

### Run Test Script (if exists)

```bash
python src/main.py --help
# or
pytest tests/  # if tests exist
```

---

## 🔄 Daily Development Workflow

### Morning: Start Session
```bash
cd Bali_visa
source venv/bin/activate
git pull
bd sync
bd prime
bd ready
```

### During Day: Work
```bash
# Pick issue
bd start <id>

# Write code
# ...

# Test changes
python src/main.py

# Commit frequently
git add .
bd sync
git commit -m "feat: implement X"
```

### Evening: Wrap Up
```bash
# Sync everything
bd sync
git push

# Mark issue complete
bd close <id>
```

---

## 🚨 Common Pitfalls

### ❌ DON'T
- Commit `config/.env` to git
- Work without `bd sync`
- Skip reading TELEGRAM_BOT_REQUIREMENTS.md
- Implement features without creating issue first

### ✅ DO
- Run `bd prime` before AI coding sessions
- Read TELEGRAM_BOT_REQUIREMENTS.md before coding
- Sync beads with every commit
- Test locally before pushing

---

## 📞 Getting Help

### Stuck? Check this order:
1. `docs/TROUBLESHOOTING.md`
2. Run `bd doctor`
3. Check `COLLABORATION.md` for workflow
4. Ask team

### Useful Commands
```bash
bd doctor               # Diagnostics
bd prime                # Full context
bd list --status=open   # Open issues
bd list --blocked       # Blocked issues
git log --oneline -10   # Recent commits
```

---

## ✅ Checklist: Onboarding Complete

- [ ] Python 3.11+ installed
- [ ] Virtual environment created
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Playwright installed (`playwright install chromium`)
- [ ] `config/.env` configured from `.env.example`
- [ ] Beads initialized (`bd sync` works)
- [ ] Read `TELEGRAM_BOT_REQUIREMENTS.md`
- [ ] Read `COLLABORATION.md`
- [ ] Can run `bd prime` successfully
- [ ] Can see issues with `bd ready`

**When all checked:** Welcome to the team! 🎉

Pick your first issue and start building!

---

*Questions? Check COLLABORATION.md or ask the team.*

# Bali Visa Auto-Extension - Telegram Bot

**Status:** 🚧 Design Phase (Telegram Bot Architecture)
**Workflow:** AI-First Development with Beads Issue Tracking
**Last Updated:** 2026-02-03

Automatic visa monitoring and extension system for Indonesia e-Visa portal with Telegram bot interface.

## 🚀 Quick Start

1. Install Python 3.11+

2. Install dependencies:
```bash
pip install -r requirements.txt
playwright install chromium
```

3. Configure credentials:
```bash
cp config/.env.example config/.env
```

Edit `config/.env` and add your e-Visa credentials.

4. Run the application:
```bash
python src/main.py
```

## 📂 Project Structure

```
Bali_visa/
├── README.md                 # This file
├── ONBOARDING.md             # Developer onboarding guide
├── COLLABORATION.md          # Team workflow guidelines
├── PRD.md                    # Product Requirements Document
├── AGENTS.md                 # AI agent workflow instructions
├── docs/
│   ├── TELEGRAM_BOT_REQUIREMENTS.md  ⭐ KEY - Technical requirements
│   ├── TELEGRAM_BOT_DESIGN.md        # Detailed architecture
│   ├── PROMPTS.md                     # AI prompt library
│   └── TROUBLESHOOTING.md            # Debugging guide
├── archive/                  # Legacy documentation (Playwright era)
├── config/
│   ├── config.yaml           # Application configuration
│   ├── .env.example          # Environment variables template
│   └── .env                  # 🔐 Your credentials (NOT in git!)
├── src/
│   ├── __init__.py
│   ├── main.py               # Entry point (skeleton)
│   ├── auth.py               # Authentication module (skeleton)
│   └── ...                   # Other modules (skeleton)
├── .beads/
│   ├── issues.jsonl          # Shared issues database
│   └── beads.db              # Local database (NOT in git)
├── requirements.txt
└── .gitignore
```

## 🤝 Contributing

We use **AI-First Development** with Beads issue tracking.

### For New Developers

1. Read `ONBOARDING.md` (30 min setup)
2. Read `COLLABORATION.md` (workflow guide)
3. Study `docs/TELEGRAM_BOT_REQUIREMENTS.md` (key requirements)

### Daily Workflow

```bash
# Start session
bd prime              # Get workflow context
bd ready              # Find unblocked work

# Work on issue
bd start <id>         # Track progress
# ... write code ...
bd close <id>         # Complete issue

# Sync changes
bd sync               # Commit beads changes
git commit -m "..."
git push
```

### Working with AI Agents

Before using AI agents, run:
```bash
bd prime > context.txt
```

Share the output with the agent along with relevant requirements from `TELEGRAM_BOT_REQUIREMENTS.md`.

See `AGENTS.md` for detailed AI workflow instructions.

## Configuration

Edit `config/config.yaml` to customize:
- Expiration threshold (default: 15 days)
- Browser settings
- Logging level

## Security

- Never commit your `.env` file
- Credentials are stored in environment variables
- Use `.env.example` as a template

## 📊 Development Status

### Current Phase: Design Complete ✅
- [x] Requirements defined (TELEGRAM_BOT_REQUIREMENTS.md)
- [x] Architecture designed (TELEGRAM_BOT_DESIGN.md)
- [x] Issue tracking configured (Beads)
- [x] Team workflow documented (COLLABORATION.md)

### Next Phase: Implementation 🚧
- [ ] Backend API setup
- [ ] Telegram bot authentication
- [ ] Group management
- [ ] Localization system
- [ ] e-Visa portal integration

Track progress with: `bd status`

## 🔧 Troubleshooting

**Problem:** Beads commands not working
```bash
bd doctor    # Run diagnostics
```

**Problem:** Configuration errors
```bash
python -c "from dotenv import load_dotenv; load_dotenv('config/.env'); print('✓ .env OK')"
```

**Problem:** Import errors
```bash
pip install -r requirements.txt
playwright install chromium
```

See `docs/TROUBLESHOOTING.md` for detailed solutions.

## 📄 Documentation

| Document | Purpose | Audience |
|----------|---------|----------|
| `ONBOARDING.md` | New developer setup | New team members |
| `COLLABORATION.md` | Team workflow | All developers |
| `TELEGRAM_BOT_REQUIREMENTS.md` | Technical specs | Developers + AI |
| `TELEGRAM_BOT_DESIGN.md` | Architecture | Developers |
| `PRD.md` | Product vision | Product + Dev |
| `AGENTS.md` | AI workflow | AI agents |
| `TROUBLESHOOTING.md` | Debugging | All developers |

## 🔒 Security

**CRITICAL:** Never commit `config/.env` to git!

- Credentials stored in environment variables
- Use `config/.env.example` as template
- `.env` is in `.gitignore`
- Beads database (`.beads/beads.db`) is local only

## 📞 Support

- Check `docs/TROUBLESHOOTING.md` first
- Run `bd doctor` for diagnostics
- Review `COLLABORATION.md` for workflow issues
- Check `bd prime` for workflow context

---

**Version:** 2.0 (Telegram Bot Architecture)
**Last Updated:** 2026-02-03
**Issue Tracker:** Beads (bd)

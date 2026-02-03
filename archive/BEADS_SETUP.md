# Beads Configuration Plan

**Project:** Bali Visa Auto-Extension
**Date:** 2026-02-02
**Beads Version:** 0.49.1

---

## Current Status

### ✅ Completed
- [x] Beads installed (v0.49.1)
- [x] Database initialized (.beads/beads.db)
- [x] .gitignore configured correctly
  - `.beads/*` ignored
  - `!.beads/issues.jsonl` tracked
  - `!.beads/.gitignore` tracked
- [x] Issues can be created and tracked
- [x] Basic functionality working

### ⚠️ Issues Identified

1. **Daemon Performance**
   - Daemon takes >5 seconds to start
   - Running in direct mode instead of daemon mode
   - Impact: Slower command execution

2. **Git Integration**
   - Missing `pre-push` git hook
   - No sync-branch configured
   - Issues.jsonl not committed yet
   - Impact: Manual sync required

3. **Claude Integration**
   - No beads plugin installed
   - No automatic workflow context
   - No slash commands available
   - Impact: Manual beads usage only

4. **Documentation**
   - No AGENTS.md or CLAUDE.md
   - No workflow documentation for AI agents
   - Impact: No automatic context injection

---

## Configuration Plan

### Priority 1: Git Sync Setup (Required for Collaboration)

**Goal:** Enable automatic syncing of issues between git commits

**Steps:**
1. **Stage and commit current changes**
   ```bash
   git add .beads/issues.jsonl .beads/.gitignore .gitignore src/models.py
   git commit -m "chore: configure beads tracking and fix Unicode error"
   ```

2. **Install git hooks**
   ```bash
   bd hooks install
   ```
   - Creates `pre-push` hook to prevent desync
   - Validates JSONL before push

3. **Test sync**
   ```bash
   bd sync
   ```
   - Should commit issues.jsonl changes
   - Push to beads branch (if sync-branch configured)

**Expected Result:**
- Issues automatically tracked in git
- No more "sync divergence" warnings
- Safe to work across multiple machines

---

### Priority 2: Sync-Branch Setup (Optional, Recommended for Teams)

**Goal:** Isolate beads commits from main development branch

**When to use:**
- Working with a team
- Want clean main branch history
- Need to keep beads changes separate

**Steps:**
1. **Create sync branch**
   ```bash
   bd migrate sync beads
   ```
   - Creates `beads` branch for issues
   - Configures automatic sync to that branch

2. **Configure auto-push (optional)**
   ```bash
   bd config set auto_push true
   ```

3. **Push sync branch**
   ```bash
   git push -u origin beads
   ```

**Alternative: No Sync-Branch (Simpler)**
- Keep beads commits on main branch
- Works fine for solo projects
- Less git complexity

**Recommendation for this project:**
- Skip sync-branch for now (solo project)
- Can add later if collaborating

---

### Priority 3: Claude Integration (Recommended)

**Goal:** Enable automatic workflow context for Claude

**Option A: Plugin Installation (Best)**

Requirements:
- Claude Code CLI with plugin support
- Access to beads marketplace

Steps:
```bash
# In Claude Code session
/plugin install beads@beads-marketplace
```

Benefits:
- Automatic context injection on session start
- Slash commands: /bd, /issues, /sprint
- MCP tools for issue management
- Workflow context recovery before compaction

**Option B: CLI-Only Mode (Alternative)**

Steps:
```bash
bd setup claude
```

Creates hooks:
- `SessionStart`: Injects workflow context
- `PreCompact`: Saves context before compaction

Benefits:
- No plugin needed
- Automatic context injection (~50-2k tokens)
- Works with any Claude interface

**Recommendation for this project:**
- Try Option A first (plugin)
- Fall back to Option B if plugin unavailable

---

### Priority 4: Agent Documentation (Recommended)

**Goal:** Help AI agents understand workflow

**Steps:**
1. **Create agent documentation**
   ```bash
   bd onboard
   ```
   - Creates `AGENTS.md` with workflow guidance
   - Documents bd commands and patterns
   - Explains issue lifecycle

2. **Review and customize AGENTS.md**
   - Add project-specific workflow
   - Document naming conventions
   - Add examples of good issues

**Alternative: Local Documentation**

For documentation not committed to repo:
```bash
mkdir -p .claude
cat > .claude/claude.local.md << 'EOF'
# Beads Workflow for Claude

This project uses beads (bd) for issue tracking.

## Common Commands
- `bd list` - Show open issues
- `bd create "title" --description "..." --type bug` - Create issue
- `bd start <id>` - Start working on issue
- `bd close <id>` - Close issue

## Workflow
1. Check `bd list` at session start
2. Create issues for bugs/features discovered
3. Link related issues with --blocks
4. Close issues when work complete
5. Run `bd sync` to commit changes
EOF
```

Add to .gitignore:
```bash
echo "claude.local.md" >> .gitignore
```

**Recommendation for this project:**
- Use local documentation (claude.local.md)
- Keep workflow private for now

---

### Priority 5: Daemon Optimization (Low Priority)

**Goal:** Improve daemon startup time

**Possible causes:**
- Large git repository
- Slow filesystem (Windows/MINGW)
- Database fragmentation

**Steps to investigate:**
1. **Check daemon logs**
   ```bash
   tail -50 .beads/daemon.log
   ```

2. **Run detailed diagnostics**
   ```bash
   bd doctor --check=daemon
   ```

3. **Try compact database**
   ```bash
   bd compact
   ```

4. **Restart daemon**
   ```bash
   pkill bd
   bd status
   ```

**If still slow:**
- Direct mode works fine for solo projects
- Daemon mainly helps with multi-session sync
- Not critical if you're only user

---

### Priority 6: Clean Test Data (Optional)

**Goal:** Remove test issues from production database

**Steps:**
```bash
# Check for test pollution
bd doctor --check=pollution

# Review test issues
bd list --all --filter status:closed

# Delete test issue
bd delete Bali_visa-i07 --force
```

**Recommendation:**
- Keep test issue for now (useful reference)
- Clean up before production deployment

---

## Recommended Execution Order

### Minimal Setup (5 minutes)
For solo developer, basic functionality:

1. ✅ Commit current changes (Priority 1, step 1)
2. ⏭️ Skip sync-branch (not needed solo)
3. ⏭️ Skip Claude plugin (manual bd usage fine)
4. ✅ Create .claude/claude.local.md (Priority 4)
5. ⏭️ Skip daemon optimization (works in direct mode)

```bash
# Quick setup commands
git add .beads/issues.jsonl .beads/.gitignore .gitignore src/models.py
git commit -m "chore: configure beads tracking"
bd hooks install
mkdir -p .claude
# Create claude.local.md with workflow notes
```

### Full Setup (30 minutes)
For team collaboration, optimal experience:

1. ✅ Commit current changes (Priority 1)
2. ✅ Install git hooks (Priority 1)
3. ✅ Configure sync-branch (Priority 2)
4. ✅ Install Claude plugin (Priority 3)
5. ✅ Create AGENTS.md (Priority 4)
6. ✅ Optimize daemon (Priority 5)
7. ✅ Clean test data (Priority 6)

---

## Next Steps

**Choose your setup level:**

**A) Quick & Minimal (Recommended for now)**
- Commit beads files
- Install hooks
- Add local workflow docs
- Start using bd for issue tracking

**B) Full Professional Setup**
- All of A, plus:
- Sync-branch configuration
- Claude plugin integration
- Team documentation
- Daemon optimization

**Current Recommendation:**
- Go with Option A (Quick & Minimal)
- Test workflow for a week
- Upgrade to Option B if collaborating or need more features

---

## Verification Checklist

After setup, verify:

- [ ] `bd status` runs without errors
- [ ] `bd list` shows current issues
- [ ] `bd create` works correctly
- [ ] `git status` shows .beads/issues.jsonl tracked
- [ ] `bd doctor` shows <10 warnings
- [ ] Issues persist after git commit/push
- [ ] Claude can see workflow context (if plugin installed)

---

## Troubleshooting

### "Daemon took too long to start"
- **Solution:** Work in direct mode (current behavior)
- **Impact:** Minimal (slightly slower commands)
- **Fix:** Try daemon optimization steps if needed

### "Issues not syncing to git"
- **Solution:** Run `bd sync` manually
- **Check:** `git status` should show .beads/issues.jsonl changes
- **Fix:** Ensure .gitignore configured correctly

### "JSONL content has changed since last import"
- **Solution:** Run `bd sync` to resolve divergence
- **Prevent:** Use git hooks (Priority 1, step 2)

### "Test pollution detected"
- **Solution:** Run `bd doctor --check=pollution` and delete test issues
- **Impact:** Minimal (just clutters issue list)

---

## References

- Beads Documentation: https://github.com/steveyegge/beads
- Plugin Documentation: https://github.com/steveyegge/beads/blob/main/docs/PLUGIN.md
- Git Hooks Examples: https://github.com/steveyegge/beads/tree/main/examples/git-hooks

---

*Last Updated: 2026-02-02*
*Author: Claude Sonnet 4.5*

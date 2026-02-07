# Telegram Bot Requirements

**Project:** Bali Visa Auto-Extension - Telegram Bot Interface
**Version:** 1.0
**Last Updated:** 2026-02-07
**Status:** MVP Implementation - Menu System Complete

---

## 📋 Core Requirements Summary

### 1. Localization (Hybrid Model)

**REQ-LOC-001: Hybrid Language Architecture**
- Bot always has: English + 1 local language
- MVP local language: Russian (ru)
- Future: unlimited local languages (ar, es, zh, etc.)

**REQ-LOC-002: Language Switching**
- UI language switches based on "language token" in user session
- Language selector button in main menu header
- Default language: based on user's Telegram language settings

**REQ-LOC-003: Backend Language**
- Backend API: English only
- Database: all data stored in English
- Localization tables: stored in bot frontend, not backend

**REQ-LOC-004: Scalability**
- Architecture supports N bots → 1 backend
- Each bot can have different language pair (e.g., EN+AR, EN+ES)
- Backend remains language-agnostic

**Related files:**
- Architecture design: TELEGRAM_BOT_DESIGN.md (when created)
- Database schema: localization tables

**Conflicts:** None

---

### 2. User Management (Group/Batch Model)

**REQ-USER-001: Group Terminology**
- Use "Group" instead of "Family"
- Allows friends/colleagues to share account
- More flexible than family-only model

**REQ-USER-002: Group Size Limit**
- Maximum 6 participants per group
- Counter display: (3/6) showing current/max
- Need to verify UI usability at 6 participants

**REQ-USER-003: Participant Roles**
- No role hierarchy (all equal access)
- Each participant has own visa data
- Group admin: person who created the group (future feature)

**Related requirements:**
- REQ-OCR-001: Passport scanning for adding participants
- REQ-CRED-001: Each participant has own e-Visa credentials

**Conflicts:** None

---

### 3. Document Upload & Processing

**REQ-DOC-001: Standard Telegram Attachment**
- Use native Telegram 📎 (attachment) button
- Do NOT create custom upload buttons
- Show text instructions only

**REQ-DOC-002: Upload Instructions**
- Clear text guidance on what to upload
- Photo quality requirements
- Expected document type

**REQ-OCR-001: Passport Scanning (WOW Effect)**
- Adding participant starts with passport photo upload
- Automatic data extraction from passport
- No mention of "OCR" in UI (say "reading document")

**REQ-OCR-002: Processing Flow**
- Show "Читаем документ..." / "Reading document..."
- No progress bar (unknown processing time)
- Timeout: 1 minute max
- If timeout: separate retry flow (TBD)

**REQ-OCR-003: Auto-fill Data**
- Extract: name, surname, DOB, gender, nationality, passport number, dates
- Extract passport photo
- Present for user confirmation
- Option to edit manually if errors

**Related requirements:**
- REQ-USER-002: OCR used when adding participants
- REQ-RETRY-001: Retry flow if OCR fails (to be designed)

**Conflicts:** None

---

### 4. E-Visa Account Management

**REQ-CRED-001: Account Options**
- Option 1: "I have an account" → enter credentials
- Option 2: "Create new account" → automated registration
- Option 3: "Skip" → add credentials later

**REQ-CRED-002: Automated Account Creation (WOW Effect)**
- User provides: email only
- Password: auto-generate OR user input
- Bot creates account on evisa.imigrasi.go.id automatically
- Sends credentials to user after creation

**REQ-CRED-003: Password Generation**
- Strong password generation (16+ chars, mixed)
- User can copy credentials
- Email confirmation sent to user's email

**REQ-CRED-004: Security**
- All credentials encrypted in database
- Hybrid security: encrypted storage + confirmation for critical ops
- No credentials in logs or UI (except masked)

**Related requirements:**
- REQ-SEC-001: Encryption standards
- REQ-NOTIF-001: Send credentials via secure channel

**Conflicts:** None

---

### 5. Menu Structure & Navigation

**REQ-MENU-001: Menu-Driven UI**
- Primary interaction: inline keyboard buttons
- Minimal text commands
- Clear breadcrumbs ("◀️ Back" always present)

**REQ-MENU-002: Main Menu Modules**
- 📄 My Visas
- 📁 Documents
- 👥 Group
- ⚙️ Settings

**Note:** "⚡ Actions" module removed - redundant. All actions available contextually from visa/document screens + quick actions on main menu.

**REQ-MENU-003: Quick Actions**
- Dynamic section on main menu
- Context-aware (appears when action needed)
- Example: "🚨 Extend visa" if expiring < 15 days

**REQ-MENU-004: Consistent Action Patterns**
- Visa actions: [🔄 Update | 📋 Details | ⚠️ Extend]
- Document actions: [👁️ View | 🔄 Replace | 🗑️ Delete]
- Same pattern repeated throughout UI

**Related requirements:**
- REQ-LOC-001: All menu items localized

**Conflicts:** None

---

### 6. Versioning & Phased Rollout

**REQ-VER-001: Version Roadmap**
- v1.0: Notifications + Status Check
- v1.1: Visa Extension
- v1.2: Document Upload
- v2.0: Multi-visa + Group + Analytics

**REQ-VER-002: Feature Hiding**
- Features not available in current version: hidden (not disabled)
- Example: "📊 History" only appears in v2.0
- Smooth rollout when upgrading

**REQ-VER-003: Module Availability**
| Module     | v1.0 | v1.1 | v1.2 | v2.0 |
|------------|------|------|------|------|
| My Visas   | ✅   | ✅   | ✅   | ✅   |
| Actions    | ❌   | ✅   | ✅   | ✅   |
| Documents  | ❌   | ❌   | ✅   | ✅   |
| Group      | ❌   | ❌   | ❌   | ✅   |
| History    | ❌   | ❌   | ❌   | ✅   |
| Settings   | ✅   | ✅   | ✅   | ✅   |

**Related requirements:**
- All feature requirements tagged with version number

**Conflicts:** None

---

### 7. Data Storage & Sync

**REQ-DATA-001: Database-Only Sync**
- Telegram bot module: async from other modules
- All events synchronized only via database
- No direct API calls between modules

**REQ-DATA-002: Event-Driven Architecture**
- Bot writes events to DB
- Other modules read from DB
- Decoupled architecture

**REQ-DATA-003: Data Models**
- Users (participants)
- Visas (linked to users)
- Documents (linked to users)
- Events/History (all actions logged)
- Settings (per user)

**Related requirements:**
- Architecture design in ARCHITECTURE.md
- Database schema design (TBD)

**Conflicts:** None

---

### 8. History & Analytics Module

**REQ-HIST-001: Simplification Decision**
- Full history module may be excessive for regular users
- Resembles log dump rather than useful feature
- Decision: move to post-MVP or remove entirely

**REQ-HIST-002: Alternative Approach**
- Consider simple "Recent activity" (last 5-10 events)
- Statistics dashboard (counts, not full logs)
- Export feature for advanced users

**REQ-HIST-003: Post-MVP Review**
- Collect user feedback in v1.0-v1.2
- Decide on history module necessity
- Implement only if requested

**Related requirements:**
- REQ-VER-001: History module marked as v2.0+
- May be postponed or removed

**Conflicts:**
- Initial design included full history module
- User feedback: may be too complex
- **Resolution:** Simplify or postpone to post-MVP

---

### 9. Error Handling & Retry Logic

**REQ-ERR-001: OCR Timeout Handling**
- Max wait time: 1 minute
- If timeout: display error message
- Retry flow: to be designed separately

**REQ-ERR-002: Account Creation Failures**
- Handle: email already exists, invalid email, portal down
- Clear error messages
- Option to retry or enter credentials manually

**REQ-ERR-003: Network Errors**
- Graceful degradation
- User-friendly error messages
- Retry button

**Related requirements:**
- REQ-OCR-002: 1-minute timeout for document processing
- REQ-CRED-002: Account creation error handling

**Conflicts:** None

**To be designed:**
- Detailed retry flows for each error type
- Error message localization

---

## 🔗 Requirement Dependencies

```
REQ-LOC-001 (Localization)
    └── REQ-MENU-001 (All menu items)
    └── REQ-ERR-003 (Error messages)

REQ-USER-001 (Group model)
    └── REQ-USER-002 (6 participant limit)
    └── REQ-OCR-001 (Add participant via passport)

REQ-OCR-001 (Passport scanning)
    └── REQ-DOC-001 (Upload via Telegram button)
    └── REQ-OCR-002 (Processing flow)
    └── REQ-OCR-003 (Auto-fill data)
    └── REQ-ERR-001 (Timeout handling)

REQ-CRED-001 (Account options)
    └── REQ-CRED-002 (Auto account creation)
    └── REQ-CRED-003 (Password generation)
    └── REQ-CRED-004 (Security/encryption)
    └── REQ-ERR-002 (Error handling)

REQ-VER-001 (Versioning)
    └── REQ-VER-002 (Feature hiding)
    └── REQ-VER-003 (Module availability)
```

---

## ⚠️ Known Conflicts & Resolutions

### Conflict 1: History Module Complexity
**Requirements in conflict:**
- REQ-VER-003: History module planned for v2.0
- REQ-HIST-001: History module may be too complex/unnecessary

**Discussion:**
- Initial design: full event history with filters, details, export
- User feedback: resembles log dump, not useful for regular users
- Alternative: simplified "recent activity" view

**Resolution:**
- Move full history to post-MVP backlog
- Implement simple activity log in v2.0
- Collect user feedback before building full history module

**Status:** ✅ Resolved

---

## 📝 Design Decisions Log

### Decision 1: Group vs Family Terminology
**Date:** 2026-02-02
**Context:** Need flexible model for visa management
**Options:**
- A) "Family" - implies family members only
- B) "Group" - flexible, allows friends/colleagues

**Decision:** Use "Group" terminology
**Rationale:** More flexible, supports various use cases
**Requirements affected:** REQ-USER-001

---

### Decision 2: OCR as WOW Effect
**Date:** 2026-02-02
**Context:** Simplify participant onboarding
**Decision:** Start participant addition with passport photo upload + auto-extraction
**Rationale:** Minimizes manual data entry, impressive UX
**Requirements affected:** REQ-OCR-001, REQ-OCR-003

---

### Decision 3: Automated Account Creation
**Date:** 2026-02-02
**Context:** Reduce friction in getting started
**Decision:** Offer automated e-Visa account creation via bot
**Rationale:** Super fast onboarding without opening website
**Requirements affected:** REQ-CRED-002, REQ-CRED-003

---

### Decision 4: Standard Telegram Upload
**Date:** 2026-02-02
**Context:** How to upload documents
**Decision:** Use native Telegram 📎 button, no custom UI
**Rationale:** Familiar UX, less development, native feel
**Requirements affected:** REQ-DOC-001

---

### Decision 5: No Progress Bar for OCR
**Date:** 2026-02-02
**Context:** Unknown processing time for document reading
**Decision:** Show "processing..." text, no progress bar, 1-min timeout
**Rationale:** Cannot accurately estimate OCR time
**Requirements affected:** REQ-OCR-002

---

### Decision 6: Remove "Actions" Module
**Date:** 2026-02-02
**Context:** Menu structure optimization
**Decision:** Remove "⚡ Actions" module from main menu
**Rationale:**
- All actions accessible from context (visa details, documents)
- Critical actions shown as "Quick Actions" on main screen
- Reduces navigation depth
- Eliminates redundancy
**Requirements affected:** REQ-MENU-002
**Alternative considered:** Keep Actions module - rejected as redundant

---

### Decision 7: Visa Archive Feature
**Date:** 2026-02-02
**Context:** User left country, visa no longer relevant
**Decision:** Add archive/unarchive functionality for visas
**Rationale:**
- Stop auto-checks and notifications for inactive visas
- Preserve data without deletion
- Common use case: user travels back and forth
**Requirements affected:** REQ-VISA-001 through REQ-VISA-005
**Database impact:** Add `is_archived` boolean field to visas table

---

### 10. Visa Archive/Tracking Management

**REQ-VISA-001: Archive Inactive Visas**
- User can archive visa to stop tracking
- Archived visa: no auto-checks, no notifications
- Use cases: left country, visa expired, not planning renewal
- Data preserved (not deleted)

**REQ-VISA-002: Archive/Active Status**
- Visa status: Active (tracked) or Archived (not tracked)
- Active visas: shown in main list, auto-checked, notifications sent
- Archived visas: separate section "📦 Archive", read-only mode

**REQ-VISA-003: Archive Button**
- Button: "📦 Архивировать визу" in visa details
- Confirmation dialog required
- Explain what happens (no checks, no notifications)

**REQ-VISA-004: Unarchive/Restore**
- Archived visa can be restored to active tracking
- Button: "✅ Возобновить отслеживание"
- Immediate effect: auto-checks resume, notifications enabled

**REQ-VISA-005: Archive Display**
- Main visa list: Active visas first, Archive section collapsed
- "📦 Архив (N)" - click to expand
- Visual indicator: 📦 icon, grayed out, "АРХИВ" status

**Related requirements:**
- REQ-MENU-002: Visa list shows active/archived separation
- REQ-DATA-001: Database needs `is_archived` boolean field

**Conflicts:** None

**Rationale:**
- User left country - visa irrelevant, but don't want to delete data
- Avoid spam notifications for expired/inactive visas
- Keep historical records for future reference

---

### 11. UI/UX Simplification for MVP

**REQ-UI-001: Breadcrumbs in Headers**
- All screens show navigation path: "Settings → Security"
- User always knows depth level
- Consistent pattern across all screens

**REQ-UI-002: Simplified Settings**
- MVP: Single settings screen (no deep nesting)
- Only essential settings: language, notifications toggle, help, delete data
- Advanced settings: post-MVP

**REQ-UI-003: Default Settings (Opinionated Approach)**
- Hardcoded optimal defaults for MVP
- No customization needed for most users
- Reduces data model complexity

**Default Settings (MVP):**
- Visa expiry notifications: 30, 15, 7, 3 days before
- Auto-check frequency: daily at 09:00 WITA
- Notification hours: 09:00 - 21:00
- Critical action confirmation: always enabled
- Log retention: 90 days

**REQ-UI-004: Settings Priority**
- Core screens > Settings screens
- Settings development: last priority
- Only build what's absolutely necessary for MVP

**Related requirements:**
- REQ-VER-001: Settings expansion in future versions
- REQ-DATA-001: Simpler data model without complex settings

**Conflicts:** None

**Rationale:**
- Focus development on core features
- Reduce complexity and time to market
- Most users don't customize settings anyway
- Can expand based on user feedback

---

## 🎯 Next Steps

1. **State machine:** Define all bot states and transitions
2. **User flows:** Detailed step-by-step scenarios for main screens
3. **Onboarding flow:** First-time user experience
4. **API contract:** Define bot ↔ backend API
5. **Database schema:** Design tables for bot data
6. **Error flows:** Design retry logic for timeouts/failures

---

## 📎 Related Documents

- PRD.md - Product Requirements
- ARCHITECTURE.md - System Architecture
- ROADMAP.md - Development Roadmap
- TELEGRAM_BOT_DESIGN.md - Detailed UI/UX Design (to be created)
- TELEGRAM_BOT_MENU_ARCHITECTURE.md - Menu-Driven Architecture Documentation

---

## ✅ Implementation Status

**Last Updated:** 2026-02-07

### Menu-Driven Architecture (v1.0 MVP)

| Requirement | Status | Implementation Notes |
|-------------|--------|---------------------|
| REQ-MENU-001 | ✅ Implemented | Menu-driven UI with inline keyboards |
| REQ-MENU-002 | ✅ Implemented | All 4 main menu modules created |
| REQ-MENU-003 | ✅ Implemented | Back button navigation on all screens |
| REQ-LOC-001 | ✅ Implemented | Localization: EN, RU, ID supported |
| REQ-VER-001 | ✅ MVP | v1.0 with My Visas + Settings (placeholders) |
| REQ-VER-002 | ✅ Implemented | Features hidden by version (Documents v1.2, Group v2.0) |

### Completed Tasks (2026-02-07)

1. ✅ **Task 1:** Create menu structure data model (7ff02ec)
   - Created `src/telegram/menus.py`
   - Implemented `MenuButton` and `MainMenu` classes
   - Added `get_menu_text()` localization function

2. ✅ **Task 2:** Create main menu handler (9822b61)
   - Implemented `cmd_start_menu()` handler
   - Replaces linear onboarding flow
   - Shows main menu with inline keyboard

3. ✅ **Task 3:** Add menu callback handlers (4df1a84)
   - Implemented `handle_main_menu_callback()`
   - Added handlers: My Visas, Documents, Group, Settings
   - Version-based feature hiding implemented

4. ✅ **Task 4:** Add back button navigation (41d3d52)
   - Implemented `handle_back_to_main()` handler
   - All screens have back button to main menu
   - Filter: `F.data == 'menu_back_main'`

5. ✅ **Task 5:** Update bot startup (cb704aa)
   - Verified `src/telegram/__init__.py` exports router
   - Verified `start_bot_simple.py` uses handlers_new
   - Bot startup configuration tested

6. ✅ **Task 6:** Remove old linear onboarding code (035d05c)
   - Removed `OnboardingStates` class
   - Removed old handlers: callback_language, handle_passport_*, handle_evisa_*
   - Cleaned up unused FSM imports

7. ✅ **Task 7:** Add E2E tests (e42d050)
   - Created `tests/telegram/test_menu_e2e.py`
   - Tests complete navigation flow
   - Tests localization for all languages
   - Tests callback data format

8. ✅ **Task 8:** Documentation (current commit)
   - Created `TELEGRAM_BOT_MENU_ARCHITECTURE.md`
   - Updated this file with implementation status

### Remaining MVP Work (v1.0)

| Feature | Status | Priority |
|---------|--------|----------|
| My Visas - Add/Edit/Delete visas | 🔜 Pending | High |
| Settings - Language switching | 🔜 Pending | Medium |
| Settings - Notification preferences | 🔜 Pending | Low |
| Database integration | 🔜 Pending | High |
| Backend API integration | 🔜 Pending | High |

### Post-MVP Features

| Version | Feature | Status |
|---------|---------|--------|
| v1.1 | My Visas actions (CRUD operations) | 🔜 Planned |
| v1.2 | Documents module with OCR | 🔜 Planned |
| v2.0 | Group module | 🔜 Planned |
| v2.0+ | History & Analytics (if needed) | 🔜 Under Review |

### Technical Notes

- **Architecture:** Stateless menu navigation (no linear FSM)
- **Storage:** Redis FSM for user preferences only
- **Localization:** All strings support EN/RU/ID
- **Testing:** Full test coverage (unit, integration, E2E)
- **Code Quality:** All commits follow TDD (RED → GREEN → commit)

---

*This is a living document. All new requirements from discussions should be added here.*
*Last updated: 2026-02-02 by brainstorming session*

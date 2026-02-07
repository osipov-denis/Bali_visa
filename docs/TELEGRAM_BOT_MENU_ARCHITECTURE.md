# Telegram Bot Menu Architecture

## Overview

The Bali Visa Assistant bot uses a menu-driven UI with inline keyboards, as specified in TELEGRAM_BOT_REQUIREMENTS.md (REQ-MENU-001). This architecture replaces the previous linear onboarding flow with a stateless, navigation-based system.

## Architecture Principles

1. **Menu-Driven UI**: All interactions happen through inline keyboard menus
2. **Stateless Navigation**: Users can navigate freely without completing a linear flow
3. **Localization Support**: All menus support English, Russian, and Indonesian
4. **Version Control**: Features are hidden based on version roadmap
5. **Back Navigation**: Every screen has a back button to return to the main menu

## Menu Structure

```
Main Menu (/start)
├── 📄 My Visas (v1.0)
│   └── ◀️ Back to Main Menu
├── 📁 Documents (v1.2 - hidden in MVP)
│   └── ◀️ Back to Main Menu
├── 👥 Group (v2.0 - hidden in MVP)
│   └── ◀️ Back to Main Menu
└── ⚙️ Settings (v1.0)
    └── ◀️ Back to Main Menu
```

## Components

### Menu Structure (`src/telegram/menus.py`)

**Classes:**
- `MenuButton`: Represents a single menu button with localized labels
- `MainMenu`: Main menu structure with 4 buttons

**Functions:**
- `get_menu_text(menu_name, language)`: Returns localized menu text

### Handlers (`src/telegram/handlers_new.py`)

**Main Menu Handler:**
- `cmd_start_menu`: Handles `/start` command, shows main menu

**Menu Callback Handlers:**
- `handle_main_menu_callback`: Routes all menu button clicks
- `handle_my_visas_menu`: Shows My Visas screen (v1.0)
- `handle_documents_menu`: Shows Documents screen (v1.2 - not available message)
- `handle_group_menu`: Shows Group screen (v2.0 - not available message)
- `handle_settings_menu`: Shows Settings screen (v1.0)

**Navigation Handler:**
- `handle_back_to_main`: Returns user to main menu from any screen

**Utility Handlers:**
- `cmd_reset`: Clears user state
- `cmd_help`: Shows help message
- `get_message`: Returns localized messages

## Navigation Pattern

### Callback Data Format

All menu interactions use callback queries with the following format:

- **Main menu buttons**: `menu_<button_id>`
  - Example: `menu_my_visas`, `menu_documents`, `menu_settings`
- **Back button**: `menu_back_main`

### State Management

- User preferences (language) stored in FSM state
- No linear onboarding states (removed)
- Stateless menu navigation - users can jump between screens

### User Flow

1. User sends `/start`
2. Bot clears any existing state
3. Bot shows main menu with 4 options
4. User clicks a button → callback to handler
5. Handler shows submenu with back button
6. User can click back to return to main menu

## Version Control

Features are hidden/available based on version roadmap:

| Version | Features | Status |
|---------|----------|--------|
| v1.0 | My Visas (placeholder), Settings (placeholder) | ✅ Available |
| v1.1 | Actions in My Visas (add/edit/delete) | 🔜 Planned |
| v1.2 | Documents module with OCR | 🔜 Planned |
| v2.0 | Group module | 🔜 Planned |

### Implementation of Version Control

In the current MVP implementation:
- My Visas and Settings show placeholder content
- Documents and Group show "not available" messages with version info

## Localization

All menu text and button labels support 3 languages:

- **English** (`en`): Default language
- **Russian** (`ru`): Русский
- **Indonesian** (`id`): Bahasa Indonesia

Language is stored in FSM state under `data['language']` and defaults to English.

## File Structure

```
src/telegram/
├── __init__.py           # Exports router
├── menus.py              # Menu structure and localization
└── handlers_new.py       # Menu-driven handlers (replaces old onboarding)

tests/telegram/
├── test_menu_structure.py      # Menu data model tests
├── test_main_menu_handler.py   # Main menu handler tests
├── test_menu_callbacks.py      # Menu callback tests
├── test_navigation.py          # Back navigation tests
├── test_bot_startup.py         # Bot startup configuration tests
├── test_old_handlers_removed.py # Verify old code removed
└── test_menu_e2e.py           # E2E navigation flow tests
```

## Migration from Linear Onboarding

### What Was Removed

- `OnboardingStates` FSM class (language, passport, evisa_email, evisa_password)
- Linear onboarding handlers:
  - `callback_language`
  - `handle_passport_document`
  - `handle_passport_photo`
  - `handle_passport_invalid`
  - `handle_evisa_email`
  - `handle_evisa_password`

### What Was Added

- Menu-driven navigation system
- `MainMenu` and `MenuButton` classes
- Menu callback handlers
- Back button navigation
- Stateless user interaction

## Testing

All menu functionality is covered by tests:

- **Unit tests**: Individual component tests
- **Integration tests**: Handler tests
- **E2E tests**: Complete navigation flow tests

Run tests:
```bash
pytest tests/telegram/test_menu_*.py -v
```

## Future Enhancements

### v1.1 - My Visas Actions
- Add new visa
- Edit existing visa
- Delete visa
- View visa details

### v1.2 - Documents Module
- Upload passport photos
- OCR integration for passport data extraction
- Document management

### v2.0 - Group Module
- Group visa management
- Multi-user support
- Shared documents

## Dependencies

- **aiogram 3.4.1**: Telegram bot framework
- **Redis**: FSM storage for user state
- **PostgreSQL**: User data, visas, documents

## Related Documentation

- `TELEGRAM_BOT_REQUIREMENTS.md`: Requirements specification
- `2026-02-07-telegram-bot-menu-driven-refactor.md`: Implementation plan

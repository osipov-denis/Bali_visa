#!/usr/bin/env python3
"""Check all bot requirements before testing"""
import sys
sys.path.insert(0, '/app')

print("=" * 60)
print("ПРОВЕРКА ТРЕБОВАНИЙ")
print("=" * 60)

# 1. Импорты handlers
print("\n1. Handlers импорт:")
try:
    from telegram_bot import handlers
    print("   ✅ handlers imported")
    print(f"   ✅ start: {hasattr(handlers, 'start')}")
    print(f"   ✅ passport_upload: {hasattr(handlers, 'passport_upload')}")
    print(f"   ✅ handle_menu_buttons: {hasattr(handlers, 'handle_menu_buttons')}")
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

# 2. States
print("\n2. States:")
try:
    from telegram_bot.handlers import (
        LANGUAGE_SELECT, MODE_SELECT, PASSPORT_UPLOAD,
        PASSPORT_CONFIRM, HELP_MENU
    )
    print(f"   ✅ LANGUAGE_SELECT: {LANGUAGE_SELECT}")
    print(f"   ✅ MODE_SELECT: {MODE_SELECT}")
    print(f"   ✅ PASSPORT_UPLOAD: {PASSPORT_UPLOAD}")
    print(f"   ✅ HELP_MENU: {HELP_MENU}")
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

# 3. Database
print("\n3. Database connection:")
try:
    from telegram_bot.database import engine
    from sqlalchemy import text
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print(f"   ✅ DB connected: {result.scalar()}")
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

# 4. OCR
print("\n4. OCR module:")
try:
    from OCR.passport_ocr import extract_passport_data
    print("   ✅ OCR imported")
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

# 5. Bot app
print("\n5. Bot application:")
try:
    from telegram_bot.bot import create_application
    app = create_application()
    print("   ✅ Application created")

    # Check states
    conv_handler = app.handlers[0]
    print(f"   ✅ States: {list(conv_handler.states.keys())[:10]}")
except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ ВСЕ ТРЕБОВАНИЯ ВЫПОЛНЕНЫ")
print("=" * 60)

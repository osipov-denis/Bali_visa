#!/usr/bin/env python3
"""Test passport upload flow"""
import sys
import asyncio
sys.path.insert(0, '/app')

from telegram import Update, Message, User, Chat, PhotoSize
from telegram.ext import ContextTypes
from unittest.mock import Mock, AsyncMock, MagicMock

print("=" * 60)
print("ТЕСТ ПОТОКА ЗАГРУЗКИ ПАСПОРТА")
print("=" * 60)

async def test_passport_upload_flow():
    from telegram_bot.handlers import (
        passport_upload_prompt,
        passport_upload,
        start
    )

    # 1. Create mock update for /start
    print("\n1. Тест /start:")
    update = Mock()
    update.effective_user = Mock()
    update.effective_user.id = 274226474  # Real user ID
    update.effective_user.first_name = "Denis"
    update.effective_user.username = "OsipovDen"
    update.message = Mock()
    update.message.reply_text = AsyncMock()

    context = Mock()
    context.user_data = {}

    # Run start
    try:
        result = await start(update, context)
        print(f"   ✅ start() вернул: {result}")
        print(f"   ✅ user_data['language']: {context.user_data.get('language')}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

    # 2. Simulate mode selection from menu
    print("\n2. Тест выбора режима 'Один человек':")
    update.message.text = "👤 Один человек"

    try:
        from telegram_bot.handlers import handle_menu_buttons
        result = await handle_menu_buttons(update, context)
        print(f"   ✅ handle_menu_buttons() вернул: {result}")
        print(f"   ✅ user_data['mode']: {context.user_data.get('mode')}")

        # Check reply_text calls
        calls = update.message.reply_text.call_args_list
        print(f"   ✅ Отправлено сообщений: {len(calls)}")
        for i, call in enumerate(calls):
            print(f"      {i+1}. {str(call[0][0])[:50]}...")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

    # 3. Test passport upload prompt
    print("\n3. Тест запроса паспорта:")
    try:
        result = await passport_upload_prompt(update, context)
        print(f"   ✅ passport_upload_prompt() вернул: {result}")
        print(f"   ✅ PASSPORT_UPLOAD state: {result}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

    # 4. Test photo upload
    print("\n4. Тест загрузки фото:")

    # Create mock photo
    photo_size = Mock(spec=PhotoSize)
    photo_size.file_id = "test_file_123"
    photo_size.file_size = 1024 * 100  # 100KB

    update.message.photo = [photo_size]
    update.message.document = None

    # Mock file download
    mock_file = Mock()
    mock_file.download_as_bytearray = AsyncMock(return_value=b"fake_photo_data")
    photo_size.get_file = Mock(return_value=mock_file)

    # Mock save_file
    import sys
    sys.path.insert(0, '/app')
    from unittest.mock import patch
    with patch('telegram_bot.handlers.save_file') as mock_save:
        mock_save.return_value = "/tmp/test_passport.jpg"

        with patch('telegram_bot.handlers.scan_passport_async') as mock_ocr:
            mock_ocr.return_value = {
                'passport_number': 'A1234567',
                'full_name': 'DENIS OSIPOV',
                'birth_date': '1990-01-01',
                'nationality': 'RUS',
                'gender': 'M',
                'passport_expiry': '2030-01-01',
                'confidence': 0.95
            }

            try:
                result = await passport_upload(update, context)
                print(f"   ✅ passport_upload() вернул: {result}")

                # Check calls
                print(f"   ✅ save_file вызван: {mock_save.called}")
                print(f"   ✅ scan_passport_async вызван: {mock_ocr.called}")

                # Check reply
                calls = update.message.reply_text.call_args_list
                print(f"   ✅ Отправлено сообщений: {len(calls)}")
                for i, call in enumerate(calls):
                    msg = str(call[0][0])
                    if len(msg) > 100:
                        msg = msg[:100] + "..."
                    print(f"      {i+1}. {msg}")

            except Exception as e:
                print(f"   ❌ Error: {e}")
                import traceback
                traceback.print_exc()
                return False

    print("\n" + "=" * 60)
    print("✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ")
    print("=" * 60)
    return True

if __name__ == "__main__":
    result = asyncio.run(test_passport_upload_flow())
    sys.exit(0 if result else 1)

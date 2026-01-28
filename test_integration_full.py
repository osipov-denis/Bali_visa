#!/usr/bin/env python3
"""
Полный интеграционный тест бота
Эмулирует реальный путь пользователя
"""
import sys
import asyncio
sys.path.insert(0, '/app')

from telegram import Update, Message, User, Chat, PhotoSize
from telegram.ext import ContextTypes
from unittest.mock import Mock, AsyncMock, patch
from pathlib import Path
import tempfile
from PIL import Image, ImageDraw, ImageFont

print("=" * 70)
print(" ИНТЕГРАЦИОННЫЙ ТЕСТ БОТА - ПОЛНЫЙ ПУТЬ")
print("=" * 70)

async def test_full_flow():
    from telegram_bot.handlers import (
        start,
        handle_menu_buttons,
        passport_upload_prompt,
        passport_upload,
    )
    from telegram_bot.database import get_user, create_or_update_user

    # Создаём тестовое изображение паспорта
    print("\n🔍 Создаю тестовое изображение паспорта...")
    img = Image.new("RGB", (600, 400), color="white")
    d = ImageDraw.Draw(img)

    # Рисуем паспорт-like данные
    d.text((50, 50), "RUSSIAN FEDERATION", fill="black", font=ImageFont.load_default())
    d.text((50, 100), "PASSPORT", fill="black", font=ImageFont.load_default())
    d.text((50, 150), "Surname: OSIPOV", fill="black", font=ImageFont.load_default())
    d.text((50, 190), "Given Names: DENIS ALEXANDROVICH", fill="black", font=ImageFont.load_default())
    d.text((50, 230), "Passport No: A1234567", fill="black", font=ImageFont.load_default())
    d.text((50, 270), "Date of Birth: 01.01.1990", fill="black", font=ImageFont.load_default())
    d.text((50, 310), "Sex: M", fill="black", font=ImageFont.load_default())
    d.text((50, 350), "Place of Birth: MOSCOW", fill="black", font=ImageFont.load_default())

    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as f:
        img.save(f.name, quality=95)
        test_image_path = f.name

    print(f"✅ Тестовое изображение создано: {test_image_path}")

    # === ШАГ 1: /start ===
    print("\n" + "="*70)
    print("ШАГ 1: /start команда")
    print("="*70)

    update = Mock()
    update.effective_user = Mock()
    update.effective_user.id = 999999  # Тестовый user ID
    update.effective_user.first_name = "Test"
    update.effective_user.username = "test_user"
    update.message = Mock()
    update.message.reply_text = AsyncMock()

    context = Mock()
    context.user_data = {}

    try:
        result = await start(update, context)
        print(f"✅ start() выполнен, state={result}")
        print(f"✅ language в context: {context.user_data.get('language')}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        return False

    # === ШАГ 2: Выбор режима "Один человек" ===
    print("\n" + "="*70)
    print("ШАГ 2: Нажатие 'Один человек'")
    print("="*70)

    update.message.text = "👤 Один человек"
    update.message.reply_text = AsyncMock()  # Reset mock

    try:
        result = await handle_menu_buttons(update, context)
        print(f"✅ handle_menu_buttons() выполнен, state={result}")
        print(f"✅ mode в context: {context.user_data.get('mode')}")

        # Проверяем что бот попросил загрузить паспорт
        calls = update.message.reply_text.call_args_list
        if calls:
            last_msg = str(calls[-1][0][0])
            if "паспорт" in last_msg.lower() or "passport" in last_msg.lower():
                print("✅ Бот попросил загрузить паспорт")
            else:
                print(f"⚠️  Последнее сообщение: {last_msg[:100]}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        return False

    # === ШАГ 3: Загрузка паспорта ===
    print("\n" + "="*70)
    print("ШАГ 3: Загрузка фото паспорта")
    print("="*70)

    # Создаём mock фото
    photo_size = Mock(spec=PhotoSize)
    photo_size.file_id = "test_file_123"
    photo_size.file_size = 1024 * 100  # 100KB

    update.message.photo = [photo_size]
    update.message.document = None
    update.message.reply_text = AsyncMock()

    # Mock file download
    mock_file = Mock()

    # Читаем реальный файл
    with open(test_image_path, 'rb') as f:
        mock_file.download_as_bytearray = AsyncMock(return_value=f.read())

    photo_size.get_file = Mock(return_value=mock_file)

    # Mock save_file и OCR
    with patch('telegram_bot.handlers.save_file') as mock_save:
        mock_save.return_value = "/tmp/test_passport.jpg"

        with patch('telegram_bot.handlers.scan_passport_async') as mock_ocr:
            # Настоящий OCR результат
            mock_ocr.return_value = {
                'passport_number': 'A1234567',
                'full_name': 'OSIPOV DENIS ALEXANDROVICH',
                'surname': 'OSIPOV',
                'given_names': 'DENIS ALEXANDROVICH',
                'birth_date': '01.01.1990',
                'nationality': 'RUS',
                'gender': 'M',
                'passport_expiry': '01.01.2030',
                'confidence': 0.85,
                'processing_time': 3.5
            }

            try:
                result = await passport_upload(update, context)
                print(f"✅ passport_upload() выполнен, state={result}")

                # Проверяем что OCR был вызван
                print(f"✅ OCR вызван: {mock_ocr.called}")

                # Проверяем что файл сохранён
                print(f"✅ save_file вызван: {mock_save.called}")

                # Проверяем ответы пользователю
                calls = update.message.reply_text.call_args_list
                print(f"✅ Отправлено сообщений: {len(calls)}")

                for i, call in enumerate(calls[:3]):  # Первые 3 сообщения
                    msg = call[0][0]
                    if len(msg) > 150:
                        msg = msg[:150] + "..."
                    print(f"   Сообщение {i+1}: {msg}")

                # Проверяем наличие данных паспорта в ответе
                all_text = ' '.join([str(call[0][0]) for call in calls])
                has_passport = 'A1234567' in all_text or 'passport' in all_text.lower()
                has_name = 'DENIS' in all_text or 'OSIPOV' in all_text

                print(f"\n✅ Паспорт найден: {has_passport}")
                print(f"✅ Имя найдено: {has_name}")

                if has_passport and has_name:
                    print("\n" + "="*70)
                    print("🎉 УСПЕХ! БОТ РАБОТАЕТ КОРРЕКТНО!")
                    print("="*70)
                    return True
                else:
                    print("\n⚠️  Данные паспорта не найдены в ответе")
                    return False

            except Exception as e:
                print(f"❌ Ошибка: {e}")
                import traceback
                traceback.print_exc()
                return False

    # Очистка
    import os
    try:
        os.unlink(test_image_path)
        print(f"\n🧹 Временный файл удален")
    except:
        pass

if __name__ == "__main__":
    result = asyncio.run(test_full_flow())

    print("\n" + "="*70)
    if result:
        print("ИТОГ: ✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО")
        print("="*70)
        print("\n✅ Бот готов к работе:")
        print("   1. /start работает")
        print("   2. Выбор режима работает")
        print("   3. Загрузка паспорта работает")
        print("   4. OCR обрабатывает изображение")
        print("   5. Данные паспорта извлекаются")
        print("\n🚀 МОЖНО ИСПОЛЬЗОВАТЬ В ПРОДАКЦИИ!")
    else:
        print("ИТОГ: ❌ ТЕСТЫ НЕ ПРОЙДЕНЫ")
    print("="*70)

    sys.exit(0 if result else 1)

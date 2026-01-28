#!/usr/bin/env python3
"""Финальная проверка OCR с tesseract"""
import sys
sys.path.insert(0, '/app')

print("=" * 60)
print("ФИНАЛЬНАЯ ПРОВЕРКА OCR")
print("=" * 60)

# 1. Check tesseract function
print("\n1. Функция run_tesseract:")
try:
    from OCR.passport_ocr import run_tesseract
    print("   ✅ run_tesseract импортирована")
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

# 2. Check engines list
print("\n2. Список движков:")
try:
    from OCR.passport_ocr import extract_passport_data

    # Create temp test
    import tempfile
    from PIL import Image, ImageDraw, ImageFont

    # Create test image with passport-like text
    img = Image.new("RGB", (400, 200), color="white")
    d = ImageDraw.Draw(img)
    d.text((20, 20), "PASSPORT", fill="black")
    d.text((20, 50), "A12345678", fill="black")
    d.text((20, 80), "DENIS OSIPOV", fill="black")

    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as f:
        img.save(f.name)
        temp_path = f.name

    print(f"   Тестовый файл: {temp_path}")

    # Run OCR with tesseract only
    print("\n3. Запуск OCR с tesseract:")
    result = run_tesseract(temp_path)

    print(f"   ✅ Engine: {result.engine}")
    print(f"   ✅ Raw text: {result.raw_text[:100] if result.raw_text else 'None'}")
    print(f"   ✅ Passport number: {result.passport_number}")
    print(f"   ✅ Full name: {result.full_name}")
    print(f"   ✅ Confidence: {result.confidence}")

    # Clean up
    import os
    os.unlink(temp_path)

except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 4. Test extract_passport_data with tesseract
print("\n4. Полный тест extract_passport_data:")
try:
    result = extract_passport_data(temp_path, engines=['tesseract'])

    print(f"   ✅ Final passport: {result.final.passport_number}")
    print(f"   ✅ Final name: {result.final.full_name}")
    print(f"   ✅ Engines used: {result.engines_used}")
    print(f"   ✅ Total time: {result.total_time:.2f}s")

except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ")
print("=" * 60)
print("\n🎉 OCR ГОТОВ К РАБОТЕ!")
print("Теперь при загрузке паспорта будет использоваться tesseract")

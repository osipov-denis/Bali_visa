#!/usr/bin/env python3
import pytesseract
from PIL import Image, ImageDraw

print("=" * 60)
print("ПРОВЕРКА TESSERACT OCR")
print("=" * 60)

# Test 1: Tesseract version
print("\n1. Tesseract version:")
try:
    version = pytesseract.get_tesseract_version()
    print(f"   ✅ Version: {version}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 2: Basic OCR
print("\n2. Basic OCR test:")
try:
    # Create test image
    img = Image.new("RGB", (200, 50), color="white")
    d = ImageDraw.Draw(img)
    d.text((10, 10), "TEST123", fill="black")

    # OCR
    text = pytesseract.image_to_string(img)
    print(f"   ✅ OCR result: '{text.strip()}'")
except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback
    traceback.print_exc()

# Test 3: Check passport_ocr module
print("\n3. Passport OCR module:")
try:
    from OCR.passport_ocr import extract_passport_data
    print("   ✅ Module imported")

    # Check what engines are configured
    import sys
    sys.path.insert(0, '/app/OCR')
    import passport_ocr
    print(f"   ✅ OCR engines: {hasattr(passport_ocr, 'extract_passport_data')}")
except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)

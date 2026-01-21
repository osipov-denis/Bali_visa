"""
Test script for Passport OCR module
"""
import asyncio
import sys
import os

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

print("=" * 60)
print("PASSPORT OCR TEST")
print("=" * 60)

# Check dependencies
print("\n1. Checking dependencies...\n")

try:
    import pytesseract
    print("✅ pytesseract installed")
    
    # Check if Tesseract executable exists
    try:
        version = pytesseract.get_tesseract_version()
        print(f"   Tesseract version: {version}")
    except Exception as e:
        print(f"   ⚠️  Tesseract executable not found: {e}")
        print("   Install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki")
except ImportError:
    print("❌ pytesseract NOT installed")

try:
    from PIL import Image
    print("✅ Pillow installed")
except ImportError:
    print("❌ Pillow NOT installed")

try:
    import cv2
    print(f"✅ OpenCV installed (version {cv2.__version__})")
except ImportError:
    print("❌ OpenCV NOT installed")

try:
    from pdf2image import convert_from_path
    print("✅ pdf2image installed")
    
    # Check if Poppler is available
    try:
        # Try to import internal module to check poppler
        from pdf2image.exceptions import PDFInfoNotInstalledError
        print("   ⚠️  Note: Poppler must be installed separately for PDF support")
        print("   Windows: Download from https://github.com/osber/poppler-windows/releases")
    except:
        pass
except ImportError:
    print("❌ pdf2image NOT installed")

try:
    from passporteye import read_mrz
    print("✅ passporteye installed")
except ImportError:
    print("❌ passporteye NOT installed")

print("\n" + "=" * 60)
print("2. Testing OCR module...")
print("=" * 60 + "\n")

from passport_ocr import PassportOCR, PassportData

ocr = PassportOCR()

# Check for test file
test_file = None
uploads_dir = os.path.join(os.path.dirname(__file__), "uploads")

if os.path.exists(uploads_dir):
    for user_dir in os.listdir(uploads_dir):
        user_path = os.path.join(uploads_dir, user_dir)
        if os.path.isdir(user_path):
            for file in os.listdir(user_path):
                if "passport" in file.lower():
                    test_file = os.path.join(user_path, file)
                    break
        if test_file:
            break

if test_file:
    print(f"Found test file: {test_file}")
    print("\n3. Running OCR extraction...\n")
    
    async def test():
        result = await ocr.extract_passport_data(test_file)
        
        print("=" * 60)
        print("EXTRACTION RESULTS")
        print("=" * 60)
        print(f"Full Name: {result.full_name or 'Not found'}")
        print(f"Passport Number: {result.passport_number or 'Not found'}")
        print(f"Date of Birth: {result.date_of_birth or 'Not found'}")
        print(f"Expiry Date: {result.expiry_date or 'Not found'}")
        print(f"Nationality: {result.nationality or 'Not found'}")
        print(f"Sex: {result.sex or 'Not found'}")
        print(f"Confidence: {result.confidence * 100:.0f}%")
        print("=" * 60)
        
        if result.mrz_line1:
            print(f"\nMRZ Line 1: {result.mrz_line1}")
        if result.mrz_line2:
            print(f"MRZ Line 2: {result.mrz_line2}")
        
        if result.raw_text:
            print(f"\nRaw OCR text (first 500 chars):")
            print("-" * 40)
            print(result.raw_text[:500])
        
        return result
    
    asyncio.run(test())
else:
    print("❌ No passport file found in uploads/")
    print("   Please upload a passport through the Telegram bot first,")
    print("   or place a test image at: telegram_bot/uploads/test/passport.jpg")
    
    # Create test directory
    test_dir = os.path.join(uploads_dir, "test")
    os.makedirs(test_dir, exist_ok=True)
    print(f"\n   Test directory created: {test_dir}")
    print("   Place your passport image there and run this script again.")

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)

"""Debug parsing of place and authority"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import re
from passport_ocr import extract_passport_data

result = extract_passport_data(r'..\tests\OCR_test\passport_767796374_photo.jpg', engines=['easyocr'])
text = result.engine_results['easyocr'].raw_text
text_clean = ' '.join(text.upper().split())

print("=" * 60)
print("DEBUG: Parsing Place and Authority")
print("=" * 60)

# Look for ACCP/AССР pattern
print("\n1. Looking for ACCP/АССР:")
m = re.search(r'([A-Z0-9]+\s*(?:ACCP|AССР))', text_clean)
print(f"   Match: {m.group(1) if m else None}")

# Look for USSR
print("\n2. Looking for USSR:")
m = re.search(r'([A-Z0-9]+)\s*[/\\]?\s*U[S5]{2}[RF]', text_clean)
print(f"   Match: {m.group(1) if m else None}")

# Look for MBA/МВД
print("\n3. Looking for MBA/МВД + digits:")
m = re.search(r'(MB[AД]\s*\d{4,6})', text_clean)
print(f"   Match: {m.group(1) if m else None}")

# Check what's around "21012"
print("\n4. Looking for authority code 21012:")
m = re.search(r'(\w+\s*21012)', text_clean)
print(f"   Match: {m.group(1) if m else None}")

# Show relevant part of text
print("\n5. Text around ACCP/USSR/MBA:")
for word in ['ACCP', 'USSR', 'MBA', '21012', 'BIRTH']:
    if word in text_clean:
        idx = text_clean.find(word)
        snippet = text_clean[max(0,idx-30):idx+30]
        print(f"   ...{snippet}...")

print("\n" + "=" * 60)

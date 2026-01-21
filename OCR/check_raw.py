"""Check raw OCR output for debugging"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import easyocr
reader = easyocr.Reader(['en'], gpu=False, verbose=False)
results = reader.readtext(r'..\tests\OCR_test\passport_767796374_photo.jpg')

print('=== FULL RAW TEXT ===')
for r in results:
    text = r[1]
    conf = r[2]
    print(f'{text} (conf: {conf:.2f})')

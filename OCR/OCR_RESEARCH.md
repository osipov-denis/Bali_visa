# OCR Solutions Research

## Comparison of OCR Libraries for Passport/Document Recognition

### Free/Open Source Solutions

| Library | Accuracy | Speed | Languages | MRZ Support | Notes |
|---------|----------|-------|-----------|-------------|-------|
| **Tesseract** | 85-92% | Medium | 100+ | Via passporteye | Industry standard, requires system install |
| **EasyOCR** | 88-95% | Slow | 80+ | Manual parsing | PyTorch-based, no system deps, GPU support |
| **PaddleOCR** | 90-97% | Fast | 80+ | Manual parsing | From Baidu, very accurate, lightweight |
| **passporteye** | 95%+ for MRZ | Fast | MRZ only | Native | Specialized for MRZ, uses Tesseract |
| **docTR** | 90-95% | Medium | 10+ | Manual parsing | TensorFlow/PyTorch, document-focused |
| **Surya** | 92-96% | Fast | 90+ | Manual parsing | New, very accurate, GPU recommended |

### Commercial/Cloud Solutions

| Service | Accuracy | Price | MRZ Support | Notes |
|---------|----------|-------|-------------|-------|
| **Google Cloud Vision** | 97-99% | $1.50/1000 | Yes | Best overall accuracy |
| **AWS Textract** | 96-98% | $1.50/1000 | Via AnalyzeID | Good for documents |
| **Azure Computer Vision** | 95-98% | $1/1000 | Yes | Microsoft ecosystem |
| **ABBYY Cloud** | 98%+ | $15/1000 | Yes | Best for documents |
| **Mindee** | 97%+ | Free tier | Native passport | Specialized for IDs |
| **Regula** | 99%+ | Enterprise | Native | Best for passports/IDs |

### Recommended Stack for This Project

**Primary (Free):**
1. **EasyOCR** - No system dependencies, good accuracy
2. **PaddleOCR** - Best free accuracy, fast
3. **Tesseract + passporteye** - MRZ specialized

**Fallback (Cloud, optional):**
- Google Cloud Vision API (if high accuracy needed)

## Architecture: Majority Voting System

```
Input Image/PDF
       │
       ▼
┌──────────────────────────────────────────────────┐
│              PDF to Image Converter              │
│              (PyMuPDF / pdf2image)               │
└──────────────────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────────┐
│              Image Preprocessing                  │
│     (OpenCV: denoise, contrast, threshold)       │
└──────────────────────────────────────────────────┘
       │
       ├────────────────┬────────────────┬─────────────────┐
       ▼                ▼                ▼                 ▼
┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│  EasyOCR    │  │ PaddleOCR   │  │  Tesseract  │  │ passporteye │
│  Engine     │  │   Engine    │  │   Engine    │  │  (MRZ only) │
└─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘
       │                │                │                 │
       └────────────────┴────────────────┴─────────────────┘
                                │
                                ▼
                ┌───────────────────────────────┐
                │      Majority Voting          │
                │   (Field-level comparison)    │
                └───────────────────────────────┘
                                │
                                ▼
                ┌───────────────────────────────┐
                │      Final Result             │
                │   (Confidence + Source)       │
                └───────────────────────────────┘
```

## Installation Requirements

```bash
# Core OCR engines
pip install easyocr paddleocr pytesseract passporteye

# Image processing
pip install opencv-python Pillow PyMuPDF

# For Tesseract (Windows)
choco install tesseract

# For Tesseract (Ubuntu)
sudo apt install tesseract-ocr
```

## Performance Optimization

1. **GPU Acceleration**: EasyOCR and PaddleOCR support GPU
2. **Caching**: Cache OCR models after first load
3. **Parallel Processing**: Run engines in parallel with asyncio
4. **Image Preprocessing**: Critical for accuracy improvement
   - Increase contrast
   - Apply adaptive thresholding
   - Denoise with bilateral filter
   - Deskew if rotated

## MRZ Format Reference (ICAO Doc 9303)

```
Line 1: P<CCCSSSSSSSSSSSSSS<<GGGGGGGGGGGGGGGGG<<<<<<
        │ │ │                │
        │ │ │                └── Given names (< separated)
        │ │ └── Surname
        │ └── Country code (3 chars)
        └── Document type (P = Passport)

Line 2: NNNNNNNNNNCCCDDDDDDCSDDDDDDDCAAAAAAAAAAAAAAAA
        │         │  │     │ │     │ │
        │         │  │     │ │     │ └── Check digits & filler
        │         │  │     │ │     └── Personal number
        │         │  │     │ └── Expiry date (YYMMDD) + check
        │         │  │     └── Sex (M/F/<)
        │         │  └── DOB (YYMMDD) + check
        │         └── Nationality (3 chars)
        └── Passport number (9 chars) + check
```

## Expected Output Format

```json
{
  "full_name": "OSIPOV DENIS",
  "surname": "OSIPOV",
  "given_names": "DENIS",
  "passport_number": "768965251",
  "nationality": "RUS",
  "date_of_birth": "14/07/1985",
  "sex": "M",
  "expiry_date": "06/08/2030",
  "issuing_country": "RUS",
  "confidence": 0.95,
  "sources": {
    "easyocr": {"confidence": 0.92, "passport_number": "768965251"},
    "paddleocr": {"confidence": 0.95, "passport_number": "768965251"},
    "tesseract": {"confidence": 0.88, "passport_number": "768965251"}
  },
  "agreement_score": 1.0
}
```

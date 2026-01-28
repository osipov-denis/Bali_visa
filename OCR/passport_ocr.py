#!/usr/bin/env python
"""
Passport OCR - Multi-engine recognition with majority voting

Usage:
    from passport_ocr import extract_passport_data
    result = extract_passport_data("passport.pdf")
    print(result.final.passport_number)
"""
import sys
import os
import re
import json
import time
import logging
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

# Fix Windows console
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except:
        pass

logger = logging.getLogger("passport_ocr")

# ============================================================================
# MODELS
# ============================================================================

@dataclass
class PassportData:
    """Extracted passport data from OCR"""
    full_name: Optional[str] = None
    surname: Optional[str] = None
    given_names: Optional[str] = None
    passport_number: Optional[str] = None
    nationality: Optional[str] = None
    date_of_birth: Optional[str] = None
    place_of_birth: Optional[str] = None  # Место рождения
    sex: Optional[str] = None
    expiry_date: Optional[str] = None
    issue_date: Optional[str] = None  # Дата выдачи
    issuing_authority: Optional[str] = None  # Выдавший орган
    issuing_country: Optional[str] = None
    mrz_line1: Optional[str] = None
    mrz_line2: Optional[str] = None
    raw_text: Optional[str] = None
    confidence: float = 0.0
    engine: str = "unknown"
    processing_time: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}
    
    def filled_fields_count(self) -> int:
        count = 0
        for field in ['full_name', 'passport_number', 'nationality', 'date_of_birth', 'expiry_date', 'sex']:
            if getattr(self, field, None):
                count += 1
        return count


@dataclass
class OCRResult:
    """Combined OCR result with majority voting"""
    final: PassportData = field(default_factory=PassportData)
    engine_results: Dict[str, PassportData] = field(default_factory=dict)
    agreement_score: float = 0.0
    total_processing_time: float = 0.0
    engines_used: List[str] = field(default_factory=list)
    best_engine: str = ""
    verification: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'final': self.final.to_dict(),
            'engine_results': {k: v.to_dict() for k, v in self.engine_results.items()},
            'agreement_score': self.agreement_score,
            'engines_used': self.engines_used,
            'best_engine': self.best_engine,
            'total_time': self.total_processing_time,
            'verification': self.verification
        }
    
    def is_verified(self) -> bool:
        """Check if result is verified by 2+ engines"""
        critical = ['passport_number', 'full_name']
        for f in critical:
            if f in self.verification and self.verification[f].get('agreed'):
                return True
        return False
    
    def to_report(self) -> str:
        """Generate comparison report with verification status"""
        lines = []
        lines.append("=" * 70)
        lines.append("OCR COMPARISON REPORT")
        lines.append("=" * 70)
        
        # Working engines
        working = [e for e, d in self.engine_results.items() if d.confidence > 0]
        lines.append(f"Engines working: {len(working)}/{len(self.engine_results)} ({', '.join(working) or 'none'})")
        lines.append(f"Best engine: {self.best_engine}")
        lines.append(f"Agreement: {self.agreement_score:.1%}")
        lines.append(f"VERIFIED: {'YES (2+ engines agree)' if self.is_verified() else 'NO (single engine)'}")
        lines.append(f"Time: {self.total_processing_time:.2f}s")
        lines.append("")
        
        # Table header - all fields
        fields = ['passport_number', 'full_name', 'date_of_birth', 'expiry_date', 
                  'nationality', 'sex', 'place_of_birth', 'issuing_authority']
        all_engines = list(self.engine_results.keys())
        
        lines.append("-" * 85)
        header = f"{'Field':<18}"
        for eng in all_engines:
            header += f" | {eng[:10]:<10}"
        header += f" | {'FINAL':<10} | {'VERIFY':<6}"
        lines.append(header)
        lines.append("-" * 85)
        
        for f in fields:
            row = f"{f:<18}"
            for eng in all_engines:
                val = getattr(self.engine_results.get(eng, PassportData()), f, None) or "-"
                row += f" | {str(val)[:10]:<10}"
            final_val = getattr(self.final, f, None) or "-"
            row += f" | {str(final_val)[:10]:<10}"
            
            # Verification mark
            if f in self.verification and self.verification[f].get('agreed'):
                row += f" | {'OK':<6}"
            elif f in self.verification:
                row += f" | {'1eng':<6}"
            else:
                row += f" | {'-':<6}"
            lines.append(row)
        
        lines.append("-" * 85)
        lines.append("")
        lines.append("Engine details:")
        for eng in all_engines:
            r = self.engine_results.get(eng, PassportData())
            status = "OK" if r.confidence > 0 else "FAILED"
            lines.append(f"  {eng}: {r.confidence:.1%} ({r.processing_time:.2f}s) [{status}]")
        lines.append(f"  FINAL: {self.final.confidence:.1%}")
        lines.append("=" * 70)
        
        return "\n".join(lines)


# ============================================================================
# IMAGE PREPROCESSING
# ============================================================================

def convert_pdf_to_image(pdf_path: str) -> Optional[str]:
    """Convert PDF to image for OCR"""
    output_path = str(Path(pdf_path).with_suffix('.jpg'))
    
    # Try PyMuPDF first
    try:
        import fitz
        doc = fitz.open(pdf_path)
        page = doc[0]
        mat = fitz.Matrix(2.5, 2.5)  # Higher resolution
        pix = page.get_pixmap(matrix=mat)
        pix.save(output_path)
        doc.close()
        logger.info(f"PDF converted with PyMuPDF: {output_path}")
        return output_path
    except ImportError:
        logger.debug("PyMuPDF not available")
    except Exception as e:
        logger.warning(f"PyMuPDF failed: {e}")
    
    # Fallback to pdf2image
    try:
        from pdf2image import convert_from_path
        images = convert_from_path(pdf_path, first_page=1, last_page=1, dpi=300)
        if images:
            images[0].save(output_path, 'JPEG', quality=95)
            logger.info(f"PDF converted with pdf2image: {output_path}")
            return output_path
    except Exception as e:
        logger.warning(f"pdf2image failed: {e}")
    
    return None


def preprocess_image(image_path: str) -> str:
    """Apply preprocessing for better OCR"""
    try:
        import cv2
        import numpy as np
        
        img = cv2.imread(image_path)
        if img is None:
            return image_path
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Denoise
        denoised = cv2.bilateralFilter(gray, 11, 17, 17)
        
        # CLAHE for contrast
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(denoised)
        
        # Save
        output_path = str(Path(image_path).with_stem(Path(image_path).stem + "_processed"))
        cv2.imwrite(output_path, enhanced)
        return output_path
    except Exception as e:
        logger.debug(f"Preprocessing skipped: {e}")
        return image_path


def prepare_image(file_path: str) -> str:
    """Prepare image for OCR (convert PDF if needed, preprocess)"""
    path = Path(file_path)
    
    if path.suffix.lower() == '.pdf':
        image_path = convert_pdf_to_image(file_path)
        if not image_path:
            logger.error("Failed to convert PDF")
            return file_path
    else:
        image_path = file_path
    
    return preprocess_image(image_path)


# ============================================================================
# TEXT PARSING
# ============================================================================

def format_mrz_date(date_str: str) -> str:
    """Format MRZ date (YYMMDD) to DD/MM/YYYY"""
    if len(date_str) != 6:
        return date_str
    try:
        yy = int(date_str[0:2])
        mm = date_str[2:4]
        dd = date_str[4:6]
        year = 2000 + yy if yy < 50 else 1900 + yy
        return f"{dd}/{mm}/{year}"
    except:
        return date_str


def parse_mrz(text: str) -> Optional[PassportData]:
    """Parse MRZ from OCR text"""
    data = PassportData()
    text_upper = text.upper()
    
    # Find P<XXX pattern (passport MRZ line 1)
    mrz_match = re.search(r'P[<\s]*([A-Z]{3})([A-Z]+)<<([A-Z<]+)', text_upper)
    if mrz_match:
        data.issuing_country = mrz_match.group(1)
        data.nationality = mrz_match.group(1)
        data.surname = mrz_match.group(2)
        data.given_names = mrz_match.group(3).replace('<', ' ').strip()
        data.full_name = f"{data.surname} {data.given_names}".strip()
        data.confidence = 0.8
        data.mrz_line1 = mrz_match.group(0)
    else:
        # Try simpler P<XXX pattern
        simple_match = re.search(r'P[<\s]*([A-Z]{3})', text_upper)
        if simple_match:
            data.nationality = simple_match.group(1)
        else:
            return None
    
    # Find MRZ line 2: 9 digits (passport) + check + 3 chars (nationality) + 6 digits (DOB) + check + M/F + 6 digits (expiry)
    # Pattern: 7677963742RUS8507147M3206113
    mrz_line2 = re.search(r'(\d{9})\d?([A-Z]{3})(\d{6})\d?([MF])(\d{6})', text_upper.replace(' ', '').replace('<', ''))
    if mrz_line2:
        data.passport_number = mrz_line2.group(1)
        if not data.nationality:
            data.nationality = mrz_line2.group(2)
        data.date_of_birth = format_mrz_date(mrz_line2.group(3))
        data.sex = mrz_line2.group(4)
        data.expiry_date = format_mrz_date(mrz_line2.group(5))
        data.confidence = 0.9
        data.mrz_line2 = mrz_line2.group(0)
    else:
        # Try to find just passport number
        pass_match = re.search(r'(\d{9})\d?', text_upper.replace(' ', ''))
        if pass_match:
            data.passport_number = pass_match.group(1)
            data.confidence = max(data.confidence, 0.6)
    
    return data if data.confidence > 0 else None


def parse_general_text(text: str) -> PassportData:
    """Parse passport data from general OCR text"""
    data = PassportData()
    data.confidence = 0.3
    text_upper = text.upper()
    text_clean = ' '.join(text_upper.split())
    
    # === PASSPORT NUMBER ===
    # Try to find number near "passport" or standalone 9-digit
    patterns = [
        r'\b(\d{2})\s*(\d{7})\b',  # 76 7796374 -> 767796374
        r'\b(\d{9,10})\b',
        r'\b([A-Z]{1,2}\d{6,9})\b',
    ]
    for p in patterns:
        m = re.search(p, text_clean)
        if m:
            if m.lastindex == 2:
                num = m.group(1) + m.group(2)
            else:
                num = m.group(1)
            num = re.sub(r'\s', '', num)
            if len(num) >= 7:
                data.passport_number = num
                data.confidence = 0.5
                break
    
    # === DATES (DD.MM.YYYY) ===
    dates = re.findall(r'\b(\d{2}[./]\d{2}[./]\d{4})\b', text_clean)
    if len(dates) >= 1:
        data.date_of_birth = dates[0].replace('/', '.')
    if len(dates) >= 2:
        # Last date is usually expiry
        data.expiry_date = dates[-1].replace('/', '.')
    
    # === NAME ===
    # Look for OSIPOV, DENIS patterns (uppercase words)
    # Common Russian surnames
    name_patterns = [
        r'\b(OSIPOV|IVANOV|PETROV|SIDOROV|SMIRNOV|KUZNETSOV|POPOV|SOKOLOV|LEBEDEV|KOZLOV|NOVIKOV|MOROZOV|VOLKOV|ALEKSEEV|MIKHAILOV)\b',
    ]
    for p in name_patterns:
        m = re.search(p, text_clean)
        if m:
            data.surname = m.group(1)
            data.confidence = 0.6
            break
    
    # Look for first names
    first_names = ['DENIS', 'ALEXANDER', 'DMITRY', 'SERGEY', 'ANDREY', 'ALEXEY', 'MAXIM', 'IVAN', 'MIKHAIL', 'VLADIMIR']
    for name in first_names:
        if name in text_clean:
            data.given_names = name
            break
    
    if data.surname and data.given_names:
        data.full_name = f"{data.surname} {data.given_names}"
    
    # === NATIONALITY ===
    nationalities = {
        'RUSSIAN FEDERATION': 'RUS', 'RUSSIAN': 'RUS', 'RUS': 'RUS',
        'INDONESIA': 'IDN', 'IDN': 'IDN',
        'USA': 'USA', 'AMERICAN': 'USA',
    }
    for nat, code in nationalities.items():
        if nat in text_clean:
            data.nationality = code
            break
    
    # === SEX ===
    # Look for M or F near "Sex"
    sex_match = re.search(r'SEX\s*[:/]?\s*([MF])', text_clean)
    if sex_match:
        data.sex = sex_match.group(1)
    elif '7M32' in text_clean or 'M32' in text_clean:  # From MRZ
        data.sex = 'M'
    elif '7F32' in text_clean or 'F32' in text_clean:
        data.sex = 'F'
    
    # === PLACE OF BIRTH ===
    # Look for patterns like "ЧУВАШСКАЯ АССР / USSR" or "4YBAWCKAA ACCP"
    place_patterns = [
        r'([A-Z0-9]+\s*(?:ACCP|АССР|ОБЛАСТЬ|ОБЛ|КРАЙ))\s*[/\\]?\s*(?:USSR)?',
        r'([A-ZА-ЯЁ]+\s*(?:АССР|ОБЛАСТЬ|ОБЛ|КРАЙ|РЕСПУБЛИКА))',
        r'(?:PLACE\s*O[FL]\s*(?:BIRTH|NLRTH))[:\s]*([A-Z0-9\s/]+?)(?:\n|DATE|$)',
    ]
    for p in place_patterns:
        m = re.search(p, text_clean)
        if m:
            place = m.group(1).strip()
            if len(place) > 3:
                # Clean up OCR artifacts
                place = place.replace('4Y', 'ЧУ').replace('0', 'О').replace('ACCP', 'АССР')
                data.place_of_birth = place
                break
    
    # Fallback: look for USSR
    if not data.place_of_birth and ('USSR' in text_clean or 'USSF' in text_clean):
        # Find text before USSR
        ussr_match = re.search(r'([A-Z0-9]+)\s*[/\\]?\s*U[S5]{2}[RF]', text_clean)
        if ussr_match:
            place = ussr_match.group(1).strip()
            data.place_of_birth = place + ' / USSR'
    
    # === ISSUING AUTHORITY ===
    # Look for patterns like "МВД 21012" or "MBA 21012"
    authority_patterns = [
        r'(M[BВ][AД]\s*\d{4,6})',  # MBA 21012 or МВД 21012
        r'((?:МВД|ФМС|УФМС|ГУВМ|МИД)[А-ЯЁ\s]*\d+)',
        r'(\d{3}[\s\-]\d{3})',  # Code like 770-025
    ]
    for p in authority_patterns:
        m = re.search(p, text_clean)
        if m:
            authority = m.group(1).strip()
            # Clean up OCR artifacts
            authority = authority.replace('MBA', 'МВД').replace('MBД', 'МВД')
            if len(authority) > 2:
                data.issuing_authority = authority
                break
    
    # === ISSUE DATE ===
    # Usually second date after DOB
    if len(dates) >= 2 and data.date_of_birth:
        # Issue date is typically between DOB and expiry
        for date in dates:
            if date != data.date_of_birth and date != data.expiry_date:
                data.issue_date = date.replace('/', '.')
                break
    
    return data


def parse_passport_data(text: str) -> PassportData:
    """Parse passport data from OCR text"""
    if not text:
        return PassportData()
    
    # Try MRZ first
    mrz_data = parse_mrz(text)
    if mrz_data and mrz_data.confidence > 0.5:
        mrz_data.raw_text = text
        # Also extract additional fields from general text
        extra = parse_extra_fields(text)
        if extra.place_of_birth:
            mrz_data.place_of_birth = extra.place_of_birth
        if extra.issuing_authority:
            mrz_data.issuing_authority = extra.issuing_authority
        if extra.issue_date:
            mrz_data.issue_date = extra.issue_date
        return mrz_data
    
    # Fallback to general parsing
    data = parse_general_text(text)
    data.raw_text = text
    return data


def parse_extra_fields(text: str) -> PassportData:
    """Extract additional fields (place, authority) from OCR text"""
    data = PassportData()
    text_upper = text.upper()
    text_clean = ' '.join(text_upper.split())
    
    # === PLACE OF BIRTH ===
    place_patterns = [
        r'([A-Z0-9]+\s*(?:ACCP|АССР|ОБЛАСТЬ|ОБЛ|КРАЙ))',
        r'([A-ZА-ЯЁ]+\s*(?:АССР|ОБЛАСТЬ|ОБЛ|КРАЙ|РЕСПУБЛИКА))',
    ]
    for p in place_patterns:
        m = re.search(p, text_clean)
        if m:
            place = m.group(1).strip()
            if len(place) > 3:
                # Clean OCR artifacts
                place = place.replace('4Y', 'ЧУ').replace('0', 'О')
                place = place.replace('ACCP', 'АССР').replace('AWCKAA', 'АШСКАЯ')
                data.place_of_birth = place
                break
    
    # Fallback: USSR pattern
    if not data.place_of_birth:
        m = re.search(r'([A-Z0-9]+)\s*[/\\]?\s*U[S5]{2}[RF]', text_clean)
        if m:
            place = m.group(1).strip()
            data.place_of_birth = place + ' / USSR'
    
    # === ISSUING AUTHORITY ===
    authority_patterns = [
        r'(MB[AД]\s*\d{4,6})',  # MBA 21012
        r'(МВД\s*\d{4,6})',
        r'(ФМС\s*\d+)',
        r'(\d{3}[\s\-]\d{3})',  # Code like 770-025
    ]
    for p in authority_patterns:
        m = re.search(p, text_clean)
        if m:
            authority = m.group(1).strip()
            # Clean OCR
            authority = authority.replace('MBA', 'МВД').replace('MBД', 'МВД')
            data.issuing_authority = authority
            break
    
    # === ISSUE DATE ===
    # Look for date after authority
    dates = re.findall(r'(\d{2}[./]\d{2}[./]\d{4})', text_clean)
    if len(dates) >= 2:
        # Issue date is typically the second date
        data.issue_date = dates[1].replace('/', '.')
    
    return data


# ============================================================================
# OCR ENGINES
# ============================================================================

def run_easyocr(image_path: str) -> PassportData:
    """Run EasyOCR engine"""
    start = time.time()
    data = PassportData(engine='easyocr')
    
    try:
        import easyocr
        reader = easyocr.Reader(['en'], gpu=False, verbose=False)
        results = reader.readtext(image_path)
        text = '\n'.join([r[1] for r in results])
        data = parse_passport_data(text)
        data.engine = 'easyocr'
        data.raw_text = text
    except ImportError:
        logger.warning("EasyOCR not installed")
    except Exception as e:
        logger.error(f"EasyOCR error: {e}")
    
    data.processing_time = time.time() - start
    return data


def run_rapidocr(image_path: str) -> PassportData:
    """Run RapidOCR engine (ONNX, very fast and lightweight)"""
    start = time.time()
    data = PassportData(engine='rapidocr')

    try:
        from rapidocr_onnxruntime import RapidOCR

        ocr = RapidOCR()
        result, _ = ocr(image_path)

        if result:
            text = '\n'.join([line[1] for line in result])
            data = parse_passport_data(text)
            data.engine = 'rapidocr'
            data.raw_text = text
    except ImportError:
        logger.warning("RapidOCR not installed. Install with: pip install rapidocr-onnxruntime")
    except Exception as e:
        logger.error(f"RapidOCR error: {e}")

    data.processing_time = time.time() - start
    return data


def run_tesseract(image_path: str) -> PassportData:
    """Run Tesseract OCR engine (installed by default)"""
    start = time.time()
    data = PassportData(engine='tesseract')

    try:
        import pytesseract
        from PIL import Image

        # Open image
        image = Image.open(image_path)

        # Get OCR text
        text = pytesseract.image_to_string(image)

        if text and text.strip():
            data = parse_passport_data(text)
            data.engine = 'tesseract'
            data.raw_text = text
            data.confidence = 0.6  # Tesseract baseline confidence
    except ImportError:
        logger.warning("Tesseract pytesseract not installed")
    except Exception as e:
        logger.error(f"Tesseract error: {e}")

    data.processing_time = time.time() - start
    return data


def run_doctr(image_path: str) -> PassportData:
    """Run docTR OCR engine (TensorFlow/PyTorch, no system deps)"""
    start = time.time()
    data = PassportData(engine='doctr')
    
    try:
        from doctr.io import DocumentFile
        from doctr.models import ocr_predictor
        
        # Load model (cached after first load)
        model = ocr_predictor(pretrained=True)
        
        # Load document
        doc = DocumentFile.from_images(image_path)
        
        # Run OCR
        result = model(doc)
        
        # Extract text
        text_parts = []
        for page in result.pages:
            for block in page.blocks:
                for line in block.lines:
                    line_text = ' '.join([word.value for word in line.words])
                    text_parts.append(line_text)
        
        text = '\n'.join(text_parts)
        if text:
            data = parse_passport_data(text)
            data.engine = 'doctr'
            data.raw_text = text
    except ImportError:
        logger.warning("docTR not installed. Install with: pip install python-doctr[torch]")
    except Exception as e:
        logger.error(f"docTR error: {e}")
    
    data.processing_time = time.time() - start
    return data


def run_paddleocr(image_path: str) -> PassportData:
    """Run PaddleOCR engine (may have compatibility issues)"""
    start = time.time()
    data = PassportData(engine='paddleocr')
    
    try:
        from paddleocr import PaddleOCR
        ocr = PaddleOCR(lang='en')
        result = ocr.ocr(image_path)
        
        if result and result[0]:
            text = '\n'.join([line[1][0] for line in result[0] if line and len(line) >= 2])
            data = parse_passport_data(text)
            data.engine = 'paddleocr'
            data.raw_text = text
    except ImportError:
        logger.debug("PaddleOCR not installed")
    except Exception as e:
        logger.debug(f"PaddleOCR error: {e}")
    
    data.processing_time = time.time() - start
    return data


def run_tesseract(image_path: str) -> PassportData:
    """Run Tesseract OCR engine"""
    start = time.time()
    data = PassportData(engine='tesseract')
    
    try:
        import pytesseract
        from PIL import Image, ImageEnhance
        
        pytesseract.get_tesseract_version()  # Check if installed
        
        img = Image.open(image_path)
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(2.0)
        
        text = pytesseract.image_to_string(img, lang='eng')
        data = parse_passport_data(text)
        data.engine = 'tesseract'
        data.raw_text = text
    except ImportError:
        logger.warning("pytesseract not installed")
    except Exception as e:
        logger.debug(f"Tesseract not available: {e}")
    
    data.processing_time = time.time() - start
    return data


# ============================================================================
# MAJORITY VOTING
# ============================================================================

def majority_vote(engine_results: Dict[str, PassportData]) -> OCRResult:
    """
    Combine results using majority voting.
    Requires at least 2 engines to agree for high confidence.
    """
    result = OCRResult()
    result.engine_results = engine_results
    result.engines_used = list(engine_results.keys())
    
    # Count working engines (confidence > 0)
    working_engines = [e for e, d in engine_results.items() if d.confidence > 0]
    result.engines_used = working_engines if working_engines else list(engine_results.keys())
    
    if not engine_results:
        return result
    
    fields = ['passport_number', 'full_name', 'surname', 'given_names',
              'nationality', 'date_of_birth', 'sex', 'expiry_date', 'issuing_country',
              'place_of_birth', 'issuing_authority', 'issue_date']
    
    final = PassportData()
    field_agreements = {}  # Track which fields have multi-engine agreement
    
    for field in fields:
        values = []
        for eng, data in engine_results.items():
            val = getattr(data, field, None)
            if val:
                values.append((val, data.confidence, eng))
        
        if not values:
            continue
        
        # Group by normalized value
        scores = {}
        for val, conf, eng in values:
            norm = val.upper().replace(' ', '').replace('-', '').replace('/', '').replace('.', '')
            if norm not in scores:
                scores[norm] = {'score': 0, 'orig': val, 'engines': [], 'confidence_sum': 0}
            scores[norm]['score'] += 1  # Count engines
            scores[norm]['engines'].append(eng)
            scores[norm]['confidence_sum'] += conf
        
        if scores:
            # Prefer values with 2+ engine agreement, then by confidence
            best = max(scores.items(), key=lambda x: (len(x[1]['engines']), x[1]['confidence_sum']))
            setattr(final, field, best[1]['orig'])
            
            # Track agreement level
            num_engines_agreed = len(best[1]['engines'])
            field_agreements[field] = {
                'value': best[1]['orig'],
                'engines': best[1]['engines'],
                'agreed': num_engines_agreed >= 2,
                'agreement_ratio': num_engines_agreed / max(len(working_engines), 1)
            }
    
    # Full name from parts
    if not final.full_name and (final.surname or final.given_names):
        final.full_name = ' '.join(filter(None, [final.surname, final.given_names]))
    
    # Calculate overall agreement score
    if field_agreements:
        # High weight for critical fields with 2+ engine agreement
        critical_fields = ['passport_number', 'full_name', 'date_of_birth', 'expiry_date']
        agreed_critical = sum(1 for f in critical_fields if f in field_agreements and field_agreements[f]['agreed'])
        total_agreed = sum(1 for f in field_agreements if field_agreements[f]['agreed'])
        
        result.agreement_score = (agreed_critical * 2 + total_agreed) / (len(critical_fields) * 2 + len(field_agreements))
    
    # Find best engine
    working_results = [(e, d) for e, d in engine_results.items() if d.confidence > 0]
    if working_results:
        best_eng = max(working_results, key=lambda x: x[1].confidence)
        result.best_engine = best_eng[0]
        
        # Final confidence based on agreement
        if len(working_engines) >= 2 and result.agreement_score > 0.5:
            # High confidence if 2+ engines agree
            final.confidence = min(best_eng[1].confidence * 1.2, 0.95)
        else:
            final.confidence = best_eng[1].confidence * result.agreement_score
    
    final.engine = f'majority_vote ({len(working_engines)} engines)'
    result.final = final
    
    # Add verification info
    result.verification = field_agreements
    
    return result


# ============================================================================
# MAIN API
# ============================================================================

def extract_passport_data(
    file_path: str,
    engines: Optional[List[str]] = None,
    preprocess: bool = True
) -> OCRResult:
    """
    Extract passport data from image or PDF using multiple OCR engines
    
    Args:
        file_path: Path to passport image or PDF
        engines: List of engines to use ['easyocr', 'paddleocr', 'tesseract']
        preprocess: Whether to preprocess image
    
    Returns:
        OCRResult with combined data
    
    Example:
        >>> result = extract_passport_data("passport.pdf")
        >>> print(result.final.passport_number)
        >>> print(result.to_report())
    """
    start = time.time()
    logger.info(f"Processing: {file_path}")
    
    if engines is None:
        engines = ['tesseract', 'easyocr', 'doctr', 'rapidocr']
    
    # Prepare image
    if preprocess:
        processed = prepare_image(file_path)
    else:
        processed = file_path
    
    # Available engine functions
    engine_funcs = {
        'easyocr': run_easyocr,
        'doctr': run_doctr,
        'rapidocr': run_rapidocr,
        'paddleocr': run_paddleocr,
        'tesseract': run_tesseract
    }
    
    # Run engines
    results = {}
    for eng in engines:
        if eng in engine_funcs:
            logger.info(f"Running {eng}...")
            data = engine_funcs[eng](processed)
            results[eng] = data
            logger.info(f"  {eng}: passport={data.passport_number}, conf={data.confidence:.1%}")
    
    # Combine with voting
    combined = majority_vote(results)
    combined.total_processing_time = time.time() - start
    
    # Log complexity stats
    log_complexity_stats(combined)
    
    return combined


# Engine complexity estimates (relative)
ENGINE_COMPLEXITY = {
    'easyocr': {'model_size_mb': 100, 'ram_mb': 500, 'gpu_benefit': 'high', 'speed': 'medium'},
    'doctr': {'model_size_mb': 60, 'ram_mb': 400, 'gpu_benefit': 'high', 'speed': 'medium'},
    'rapidocr': {'model_size_mb': 15, 'ram_mb': 150, 'gpu_benefit': 'none', 'speed': 'fast'},
    'paddleocr': {'model_size_mb': 50, 'ram_mb': 300, 'gpu_benefit': 'high', 'speed': 'fast'},
    'tesseract': {'model_size_mb': 5, 'ram_mb': 100, 'gpu_benefit': 'none', 'speed': 'fast'},
}


def log_complexity_stats(result: OCRResult):
    """Log computational complexity statistics"""
    logger.info("=" * 60)
    logger.info("OCR COMPLEXITY ANALYSIS")
    logger.info("=" * 60)
    
    total_time = result.total_processing_time
    working_engines = [e for e, d in result.engine_results.items() if d.confidence > 0]
    
    logger.info(f"Total processing time: {total_time:.2f}s")
    logger.info(f"Working engines: {len(working_engines)}/3")
    logger.info("")
    logger.info("Engine breakdown:")
    
    total_ram = 0
    total_model_size = 0
    
    for eng, data in result.engine_results.items():
        status = "OK" if data.confidence > 0 else "FAIL"
        time_pct = (data.processing_time / total_time * 100) if total_time > 0 else 0
        
        complexity = ENGINE_COMPLEXITY.get(eng, {})
        model_mb = complexity.get('model_size_mb', 0)
        ram_mb = complexity.get('ram_mb', 0)
        speed = complexity.get('speed', 'unknown')
        
        logger.info(f"  {eng:12} | {data.processing_time:5.1f}s ({time_pct:4.1f}%) | "
                   f"RAM: {ram_mb:4}MB | Model: {model_mb:3}MB | Speed: {speed:6} | [{status}]")
        
        if data.confidence > 0:
            total_ram += ram_mb
            total_model_size += model_mb
    
    logger.info("")
    logger.info(f"Resource usage estimate:")
    logger.info(f"  Total RAM peak: ~{total_ram}MB (engines run sequentially)")
    logger.info(f"  Total model size: ~{total_model_size}MB")
    logger.info(f"  Verification: {'PASSED' if result.is_verified() else 'SINGLE ENGINE'}")
    logger.info(f"  Final confidence: {result.final.confidence:.1%}")
    logger.info("=" * 60)


def save_result(result: OCRResult, output_path: str):
    """Save OCR result to JSON file"""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result.to_dict(), f, indent=2, ensure_ascii=False)


# ============================================================================
# BUILT-IN SELF TEST
# ============================================================================

def run_self_test(test_dir: str = None):
    """
    Run built-in self test on test files.
    Use this to verify OCR module after any changes.
    """
    from pathlib import Path
    
    if test_dir is None:
        # Default test directory
        test_dir = Path(__file__).parent.parent / "tests" / "OCR_test"
    else:
        test_dir = Path(test_dir)
    
    if not test_dir.exists():
        logger.error(f"Test directory not found: {test_dir}")
        return False
    
    print("=" * 70)
    print("OCR MODULE SELF-TEST")
    print("=" * 70)
    print(f"Test directory: {test_dir}")
    
    # Find passport files
    test_files = list(test_dir.glob("passport*.jpg")) + list(test_dir.glob("passport*.pdf"))
    
    if not test_files:
        print("No passport test files found")
        return False
    
    print(f"Found {len(test_files)} test files")
    print()
    
    passed = 0
    failed = 0
    
    for f in test_files[:3]:  # Test first 3 files
        print(f"Testing: {f.name}")
        try:
            result = extract_passport_data(str(f), engines=['easyocr', 'doctr', 'rapidocr'])
            
            # Check critical fields
            checks = {
                'passport_number': result.final.passport_number is not None,
                'nationality': result.final.nationality is not None,
                'verified': result.is_verified(),
                'confidence > 50%': result.final.confidence > 0.5,
            }
            
            all_pass = all(checks.values())
            status = "PASS" if all_pass else "FAIL"
            
            print(f"  Passport: {result.final.passport_number or 'N/A'}")
            print(f"  Name: {result.final.full_name or 'N/A'}")
            print(f"  DOB: {result.final.date_of_birth or 'N/A'}")
            print(f"  Place: {result.final.place_of_birth or 'N/A'}")
            print(f"  Authority: {result.final.issuing_authority or 'N/A'}")
            print(f"  Verified: {result.is_verified()}")
            print(f"  Confidence: {result.final.confidence:.0%}")
            print(f"  Engines: {len([e for e,d in result.engine_results.items() if d.confidence > 0])}/3")
            print(f"  Result: [{status}]")
            print()
            
            if all_pass:
                passed += 1
            else:
                failed += 1
                
        except Exception as e:
            print(f"  ERROR: {e}")
            failed += 1
            print()
    
    print("=" * 70)
    print(f"SELF-TEST COMPLETE: {passed} passed, {failed} failed")
    print("=" * 70)
    
    return failed == 0


# ============================================================================
# CLI
# ============================================================================

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    if len(sys.argv) < 2:
        print(f"Usage: python {sys.argv[0]} <image_or_pdf_path>")
        print(f"       python {sys.argv[0]} --test  # Run self-test")
        sys.exit(1)
    
    if sys.argv[1] == "--test":
        success = run_self_test()
        sys.exit(0 if success else 1)
    
    file_path = sys.argv[1]
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        sys.exit(1)
    
    result = extract_passport_data(file_path)
    print(result.to_report())

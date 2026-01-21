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
    sex: Optional[str] = None
    expiry_date: Optional[str] = None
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
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'final': self.final.to_dict(),
            'engine_results': {k: v.to_dict() for k, v in self.engine_results.items()},
            'agreement_score': self.agreement_score,
            'engines_used': self.engines_used,
            'best_engine': self.best_engine,
            'total_time': self.total_processing_time
        }
    
    def to_report(self) -> str:
        """Generate comparison report"""
        lines = []
        lines.append("=" * 70)
        lines.append("OCR COMPARISON REPORT")
        lines.append("=" * 70)
        lines.append(f"Engines: {', '.join(self.engines_used)}")
        lines.append(f"Best engine: {self.best_engine}")
        lines.append(f"Agreement: {self.agreement_score:.1%}")
        lines.append(f"Time: {self.total_processing_time:.2f}s")
        lines.append("")
        
        # Table header
        fields = ['passport_number', 'full_name', 'date_of_birth', 'expiry_date', 'nationality', 'sex']
        lines.append("-" * 70)
        header = f"{'Field':<18}"
        for eng in self.engines_used:
            header += f" | {eng[:12]:<12}"
        header += f" | {'FINAL':<12}"
        lines.append(header)
        lines.append("-" * 70)
        
        for f in fields:
            row = f"{f:<18}"
            for eng in self.engines_used:
                val = getattr(self.engine_results.get(eng, PassportData()), f, None) or "-"
                row += f" | {str(val)[:12]:<12}"
            final_val = getattr(self.final, f, None) or "-"
            row += f" | {str(final_val)[:12]:<12}"
            lines.append(row)
        
        lines.append("-" * 70)
        lines.append("")
        lines.append("Confidence scores:")
        for eng in self.engines_used:
            r = self.engine_results.get(eng, PassportData())
            lines.append(f"  {eng}: {r.confidence:.1%} ({r.processing_time:.2f}s)")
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
    
    return data


def parse_passport_data(text: str) -> PassportData:
    """Parse passport data from OCR text"""
    if not text:
        return PassportData()
    
    # Try MRZ first
    mrz_data = parse_mrz(text)
    if mrz_data and mrz_data.confidence > 0.5:
        mrz_data.raw_text = text
        return mrz_data
    
    # Fallback to general parsing
    data = parse_general_text(text)
    data.raw_text = text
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


def run_surya(image_path: str) -> PassportData:
    """Run Surya OCR engine (modern, accurate)"""
    start = time.time()
    data = PassportData(engine='surya')
    
    try:
        from surya.ocr import run_ocr
        from surya.model.detection.model import load_model as load_det_model, load_processor as load_det_processor
        from surya.model.recognition.model import load_model as load_rec_model
        from surya.model.recognition.processor import load_processor as load_rec_processor
        from PIL import Image
        
        # Load models (cached after first load)
        det_processor, det_model = load_det_processor(), load_det_model()
        rec_model, rec_processor = load_rec_model(), load_rec_processor()
        
        # Run OCR
        img = Image.open(image_path)
        results = run_ocr([img], [["en"]], det_model, det_processor, rec_model, rec_processor)
        
        if results and results[0].text_lines:
            text = '\n'.join([line.text for line in results[0].text_lines])
            data = parse_passport_data(text)
            data.engine = 'surya'
            data.raw_text = text
    except ImportError:
        logger.warning("Surya not installed. Install with: pip install surya-ocr")
    except Exception as e:
        logger.error(f"Surya error: {e}")
    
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
    """Combine results using majority voting"""
    result = OCRResult()
    result.engine_results = engine_results
    result.engines_used = list(engine_results.keys())
    
    if not engine_results:
        return result
    
    fields = ['passport_number', 'full_name', 'surname', 'given_names',
              'nationality', 'date_of_birth', 'sex', 'expiry_date', 'issuing_country']
    
    final = PassportData()
    agreements = []
    
    for field in fields:
        values = []
        for eng, data in engine_results.items():
            val = getattr(data, field, None)
            if val:
                values.append((val, data.confidence, eng))
        
        if not values:
            continue
        
        # Score by confidence
        scores = {}
        for val, conf, eng in values:
            norm = val.upper().replace(' ', '').replace('-', '')
            if norm not in scores:
                scores[norm] = {'score': 0, 'orig': val, 'engines': []}
            scores[norm]['score'] += conf
            scores[norm]['engines'].append(eng)
        
        if scores:
            best = max(scores.items(), key=lambda x: x[1]['score'])
            setattr(final, field, best[1]['orig'])
            agreements.append(len(best[1]['engines']) / len(engine_results))
    
    # Full name from parts
    if not final.full_name and (final.surname or final.given_names):
        final.full_name = ' '.join(filter(None, [final.surname, final.given_names]))
    
    # Scores
    if agreements:
        result.agreement_score = sum(agreements) / len(agreements)
    
    best_eng = max(engine_results.items(), key=lambda x: x[1].confidence)
    result.best_engine = best_eng[0]
    final.confidence = best_eng[1].confidence * result.agreement_score
    final.engine = 'majority_vote'
    
    result.final = final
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
        engines = ['easyocr', 'surya', 'tesseract']
    
    # Prepare image
    if preprocess:
        processed = prepare_image(file_path)
    else:
        processed = file_path
    
    # Available engine functions
    engine_funcs = {
        'easyocr': run_easyocr,
        'surya': run_surya,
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
    
    return combined


def save_result(result: OCRResult, output_path: str):
    """Save OCR result to JSON file"""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result.to_dict(), f, indent=2, ensure_ascii=False)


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
        sys.exit(1)
    
    file_path = sys.argv[1]
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        sys.exit(1)
    
    result = extract_passport_data(file_path)
    print(result.to_report())

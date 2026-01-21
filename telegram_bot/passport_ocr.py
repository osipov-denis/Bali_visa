"""
Passport OCR module for extracting data from passport images
Uses pytesseract for general OCR and passporteye for MRZ reading
"""
import logging
import re
from pathlib import Path
from datetime import datetime
from typing import Optional
from dataclasses import dataclass

try:
    import pytesseract
    from PIL import Image, ImageEnhance, ImageFilter
    PYTESSERACT_AVAILABLE = True
except ImportError:
    PYTESSERACT_AVAILABLE = False

try:
    from passporteye import read_mrz
    PASSPORTEYE_AVAILABLE = True
except ImportError:
    PASSPORTEYE_AVAILABLE = False

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

try:
    from pdf2image import convert_from_path
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False

try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False

try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False

logger = logging.getLogger(__name__)

# Global EasyOCR reader (lazy initialization)
_easyocr_reader = None

def get_easyocr_reader():
    """Get or create EasyOCR reader (lazy loading)"""
    global _easyocr_reader
    if _easyocr_reader is None and EASYOCR_AVAILABLE:
        logger.info("Initializing EasyOCR (first run may take a while to download models)...")
        _easyocr_reader = easyocr.Reader(['en'], gpu=False)
        logger.info("EasyOCR initialized")
    return _easyocr_reader


@dataclass
class PassportData:
    """Extracted passport data"""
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
    
    def to_dict(self) -> dict:
        return {
            'full_name': self.full_name,
            'surname': self.surname,
            'given_names': self.given_names,
            'passport_number': self.passport_number,
            'nationality': self.nationality,
            'date_of_birth': self.date_of_birth,
            'sex': self.sex,
            'expiry_date': self.expiry_date,
            'issuing_country': self.issuing_country,
            'confidence': self.confidence
        }


class PassportOCR:
    """Passport OCR processor"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self._check_dependencies()
    
    def _check_dependencies(self):
        """Check available OCR libraries"""
        if not PYTESSERACT_AVAILABLE:
            self.logger.warning("pytesseract not available - install with: pip install pytesseract Pillow")
        if not PASSPORTEYE_AVAILABLE:
            self.logger.warning("passporteye not available - install with: pip install passporteye")
        if not CV2_AVAILABLE:
            self.logger.warning("opencv not available - install with: pip install opencv-python")
        if not PDF2IMAGE_AVAILABLE:
            self.logger.warning("pdf2image not available - install with: pip install pdf2image")
        if not EASYOCR_AVAILABLE:
            self.logger.warning("easyocr not available - install with: pip install easyocr")
        else:
            self.logger.info("EasyOCR is available as fallback OCR")
    
    def convert_pdf_to_image(self, pdf_path: str) -> Optional[str]:
        """Convert PDF to image for processing"""
        output_path = str(Path(pdf_path).with_suffix('.jpg'))
        
        # Try PyMuPDF first (no external dependencies)
        if PYMUPDF_AVAILABLE:
            try:
                doc = fitz.open(pdf_path)
                page = doc[0]  # First page
                # High resolution for better OCR
                mat = fitz.Matrix(2.0, 2.0)  # 2x zoom
                pix = page.get_pixmap(matrix=mat)
                pix.save(output_path)
                doc.close()
                self.logger.info(f"Converted PDF to image using PyMuPDF: {output_path}")
                return output_path
            except Exception as e:
                self.logger.warning(f"PyMuPDF conversion failed: {e}")
        
        # Fallback to pdf2image (requires Poppler)
        if PDF2IMAGE_AVAILABLE:
            try:
                images = convert_from_path(pdf_path, first_page=1, last_page=1)
                if images:
                    images[0].save(output_path, 'JPEG')
                    self.logger.info(f"Converted PDF to image using pdf2image: {output_path}")
                    return output_path
            except Exception as e:
                self.logger.warning(f"pdf2image conversion failed: {e}")
        
        self.logger.error("No PDF converter available (install PyMuPDF or pdf2image+Poppler)")
        return None
    
    def preprocess_image(self, image_path: str) -> Optional[str]:
        """Preprocess image for better OCR results"""
        if not CV2_AVAILABLE:
            self.logger.warning("OpenCV not available, skipping preprocessing")
            return image_path
        
        try:
            # Read image
            img = cv2.imread(image_path)
            if img is None:
                return image_path
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Apply adaptive thresholding
            thresh = cv2.adaptiveThreshold(
                gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 11, 2
            )
            
            # Denoise
            denoised = cv2.fastNlMeansDenoising(thresh)
            
            # Save preprocessed image
            output_path = str(Path(image_path).stem) + "_preprocessed.jpg"
            output_path = str(Path(image_path).parent / output_path)
            cv2.imwrite(output_path, denoised)
            
            self.logger.info(f"Preprocessed image saved: {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Error preprocessing image: {e}")
            return image_path
    
    def read_mrz_passporteye(self, image_path: str) -> Optional[PassportData]:
        """Read MRZ using passporteye library"""
        if not PASSPORTEYE_AVAILABLE:
            self.logger.warning("passporteye not available")
            return None
        
        try:
            mrz = read_mrz(image_path)
            
            if mrz is None:
                self.logger.warning("No MRZ found in image")
                return None
            
            mrz_data = mrz.to_dict()
            self.logger.info(f"MRZ data extracted: {mrz_data}")
            
            # Parse MRZ data
            data = PassportData()
            data.surname = mrz_data.get('surname', '')
            data.given_names = mrz_data.get('names', '')
            data.full_name = f"{data.surname} {data.given_names}".strip()
            data.passport_number = mrz_data.get('number', '')
            data.nationality = mrz_data.get('nationality', '')
            data.date_of_birth = self._format_mrz_date(mrz_data.get('date_of_birth', ''))
            data.sex = mrz_data.get('sex', '')
            data.expiry_date = self._format_mrz_date(mrz_data.get('expiration_date', ''))
            data.issuing_country = mrz_data.get('country', '')
            data.mrz_line1 = mrz_data.get('mrz1', '')
            data.mrz_line2 = mrz_data.get('mrz2', '')
            data.confidence = 0.9 if mrz_data.get('valid_number') else 0.5
            
            return data
            
        except Exception as e:
            self.logger.error(f"Error reading MRZ with passporteye: {e}")
            return None
    
    def read_with_tesseract(self, image_path: str) -> Optional[PassportData]:
        """Read passport using Tesseract OCR"""
        if not PYTESSERACT_AVAILABLE:
            self.logger.warning("pytesseract not available")
            return None
        
        try:
            # Open and enhance image
            img = Image.open(image_path)
            
            # Enhance contrast
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(2.0)
            
            # OCR with Tesseract
            text = pytesseract.image_to_string(img, lang='eng')
            self.logger.debug(f"Tesseract raw text: {text}")
            
            # Try to extract MRZ lines from text
            data = self._parse_mrz_from_text(text)
            if data:
                data.raw_text = text
                return data
            
            # If no MRZ found, try to extract data from regular text
            data = self._parse_passport_text(text)
            data.raw_text = text
            return data
            
        except Exception as e:
            self.logger.error(f"Error reading with Tesseract: {e}")
            return None
    
    def read_with_easyocr(self, image_path: str) -> Optional[PassportData]:
        """Read passport using EasyOCR (no system dependencies)"""
        if not EASYOCR_AVAILABLE:
            self.logger.warning("EasyOCR not available")
            return None
        
        try:
            reader = get_easyocr_reader()
            if not reader:
                return None
            
            self.logger.info("Running EasyOCR on image...")
            results = reader.readtext(image_path)
            
            # Combine all text
            text = '\n'.join([r[1] for r in results])
            self.logger.debug(f"EasyOCR raw text: {text}")
            
            # Try to extract MRZ lines
            data = self._parse_mrz_from_text(text)
            if data and data.confidence > 0.3:
                data.raw_text = text
                return data
            
            # Fallback to regular text parsing
            data = self._parse_passport_text(text)
            data.raw_text = text
            return data
            
        except Exception as e:
            self.logger.error(f"Error reading with EasyOCR: {e}")
            return None
    
    def _parse_mrz_from_text(self, text: str) -> Optional[PassportData]:
        """Try to find and parse MRZ lines from OCR text"""
        text_upper = text.upper()
        
        # Try to find MRZ pattern P<XXX (passport type + country)
        # This indicates start of MRZ line 1
        mrz_start = re.search(r'P[<\s]*([A-Z]{3})', text_upper)
        
        if mrz_start:
            # Try to extract MRZ-like data even if lines are broken
            data = PassportData()
            
            # Get text after P<XXX
            start_pos = mrz_start.start()
            mrz_text = text_upper[start_pos:start_pos+200]  # Get next ~200 chars
            
            # Clean for MRZ parsing
            mrz_clean = re.sub(r'[^A-Z0-9<\n]', '', mrz_text)
            
            # Country code
            data.issuing_country = mrz_start.group(1)
            data.nationality = mrz_start.group(1)
            
            # Try to find name (after country, before <<)
            name_match = re.search(r'P<' + data.issuing_country + r'([A-Z]+)<<([A-Z<]*)', mrz_clean)
            if name_match:
                data.surname = name_match.group(1)
                data.given_names = name_match.group(2).replace('<', ' ').strip()
                data.full_name = f"{data.surname} {data.given_names}".strip()
            
            # Try to find passport number (9 chars, may have check digit)
            passport_match = re.search(r'(\d{9})\d?<', mrz_clean)
            if not passport_match:
                # Try without <
                passport_match = re.search(r'[<\s](\d{8,9})\d?[<\s]', mrz_clean)
            if passport_match:
                data.passport_number = passport_match.group(1)
            
            # Try to find DOB (YYMMDD format)
            dob_match = re.search(r'(\d{6})\d[MF<]', mrz_clean)
            if dob_match:
                data.date_of_birth = self._format_mrz_date(dob_match.group(1))
            
            # Try to find expiry date
            expiry_match = re.search(r'[MF](\d{6})\d', mrz_clean)
            if expiry_match:
                data.expiry_date = self._format_mrz_date(expiry_match.group(1))
            
            # Find sex
            if 'M' in mrz_clean[30:35] if len(mrz_clean) > 35 else False:
                data.sex = 'M'
            elif 'F' in mrz_clean[30:35] if len(mrz_clean) > 35 else False:
                data.sex = 'F'
            
            if data.passport_number or data.full_name:
                data.confidence = 0.6
                return data
        
        # Fallback: try traditional line-based parsing
        lines = text_upper.split('\n')
        mrz_lines = []
        for line in lines:
            clean_line = re.sub(r'[^A-Z0-9<]', '', line)
            if len(clean_line) >= 40 and len(clean_line) <= 50:
                mrz_lines.append(clean_line[:44])
        
        if len(mrz_lines) >= 2:
            return self._parse_mrz_lines(mrz_lines[-2], mrz_lines[-1])
        
        return None
    
    def _parse_mrz_lines(self, line1: str, line2: str) -> PassportData:
        """Parse MRZ lines according to ICAO Doc 9303"""
        data = PassportData()
        data.mrz_line1 = line1
        data.mrz_line2 = line2
        
        try:
            # Line 1: P<COUNTRY<SURNAME<<GIVEN<NAMES<<<<<<<<<<<<<
            if len(line1) >= 44:
                data.issuing_country = line1[2:5].replace('<', '')
                
                names_part = line1[5:44]
                names_split = names_part.split('<<')
                if len(names_split) >= 2:
                    data.surname = names_split[0].replace('<', ' ').strip()
                    data.given_names = names_split[1].replace('<', ' ').strip()
                data.full_name = f"{data.surname} {data.given_names}".strip()
            
            # Line 2: PASSPORT_NO<CHECK<NATIONALITY<DOB<CHECK<SEX<EXPIRY<CHECK<<<<<<<<<CHECK
            if len(line2) >= 44:
                data.passport_number = line2[0:9].replace('<', '')
                data.nationality = line2[10:13].replace('<', '')
                data.date_of_birth = self._format_mrz_date(line2[13:19])
                data.sex = line2[20]
                data.expiry_date = self._format_mrz_date(line2[21:27])
                
            data.confidence = 0.7
            
        except Exception as e:
            self.logger.error(f"Error parsing MRZ lines: {e}")
        
        return data
    
    def _parse_passport_text(self, text: str) -> PassportData:
        """Extract passport data from regular OCR text"""
        data = PassportData()
        data.confidence = 0.3
        
        text_upper = text.upper()
        # Clean text - remove extra spaces and newlines
        text_clean = ' '.join(text_upper.split())
        
        # Try to find passport number (various formats)
        # Format: 2 digits + 7 digits (Russian), or letters + digits
        passport_patterns = [
            r'\b(\d{2}\s?\d{7})\b',  # Russian: 76 8965251
            r'\b(\d{9,10})\b',  # 9-10 digits
            r'\b([A-Z]{1,2}\d{6,9})\b',  # Letters + digits
            r'(\d{4}[\.\s]?\d{4,6})',  # Numbers with dot/space
        ]
        
        for pattern in passport_patterns:
            passport_match = re.search(pattern, text_clean)
            if passport_match:
                # Clean the match
                number = re.sub(r'[\s\.]', '', passport_match.group(1))
                if len(number) >= 7:
                    data.passport_number = number
                    data.confidence = 0.5
                    break
        
        # Try to find dates in various formats
        date_patterns = [
            r'\b(\d{2}[/.\-]\d{2}[/.\-]\d{4})\b',  # DD/MM/YYYY
            r'\b(\d{2}[/.\-]\d{2}[/.\-]\d{2})\b',  # DD/MM/YY
            r'\b(\d{6})\b',  # YYMMDD or DDMMYY (MRZ format)
        ]
        
        dates_found = []
        for pattern in date_patterns:
            matches = re.findall(pattern, text_clean)
            dates_found.extend(matches)
        
        # Filter valid dates
        for date_str in dates_found:
            if len(date_str) == 6:
                # Try to parse as YYMMDD
                try:
                    yy = int(date_str[0:2])
                    mm = int(date_str[2:4])
                    dd = int(date_str[4:6])
                    if 1 <= mm <= 12 and 1 <= dd <= 31:
                        formatted = self._format_mrz_date(date_str)
                        if not data.date_of_birth:
                            data.date_of_birth = formatted
                        else:
                            data.expiry_date = formatted
                except:
                    pass
            else:
                if not data.date_of_birth:
                    data.date_of_birth = date_str
                else:
                    data.expiry_date = date_str
        
        # Try to find name (look for P<RUS pattern or common name patterns)
        # MRZ name pattern: SURNAME<<GIVEN<NAMES
        name_match = re.search(r'P<\w{3}([A-Z]+)<<([A-Z<]+)', text_clean)
        if name_match:
            data.surname = name_match.group(1).replace('<', ' ').strip()
            data.given_names = name_match.group(2).replace('<', ' ').strip()
            data.full_name = f"{data.surname} {data.given_names}".strip()
            data.confidence = 0.6
        else:
            # Look for names after common labels
            name_patterns = [
                r'(?:SURNAME|ФАМИЛИЯ)[:\s]*([A-ZА-Я]+)',
                r'(?:NAME|ИМЯ)[:\s]*([A-ZА-Я]+)',
            ]
            for pattern in name_patterns:
                match = re.search(pattern, text_clean)
                if match:
                    if not data.surname:
                        data.surname = match.group(1)
                    elif not data.given_names:
                        data.given_names = match.group(1)
        
        if data.surname and data.given_names:
            data.full_name = f"{data.surname} {data.given_names}"
        
        # Try to find nationality
        nationalities = {
            'RUSSIAN': 'RUS', 'RUSSIA': 'RUS', 'RUS': 'RUS', 'РОССИЙСКАЯ': 'RUS',
            'INDONESIA': 'IDN', 'IDN': 'IDN',
            'USA': 'USA', 'AMERICAN': 'USA', 'UNITED STATES': 'USA',
            'FEDERATION': 'RUS',  # часто встречается в тексте
        }
        for nat, code in nationalities.items():
            if nat in text_clean:
                data.nationality = code
                break
        
        # Try to find sex
        if ' M ' in text_clean or '/M/' in text_clean or 'МУЖ' in text_clean:
            data.sex = 'M'
        elif ' F ' in text_clean or '/F/' in text_clean or 'ЖЕН' in text_clean:
            data.sex = 'F'
        
        return data
    
    def _format_mrz_date(self, date_str: str) -> str:
        """Format MRZ date (YYMMDD) to readable format"""
        if len(date_str) != 6:
            return date_str
        
        try:
            yy = int(date_str[0:2])
            mm = date_str[2:4]
            dd = date_str[4:6]
            
            # Determine century
            current_year = datetime.now().year % 100
            if yy > current_year + 10:
                year = 1900 + yy
            else:
                year = 2000 + yy
            
            return f"{dd}/{mm}/{year}"
        except:
            return date_str
    
    async def extract_passport_data(self, file_path: str) -> PassportData:
        """
        Main method to extract passport data from image or PDF
        
        Args:
            file_path: Path to passport image or PDF
            
        Returns:
            PassportData with extracted information
        """
        self.logger.info(f"Processing passport: {file_path}")
        
        path = Path(file_path)
        
        # Convert PDF if needed
        if path.suffix.lower() == '.pdf':
            converted_path = self.convert_pdf_to_image(file_path)
            if converted_path:
                file_path = converted_path
            else:
                return PassportData(confidence=0.0)
        
        # Try passporteye first (best for MRZ)
        data = self.read_mrz_passporteye(file_path)
        if data and data.confidence > 0.5:
            self.logger.info(f"MRZ extracted successfully: {data.full_name}")
            return data
        
        # Preprocess image
        preprocessed_path = self.preprocess_image(file_path)
        
        # Try passporteye on preprocessed image
        if preprocessed_path != file_path:
            data = self.read_mrz_passporteye(preprocessed_path)
            if data and data.confidence > 0.5:
                self.logger.info(f"MRZ extracted from preprocessed: {data.full_name}")
                return data
        
        # Try Tesseract
        try:
            data = self.read_with_tesseract(preprocessed_path or file_path)
            if data and data.confidence > 0.3:
                self.logger.info(f"Tesseract extraction: {data.to_dict()}")
                return data
        except Exception as e:
            self.logger.warning(f"Tesseract failed: {e}")
        
        # Fallback to EasyOCR (no system dependencies required)
        data = self.read_with_easyocr(preprocessed_path or file_path)
        if data:
            self.logger.info(f"EasyOCR extraction: {data.to_dict()}")
            return data
        
        # Return empty data if nothing worked
        self.logger.warning("Could not extract passport data")
        return PassportData(confidence=0.0)


# Convenience function
async def extract_passport_data(file_path: str) -> PassportData:
    """Extract passport data from file"""
    ocr = PassportOCR()
    return await ocr.extract_passport_data(file_path)

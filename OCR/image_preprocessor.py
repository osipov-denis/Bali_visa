"""
Image preprocessing for better OCR results
"""
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Check available libraries
try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    logger.warning("OpenCV not available. Install with: pip install opencv-python")

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False


class ImagePreprocessor:
    """Preprocess images for OCR"""
    
    def __init__(self):
        self.logger = logging.getLogger("ocr.preprocessor")
    
    def convert_pdf_to_image(self, pdf_path: str, output_path: Optional[str] = None) -> Optional[str]:
        """Convert PDF to image"""
        if output_path is None:
            output_path = str(Path(pdf_path).with_suffix('.jpg'))
        
        if PYMUPDF_AVAILABLE:
            try:
                doc = fitz.open(pdf_path)
                page = doc[0]
                # High resolution for better OCR
                mat = fitz.Matrix(2.0, 2.0)
                pix = page.get_pixmap(matrix=mat)
                pix.save(output_path)
                doc.close()
                self.logger.info(f"PDF converted to image: {output_path}")
                return output_path
            except Exception as e:
                self.logger.error(f"PyMuPDF conversion failed: {e}")
        
        # Fallback to pdf2image
        try:
            from pdf2image import convert_from_path
            images = convert_from_path(pdf_path, first_page=1, last_page=1)
            if images:
                images[0].save(output_path, 'JPEG')
                self.logger.info(f"PDF converted with pdf2image: {output_path}")
                return output_path
        except Exception as e:
            self.logger.warning(f"pdf2image conversion failed: {e}")
        
        return None
    
    def preprocess_for_ocr(self, image_path: str, output_path: Optional[str] = None) -> str:
        """Apply preprocessing to improve OCR accuracy"""
        if not CV2_AVAILABLE:
            return image_path
        
        if output_path is None:
            path = Path(image_path)
            output_path = str(path.parent / f"{path.stem}_processed{path.suffix}")
        
        try:
            # Read image
            img = cv2.imread(image_path)
            if img is None:
                return image_path
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Denoise
            denoised = cv2.bilateralFilter(gray, 11, 17, 17)
            
            # Increase contrast using CLAHE
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            contrast = clahe.apply(denoised)
            
            # Adaptive thresholding for text
            # Use both methods and combine
            thresh1 = cv2.adaptiveThreshold(
                contrast, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 11, 2
            )
            
            # Save processed image
            cv2.imwrite(output_path, contrast)  # Use contrast version, not thresholded
            
            self.logger.info(f"Image preprocessed: {output_path}")
            return output_path
        except Exception as e:
            self.logger.error(f"Preprocessing failed: {e}")
            return image_path
    
    def extract_mrz_region(self, image_path: str) -> Optional[str]:
        """Try to extract just the MRZ region from passport image"""
        if not CV2_AVAILABLE:
            return None
        
        try:
            img = cv2.imread(image_path)
            if img is None:
                return None
            
            height, width = img.shape[:2]
            
            # MRZ is typically in the bottom 25% of the image
            mrz_region = img[int(height * 0.70):, :]
            
            # Save MRZ region
            path = Path(image_path)
            mrz_path = str(path.parent / f"{path.stem}_mrz{path.suffix}")
            cv2.imwrite(mrz_path, mrz_region)
            
            self.logger.info(f"MRZ region extracted: {mrz_path}")
            return mrz_path
        except Exception as e:
            self.logger.error(f"MRZ extraction failed: {e}")
            return None
    
    def prepare_image(self, file_path: str) -> str:
        """
        Prepare image for OCR:
        1. Convert PDF to image if needed
        2. Apply preprocessing
        Returns path to processed image
        """
        path = Path(file_path)
        
        # Check if PDF
        if path.suffix.lower() == '.pdf':
            image_path = self.convert_pdf_to_image(file_path)
            if not image_path:
                return file_path
        else:
            image_path = file_path
        
        # Preprocess for better OCR
        processed_path = self.preprocess_for_ocr(image_path)
        return processed_path

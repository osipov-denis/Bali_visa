"""
OCR Manager - Multi-engine processing with majority voting
"""
import logging
import asyncio
from pathlib import Path
from typing import List, Optional, Dict, Any
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json

try:
    from .models import PassportData, OCRResult
    from .image_preprocessor import ImagePreprocessor
    from .engines.easyocr_engine import EasyOCREngine
    from .engines.paddle_engine import PaddleOCREngine
    from .engines.tesseract_engine import TesseractEngine
except ImportError:
    from models import PassportData, OCRResult
    from image_preprocessor import ImagePreprocessor
    from engines.easyocr_engine import EasyOCREngine
    from engines.paddle_engine import PaddleOCREngine
    from engines.tesseract_engine import TesseractEngine

logger = logging.getLogger(__name__)


class OCRManager:
    """
    Multi-engine OCR Manager with majority voting
    
    Combines results from multiple OCR engines and uses
    majority voting to determine the most accurate result.
    """
    
    def __init__(self, engines: Optional[List[str]] = None):
        """
        Initialize OCR Manager
        
        Args:
            engines: List of engine names to use. Default: all available
                     Options: 'easyocr', 'paddleocr', 'tesseract'
        """
        self.logger = logging.getLogger("ocr.manager")
        self.preprocessor = ImagePreprocessor()
        
        # Available engines
        self.available_engines = {
            'easyocr': EasyOCREngine,
            'paddleocr': PaddleOCREngine,
            'tesseract': TesseractEngine,
        }
        
        # Initialize requested engines
        if engines is None:
            engines = ['easyocr', 'paddleocr', 'tesseract']
        
        self.engines = {}
        for name in engines:
            if name in self.available_engines:
                self.engines[name] = self.available_engines[name]()
    
    def process(self, file_path: str, preprocess: bool = True) -> OCRResult:
        """
        Process image/PDF with all engines and return combined result
        
        Args:
            file_path: Path to image or PDF file
            preprocess: Whether to preprocess image for better accuracy
        
        Returns:
            OCRResult with combined data from all engines
        """
        import time
        start_time = time.time()
        
        self.logger.info(f"Processing file: {file_path}")
        
        # Prepare image
        if preprocess:
            processed_path = self.preprocessor.prepare_image(file_path)
        else:
            processed_path = file_path
        
        # Run all engines
        engine_results = {}
        for name, engine in self.engines.items():
            try:
                self.logger.info(f"Running {name}...")
                result = engine.process(processed_path)
                engine_results[name] = result
                self.logger.info(f"{name}: confidence={result.confidence:.1%}, passport={result.passport_number}")
            except Exception as e:
                self.logger.error(f"Engine {name} failed: {e}")
                engine_results[name] = PassportData(engine=name, confidence=0.0)
        
        # Combine results with majority voting
        combined = self._majority_vote(engine_results)
        combined.total_processing_time = time.time() - start_time
        combined.engines_used = list(self.engines.keys())
        
        return combined
    
    async def process_async(self, file_path: str, preprocess: bool = True) -> OCRResult:
        """Async version of process()"""
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor() as executor:
            result = await loop.run_in_executor(
                executor, 
                lambda: self.process(file_path, preprocess)
            )
        return result
    
    def _majority_vote(self, engine_results: Dict[str, PassportData]) -> OCRResult:
        """
        Combine results from multiple engines using majority voting
        
        For each field, select the value that appears most frequently
        among engines, weighted by confidence.
        """
        result = OCRResult()
        result.engine_results = engine_results
        
        if not engine_results:
            return result
        
        # Fields to vote on
        fields = [
            'passport_number', 'full_name', 'surname', 'given_names',
            'nationality', 'date_of_birth', 'sex', 'expiry_date', 'issuing_country'
        ]
        
        final_data = PassportData()
        agreement_counts = []
        
        for field in fields:
            # Collect non-empty values with confidence
            values = []
            for engine_name, data in engine_results.items():
                value = getattr(data, field, None)
                if value:
                    values.append((value, data.confidence, engine_name))
            
            if not values:
                continue
            
            # Find most common value (weighted by confidence)
            value_scores = {}
            for value, confidence, engine in values:
                # Normalize value for comparison
                normalized = self._normalize_value(field, value)
                if normalized not in value_scores:
                    value_scores[normalized] = {'score': 0, 'original': value, 'engines': []}
                value_scores[normalized]['score'] += confidence
                value_scores[normalized]['engines'].append(engine)
            
            # Select best value
            if value_scores:
                best = max(value_scores.items(), key=lambda x: x[1]['score'])
                setattr(final_data, field, best[1]['original'])
                
                # Calculate agreement (how many engines agreed)
                agreement = len(best[1]['engines']) / len(engine_results)
                agreement_counts.append(agreement)
        
        # Set full_name if not set but we have surname/given_names
        if not final_data.full_name and (final_data.surname or final_data.given_names):
            parts = [final_data.surname or '', final_data.given_names or '']
            final_data.full_name = ' '.join(filter(None, parts))
        
        # Calculate overall confidence and agreement
        if agreement_counts:
            result.agreement_score = sum(agreement_counts) / len(agreement_counts)
        
        # Final confidence = best engine confidence * agreement score
        best_engine = max(engine_results.items(), key=lambda x: x[1].confidence)
        result.best_engine = best_engine[0]
        final_data.confidence = best_engine[1].confidence * result.agreement_score
        final_data.engine = "majority_vote"
        
        result.final = final_data
        return result
    
    def _normalize_value(self, field: str, value: str) -> str:
        """Normalize value for comparison"""
        if not value:
            return ""
        
        # Remove spaces and convert to uppercase for comparison
        normalized = value.upper().replace(' ', '').replace('-', '').replace('.', '')
        
        # Special handling for dates
        if 'date' in field:
            # Extract just digits for date comparison
            normalized = ''.join(c for c in normalized if c.isdigit())
        
        return normalized
    
    def save_results(self, result: OCRResult, output_path: str):
        """Save OCR results to JSON file"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result.to_dict(), f, indent=2, ensure_ascii=False)
        self.logger.info(f"Results saved to: {output_path}")
    
    def generate_report(self, result: OCRResult) -> str:
        """Generate comparison report"""
        return result.to_comparison_report()


# Convenience function for simple usage
def extract_passport_data(
    file_path: str,
    engines: Optional[List[str]] = None,
    preprocess: bool = True
) -> OCRResult:
    """
    Extract passport data from image or PDF
    
    Args:
        file_path: Path to passport image or PDF
        engines: List of OCR engines to use (default: all)
        preprocess: Whether to preprocess image
    
    Returns:
        OCRResult with extracted data
    
    Example:
        >>> result = extract_passport_data("passport.pdf")
        >>> print(result.final.passport_number)
        >>> print(result.generate_report())
    """
    manager = OCRManager(engines=engines)
    return manager.process(file_path, preprocess=preprocess)


# Async version
async def extract_passport_data_async(
    file_path: str,
    engines: Optional[List[str]] = None,
    preprocess: bool = True
) -> OCRResult:
    """Async version of extract_passport_data"""
    manager = OCRManager(engines=engines)
    return await manager.process_async(file_path, preprocess=preprocess)

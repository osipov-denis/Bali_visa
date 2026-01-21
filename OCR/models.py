"""
Data models for OCR results
"""
from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from datetime import datetime


@dataclass
class PassportData:
    """Extracted passport data from a single OCR engine"""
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
            'confidence': self.confidence,
            'engine': self.engine,
            'processing_time': self.processing_time
        }
    
    def get_filled_fields_count(self) -> int:
        """Count non-empty fields"""
        count = 0
        if self.full_name: count += 1
        if self.passport_number: count += 1
        if self.nationality: count += 1
        if self.date_of_birth: count += 1
        if self.expiry_date: count += 1
        if self.sex: count += 1
        return count


@dataclass
class OCRResult:
    """Combined OCR result with majority voting"""
    final: PassportData = field(default_factory=PassportData)
    engine_results: Dict[str, PassportData] = field(default_factory=dict)
    agreement_score: float = 0.0
    total_processing_time: float = 0.0
    engines_used: list = field(default_factory=list)
    best_engine: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'final': self.final.to_dict(),
            'engine_results': {k: v.to_dict() for k, v in self.engine_results.items()},
            'agreement_score': self.agreement_score,
            'total_processing_time': self.total_processing_time,
            'engines_used': self.engines_used,
            'best_engine': self.best_engine
        }
    
    def to_comparison_report(self) -> str:
        """Generate human-readable comparison report"""
        lines = []
        lines.append("=" * 70)
        lines.append("OCR COMPARISON REPORT")
        lines.append("=" * 70)
        lines.append(f"Engines used: {', '.join(self.engines_used)}")
        lines.append(f"Best engine: {self.best_engine}")
        lines.append(f"Agreement score: {self.agreement_score:.1%}")
        lines.append(f"Total time: {self.total_processing_time:.2f}s")
        lines.append("")
        
        # Field comparison table
        fields = ['passport_number', 'full_name', 'date_of_birth', 'expiry_date', 'nationality', 'sex']
        
        lines.append("-" * 70)
        header = f"{'Field':<20}"
        for engine in self.engines_used:
            header += f" | {engine:<15}"
        header += f" | {'FINAL':<15}"
        lines.append(header)
        lines.append("-" * 70)
        
        for field_name in fields:
            row = f"{field_name:<20}"
            for engine in self.engines_used:
                result = self.engine_results.get(engine, PassportData())
                value = getattr(result, field_name, None) or "-"
                row += f" | {str(value)[:15]:<15}"
            final_value = getattr(self.final, field_name, None) or "-"
            row += f" | {str(final_value)[:15]:<15}"
            lines.append(row)
        
        lines.append("-" * 70)
        
        # Confidence scores
        lines.append("")
        lines.append("Confidence scores:")
        for engine in self.engines_used:
            result = self.engine_results.get(engine, PassportData())
            lines.append(f"  {engine}: {result.confidence:.1%} (time: {result.processing_time:.2f}s)")
        lines.append(f"  FINAL: {self.final.confidence:.1%}")
        
        lines.append("=" * 70)
        return "\n".join(lines)

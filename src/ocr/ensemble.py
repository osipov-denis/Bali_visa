"""OCR ensemble voting system."""
from typing import List, Dict, Any
from collections import Counter
from .base import OCREngine, PassportData


class OCREnsemble(OCREngine):
    """Ensemble of multiple OCR engines with voting."""

    def __init__(self, engines: List[OCREngine]):
        """Initialize ensemble with list of OCR engines.

        Args:
            engines: List of OCR engine instances.
        """
        self.engines = engines

    async def extract_passport(self, image_bytes: bytes) -> PassportData:
        """Extract passport data using ensemble voting.

        Args:
            image_bytes: Image file as bytes.

        Returns:
            Extracted passport data based on ensemble voting.
        """
        # Collect results from all engines
        results = []
        for engine in self.engines:
            result = await engine.extract_passport(image_bytes)
            results.append(result)

        if not results:
            return PassportData()

        # Use majority voting for each field
        return self._majority_vote(results)

    def _majority_vote(self, results: List[PassportData]) -> PassportData:
        """Apply majority voting to combine results from multiple engines.

        Args:
            results: List of PassportData from different engines.

        Returns:
            PassportData with majority-voted field values.
        """
        # Get all field names from PassportData
        field_names = PassportData.model_fields.keys()

        # Build result with majority vote for each field
        voted_data = {}
        for field in field_names:
            # Collect all non-None values for this field
            values = [
                getattr(result, field)
                for result in results
                if getattr(result, field) is not None
            ]

            if values:
                # Use Counter to find most common value
                counter = Counter(values)
                most_common = counter.most_common(1)
                if most_common:
                    voted_data[field] = most_common[0][0]
                else:
                    voted_data[field] = None
            else:
                voted_data[field] = None

        return PassportData(**voted_data)

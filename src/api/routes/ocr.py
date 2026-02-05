"""OCR API routes."""
from fastapi import APIRouter, UploadFile, HTTPException
from src.ocr.base import PassportData
from src.ocr.tesseract import TesseractEngine

router = APIRouter(prefix="/api/v1/ocr", tags=["ocr"])

# Initialize OCR engine
ocr_engine = TesseractEngine()


@router.post("/extract-passport")
async def extract_passport(file: UploadFile) -> PassportData:
    """Extract passport data from uploaded image.

    Args:
        file: Uploaded image file.

    Returns:
        Extracted passport data.

    Raises:
        HTTPException: If file processing fails.
    """
    try:
        # Read file content
        image_bytes = await file.read()

        # Validate file is not empty
        if not image_bytes:
            raise HTTPException(status_code=400, detail="Empty file provided")

        # Process with OCR engine
        passport_data = await ocr_engine.extract_passport(image_bytes)

        return passport_data

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Catch unexpected errors and return 500
        raise HTTPException(status_code=500, detail=f"OCR processing failed: {str(e)}")

"""OCR API routes."""
from fastapi import APIRouter, UploadFile
from src.ocr.base import PassportData

router = APIRouter(prefix="/api/v1/ocr", tags=["ocr"])


@router.post("/extract-passport")
async def extract_passport(file: UploadFile) -> PassportData:
    """Extract passport data from uploaded image.

    Args:
        file: Uploaded image file.

    Returns:
        Extracted passport data.
    """
    # Placeholder - will implement in next steps
    return PassportData()

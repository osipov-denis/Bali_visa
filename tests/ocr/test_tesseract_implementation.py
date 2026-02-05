"""Test Tesseract OCR engine implementation."""
import pytest
import io
import asyncio
from PIL import Image
from src.ocr.tesseract import TesseractEngine
from src.ocr.base import PassportData


def _is_tesseract_available():
    """Check if Tesseract OCR is installed."""
    try:
        import pytesseract
        pytesseract.get_tesseract_version()
        return True
    except Exception:
        return False


@pytest.mark.skipif(not _is_tesseract_available(), reason="Tesseract OCR not installed")
@pytest.mark.asyncio
async def test_tesseract_extract_from_text_image():
    """Test that Tesseract can extract text from simple image."""
    engine = TesseractEngine()

    # Create image with white background and black text
    img = Image.new('RGB', (400, 100), color='white')
    from PIL import ImageDraw, ImageFont
    draw = ImageDraw.Draw(img)

    # Draw text (use default font)
    text = "TEST123"
    draw.text((10, 10), text, fill='black')

    # Convert to bytes
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    image_bytes = img_bytes.getvalue()

    # Extract
    result = await engine.extract_passport(image_bytes)

    assert result is not None
    assert isinstance(result, PassportData)


@pytest.mark.skipif(not _is_tesseract_available(), reason="Tesseract OCR not installed")
@pytest.mark.asyncio
async def test_tesseract_passport_number_extraction():
    """Test passport number regex extraction."""
    engine = TesseractEngine()

    # Create image with passport-like number
    img = Image.new('RGB', (400, 100), color='white')
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)

    # Draw passport number
    text = "AB1234567"
    draw.text((10, 10), text, fill='black')

    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    image_bytes = img_bytes.getvalue()

    result = await engine.extract_passport(image_bytes)

    # Should extract passport number
    assert result.passport_number is not None
    assert len(result.passport_number) >= 6


@pytest.mark.asyncio
async def test_tesseract_timeout_support():
    """Test that Tesseract engine supports timeout."""
    engine = TesseractEngine(timeout=5.0)

    img = Image.new('RGB', (100, 100), color='white')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    image_bytes = img_bytes.getvalue()

    # Should complete within timeout
    result = await asyncio.wait_for(
        engine.extract_passport(image_bytes),
        timeout=6.0
    )

    assert result is not None


@pytest.mark.asyncio
async def test_tesseract_handles_invalid_image():
    """Test that Tesseract handles invalid image gracefully."""
    engine = TesseractEngine()

    # Invalid image bytes
    invalid_bytes = b"not an image"

    result = await engine.extract_passport(invalid_bytes)

    # Should return empty PassportData, not crash
    assert result is not None
    assert isinstance(result, PassportData)


@pytest.mark.skipif(not _is_tesseract_available(), reason="Tesseract OCR not installed")
@pytest.mark.asyncio
async def test_tesseract_date_extraction():
    """Test date of birth extraction from passport."""
    engine = TesseractEngine()

    img = Image.new('RGB', (400, 100), color='white')
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)

    # Draw date in format DD.MM.YYYY
    text = "15.03.1990"
    draw.text((10, 10), text, fill='black')

    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    image_bytes = img_bytes.getvalue()

    result = await engine.extract_passport(image_bytes)

    # Should extract date
    assert result.date_of_birth is not None

"""
OCR Client Module
Handles PDF text extraction.

Primary extraction uses pdfplumber (fast, accurate for text-based PDFs).
Falls back to Tesseract OCR via pdf2image for scanned/image-only PDFs.
"""

import logging
import os
import re
from io import BytesIO

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Auto-detect Tesseract and Poppler on Windows (common install locations)
# ---------------------------------------------------------------------------
_TESSERACT_CMD = None
_POPPLER_PATH = None

if os.name == "nt":
    # Common Tesseract install paths on Windows
    _tesseract_candidates = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        os.path.expanduser(r"~\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"),
        os.path.expanduser(r"~\AppData\Local\Tesseract-OCR\tesseract.exe"),
    ]
    for _p in _tesseract_candidates:
        if os.path.isfile(_p):
            _TESSERACT_CMD = _p
            break

    # Common Poppler install paths on Windows
    _poppler_candidates = [
        os.path.expanduser(r"~\AppData\Local\Programs\poppler-24.08.0\Library\bin"),
        os.path.expanduser(r"~\AppData\Local\poppler-24.08.0\Library\bin"),
        r"C:\Program Files\poppler\Library\bin",
        r"C:\Program Files (x86)\poppler\Library\bin",
    ]
    for _p in _poppler_candidates:
        if os.path.isdir(_p):
            _POPPLER_PATH = _p
            break

if _TESSERACT_CMD:
    os.environ.setdefault("TESSERACT_CMD", _TESSERACT_CMD)
    logger.info(f"Tesseract found at: {_TESSERACT_CMD}")

if _POPPLER_PATH:
    os.environ["PATH"] = _POPPLER_PATH + os.pathsep + os.environ.get("PATH", "")
    logger.info(f"Poppler found at: {_POPPLER_PATH}")


async def extract_text_from_pdf(pdf_bytes: bytes) -> dict:
    """
    Extract text from a PDF.

    Uses pdfplumber to pull the embedded text layer directly. This is fast
    and accurate for digital questionnaires with selectable text. If pdfplumber
    returns no text (scanned/image-only PDF), falls back to Tesseract OCR.

    Returns a dict with:
      - "flat": single-line text optimized for score regex extraction
      - "markdown": newline-separated text for patient detail extraction
    """
    try:
        text = _extract_with_pdfplumber(pdf_bytes)
        if not text or not text.strip():
            logger.info("pdfplumber returned no text — trying Tesseract OCR fallback")
            text = _extract_with_tesseract(pdf_bytes)

        if not text or not text.strip():
            raise Exception("No text could be extracted from the PDF")

        # Flat text: collapse to a single line for reliable score regex
        flat_text = re.sub(r'\s+', ' ', text).strip()

        return {
            "flat": flat_text,
            "markdown": text.strip(),
        }

    except Exception as e:
        raise Exception(f"Error extracting text from PDF: {str(e)}") from e


def _extract_with_pdfplumber(pdf_bytes: bytes) -> str:
    """Extract text using pdfplumber (fast, no model downloads)."""
    import pdfplumber
    text_parts = []
    with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text_parts.append(page_text)
    return "\n".join(text_parts)


def _extract_with_tesseract(pdf_bytes: bytes) -> str:
    """
    Extract text from scanned/image-only PDFs using Tesseract OCR.

    Requires:
      - pytesseract (pip install pytesseract)
      - Pillow (pip install Pillow)
      - pdf2image (pip install pdf2image)
      - Tesseract binary on the system (https://github.com/tesseract-ocr/tesseract)
      - Poppler binaries on the system (for pdf2image)
    """
    try:
        import pytesseract
        from pdf2image import convert_from_bytes
    except ImportError as e:
        raise Exception(
            "Scanned PDF detected but OCR fallback not installed. "
            "Install with: pip install pytesseract pdf2image Pillow"
        ) from e

    # Point pytesseract to the detected binary if available
    if _TESSERACT_CMD:
        pytesseract.pytesseract.tesseract_cmd = _TESSERACT_CMD

    # Convert PDF pages to images, then OCR each
    images = convert_from_bytes(pdf_bytes, dpi=300)
    text_parts = []
    for i, img in enumerate(images):
        logger.info(f"OCR processing page {i + 1}/{len(images)}")
        page_text = pytesseract.image_to_string(img)
        text_parts.append(page_text)
    return "\n".join(text_parts)

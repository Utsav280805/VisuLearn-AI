"""
VisuLearn AI - Text Processing Utilities
Handles PDF extraction, OCR, text chunking, and reading level analysis.
"""

import io
import re
import logging

logger = logging.getLogger(__name__)


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF file using PyPDF2, falling back to pdfplumber."""
    text = ""

    # Try PyPDF2 first (faster)
    try:
        from PyPDF2 import PdfReader

        reader = PdfReader(io.BytesIO(file_bytes))
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n\n"
    except Exception as e:
        logger.warning(f"PyPDF2 extraction failed: {e}")

    # Fallback to pdfplumber if PyPDF2 got nothing useful
    if len(text.strip()) < 50:
        try:
            import pdfplumber

            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
        except Exception as e:
            logger.warning(f"pdfplumber extraction also failed: {e}")

    return text.strip()


def extract_text_from_image(file_bytes: bytes) -> str:
    """Extract text from an image using Tesseract OCR."""
    try:
        import pytesseract
        from PIL import Image

        image = Image.open(io.BytesIO(file_bytes))
        text = pytesseract.image_to_string(image)
        return text.strip()
    except ImportError:
        logger.warning("pytesseract not installed – OCR skipped")
        return ""
    except Exception as e:
        logger.error(f"OCR failed: {e}")
        return ""


def chunk_text(text: str, chunk_size: int = 512, overlap: int = 50) -> list[str]:
    """
    Split text into overlapping chunks using sentence-aware boundaries.
    Keeps paragraphs intact where possible.
    """
    # Split by paragraphs first
    paragraphs = re.split(r"\n{2,}", text)
    chunks: list[str] = []
    current_chunk = ""

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        # If adding this paragraph exceeds chunk size, save current and start new
        if len(current_chunk) + len(para) > chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            # Keep overlap from the end of the current chunk
            words = current_chunk.split()
            overlap_text = " ".join(words[-overlap:]) if len(words) > overlap else current_chunk
            current_chunk = overlap_text + " " + para
        else:
            current_chunk += " " + para if current_chunk else para

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks if chunks else [text]


def assess_reading_level(text: str) -> float:
    """Return the Flesch-Kincaid grade level of the text."""
    try:
        from textstat import flesch_kincaid_grade
        return flesch_kincaid_grade(text)
    except ImportError:
        # Manual approximation
        sentences = re.split(r"[.!?]+", text)
        words = text.split()
        if not sentences or not words:
            return 0.0
        avg_sentence_len = len(words) / max(len(sentences), 1)
        return round(avg_sentence_len * 0.39, 1)


def detect_file_type(filename: str) -> str:
    """Determine the file type from extension."""
    ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if ext in ("pdf",):
        return "pdf"
    elif ext in ("png", "jpg", "jpeg", "bmp", "tiff", "webp"):
        return "image"
    elif ext in ("txt", "md", "text"):
        return "text"
    return "unknown"


def clean_text(text: str) -> str:
    """Basic text cleaning: fix spacing, remove control chars."""
    text = re.sub(r"[^\S\n]+", " ", text)  # collapse whitespace
    text = re.sub(r"\n{3,}", "\n\n", text)  # max 2 newlines
    text = re.sub(r"[^\x20-\x7E\n\u0900-\u097F\u00C0-\u024F]", "", text)  # keep ASCII + Devanagari + Latin-ext
    return text.strip()

from pathlib import PurePath

from app.core.config import get_settings
from app.core.exceptions import ProcessingError, ValidationFailed
from app.document_processing.pdf_extractor import extract_pdf
from app.document_processing.pptx_extractor import extract_pptx
from app.document_processing.types import Section

CONTENT_TYPES = {"pdf": "application/pdf",
                 "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation"}


def validate_upload(filename: str, data: bytes) -> str:
    """Return 'pdf' or 'pptx', or raise ValidationFailed."""
    s = get_settings()
    ext = PurePath(filename or "").suffix.lower().lstrip(".")
    if ext not in CONTENT_TYPES:
        raise ValidationFailed("Only PDF and PPTX files are supported.")
    if len(data) == 0:
        raise ValidationFailed("The file is empty.")
    if len(data) > s.max_upload_bytes:
        raise ValidationFailed("The file is larger than 10 MB.")
    if ext == "pdf" and not data.startswith(b"%PDF"):
        raise ValidationFailed("This file doesn't look like a valid PDF.")
    if ext == "pptx" and not data.startswith(b"PK"):
        raise ValidationFailed("This file doesn't look like a valid PPTX.")
    return ext


def total_chars(sections: list[Section]) -> int:
    return sum(len(s.text) for s in sections)


def extract_sections(data: bytes, file_type: str) -> list[Section]:
    """Extract text in slide/page order. Falls back to OCR for image-only PDFs
    when VEZILKA_OCR_MODEL is configured. Never returns insufficient content."""
    min_chars = get_settings().min_text_chars
    sections = extract_pdf(data) if file_type == "pdf" else extract_pptx(data)
    if total_chars(sections) < min_chars and file_type == "pdf":
        from app.ai.ocr import ocr_pdf  # lazy: optional integration
        sections = ocr_pdf(data)
    if total_chars(sections) < min_chars:
        raise ProcessingError(
            "We couldn't find enough text in this file to build a quiz. "
            "Try a file with selectable text, or enable OCR for scanned PDFs.")
    return sections

"""Optional OCR fallback via the gateway's OCR model (dots.mocr). Disabled unless
VEZILKA_OCR_MODEL is set. Image-input format is unverified against the live gateway."""
import base64
import logging

import pymupdf

from app.ai import vezilka_client
from app.core.config import get_settings
from app.core.exceptions import ProcessingError
from app.document_processing.types import Section

log = logging.getLogger("app.ocr")
MAX_PAGES = 30


def ocr_pdf(data: bytes) -> list[Section]:
    model = get_settings().vezilka_ocr_model
    if not model:
        raise ProcessingError("This PDF has no selectable text (it may be scanned) and OCR isn't enabled.")
    doc = pymupdf.open(stream=data, filetype="pdf")
    out: list[Section] = []
    try:
        for i, page in enumerate(doc, start=1):
            if i > MAX_PAGES:
                break
            png = base64.b64encode(page.get_pixmap(dpi=120).tobytes("png")).decode()
            text = vezilka_client.chat_vision(model, png, "Extract the text content from this image.").strip()
            if text:
                out.append(Section(f"Page {i}", text))
    except Exception as e:
        log.warning("OCR failed: %s", type(e).__name__)
        raise ProcessingError("Reading the scanned pages failed. Please try again later.") from e
    return out

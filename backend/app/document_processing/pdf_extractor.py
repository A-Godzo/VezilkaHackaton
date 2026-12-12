import pymupdf

from app.core.exceptions import ProcessingError
from app.document_processing.types import Section


def extract_pdf(data: bytes) -> list[Section]:
    try:
        doc = pymupdf.open(stream=data, filetype="pdf")
    except Exception as e:
        raise ProcessingError("This PDF couldn't be opened. It may be corrupted or password-protected.") from e
    if doc.needs_pass:
        raise ProcessingError("This PDF is password-protected.")
    out = []
    for i, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        if text:
            out.append(Section(f"Page {i}", text))
    return out

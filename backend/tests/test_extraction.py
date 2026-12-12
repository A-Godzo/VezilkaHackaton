import pytest

from app.core.exceptions import ProcessingError, ValidationFailed
from app.document_processing.chunker import chunk_sections
from app.document_processing.pdf_extractor import extract_pdf
from app.document_processing.pptx_extractor import extract_pptx
from app.document_processing.processor import extract_sections, validate_upload
from app.document_processing.types import Section
from tests.conftest import make_pdf, make_pptx


def test_pdf_extraction_preserves_page_order():
    secs = extract_pdf(make_pdf())
    assert [s.label for s in secs][:3] == ["Page 1", "Page 2", "Page 3"]
    assert "B-tree" in secs[0].text


def test_pptx_extraction_titles_bullets_tables_order():
    secs = extract_pptx(make_pptx())
    assert secs[0].label == "Slide 1" and secs[0].text.startswith("Topic 1")
    table = secs[-1].text
    assert "Name | Complexity" in table and "Quicksort | n log n" in table


def test_corrupt_files_raise_processing_error():
    with pytest.raises(ProcessingError):
        extract_pdf(b"%PDF-garbage")
    with pytest.raises(ProcessingError):
        extract_pptx(b"PK not really")


def test_insufficient_text_rejected_without_ocr():
    import pymupdf
    doc = pymupdf.open(); doc.new_page().insert_text((72, 72), "tiny")
    with pytest.raises(ProcessingError):
        extract_sections(doc.tobytes(), "pdf")


@pytest.mark.parametrize("name,data", [("a.txt", b"hello"), ("a.pdf", b"not a pdf"), ("a.pptx", b"nope"),
                                       ("a.pdf", b""), ("a.pdf", b"%PDF" + b"0" * (10 * 1024 * 1024))])
def test_validate_upload_rejects(name, data):
    with pytest.raises(ValidationFailed):
        validate_upload(name, data)


def test_validate_upload_accepts():
    assert validate_upload("x.PDF", make_pdf()) == "pdf"
    assert validate_upload("x.pptx", make_pptx()) == "pptx"


def test_chunker_order_labels_and_size():
    secs = [Section(f"Slide {i}", ("word " * 80).strip()) for i in range(1, 9)]
    chunks = chunk_sections(secs, max_chars=1200)
    assert [c.index for c in chunks] == list(range(len(chunks)))
    assert all(len(c.content) <= 1300 for c in chunks)
    flat = [l for c in chunks for l in c.metadata["sources"]]
    assert flat[0] == "Slide 1" and flat[-1] == "Slide 8"
    assert "[Slide 1]" in chunks[0].content


def test_chunker_splits_giant_line():
    chunks = chunk_sections([Section("Page 1", "x" * 5000)], max_chars=1200)
    assert len(chunks) >= 4 and all(len(c.content) <= 1300 for c in chunks)

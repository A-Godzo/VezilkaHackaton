import io

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

from app.core.exceptions import ProcessingError
from app.document_processing.types import Section


def _shape_lines(shape) -> list[str]:
    lines: list[str] = []
    if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
        for s in shape.shapes:
            lines += _shape_lines(s)
    elif getattr(shape, "has_text_frame", False) and shape.has_text_frame:
        for p in shape.text_frame.paragraphs:
            t = "".join(r.text for r in p.runs).strip()
            if t:
                lines.append(("  " * p.level + "- " + t) if p.level or len(shape.text_frame.paragraphs) > 1 else t)
    elif getattr(shape, "has_table", False) and shape.has_table:
        for row in shape.table.rows:
            cells = [c.text.strip() for c in row.cells if c.text.strip()]
            if cells:
                lines.append(" | ".join(cells))
    return lines


def extract_pptx(data: bytes) -> list[Section]:
    try:
        prs = Presentation(io.BytesIO(data))
    except Exception as e:
        raise ProcessingError("This PowerPoint file couldn't be opened. It may be corrupted.") from e
    out = []
    for i, slide in enumerate(prs.slides, start=1):
        title_shape = slide.shapes.title
        lines: list[str] = []
        if title_shape is not None and title_shape.has_text_frame and title_shape.text_frame.text.strip():
            lines.append(title_shape.text_frame.text.strip())
        for shape in slide.shapes:
            if title_shape is not None and shape.shape_id == title_shape.shape_id:
                continue
            lines += _shape_lines(shape)
        if lines:
            out.append(Section(f"Slide {i}", "\n".join(lines)))
    return out

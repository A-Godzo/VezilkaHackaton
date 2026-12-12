from app.document_processing.types import Chunk, Section


def _split(text: str, n: int) -> list[str]:
    parts: list[str] = []
    cur = ""
    for line in text.splitlines():
        while len(line) > n:
            if cur:
                parts.append(cur)
                cur = ""
            parts.append(line[:n])
            line = line[n:]
        if cur and len(cur) + len(line) + 1 > n:
            parts.append(cur)
            cur = line
        else:
            cur = f"{cur}\n{line}" if cur else line
    if cur:
        parts.append(cur)
    return parts


def chunk_sections(sections: list[Section], max_chars: int = 1200) -> list[Chunk]:
    """Greedy, order-preserving chunks. Each block is prefixed with its slide/page label."""
    chunks: list[Chunk] = []
    buf: list[str] = []
    labels: list[str] = []
    size = 0

    def flush() -> None:
        nonlocal buf, labels, size
        if buf:
            chunks.append(Chunk(len(chunks), "\n\n".join(buf), {"sources": labels}))
        buf, labels, size = [], [], 0

    for s in sections:
        for piece in _split(s.text, max_chars - 60):
            block = f"[{s.label}]\n{piece}"
            if buf and size + len(block) > max_chars:
                flush()
            buf.append(block)
            size += len(block) + 2
            if s.label not in labels:
                labels.append(s.label)
    flush()
    return chunks

from app.ai import vezilka_client
from app.core.config import get_settings


def to_pgvector(vec: list[float]) -> str:
    return "[" + ",".join(f"{x:.7g}" for x in vec) + "]"


def embed_texts(texts: list[str], batch: int = 32) -> list[list[float]]:
    out: list[list[float]] = []
    for i in range(0, len(texts), batch):
        out += vezilka_client.embed(texts[i:i + batch])
    if len(out) != len(texts):
        raise RuntimeError("Embedding count mismatch.")
    dims = {len(v) for v in out}
    expected = get_settings().embedding_dimensions
    if len(dims) != 1 or (expected and dims != {expected}):
        raise RuntimeError(f"Unexpected embedding dimensions {dims}; expected {expected}.")
    return out

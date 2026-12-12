"""Runtime access to preprocessed dataset statistics/examples (see dataset_prep.py)."""
import json
from pathlib import Path

from app.core.config import get_settings
from app.schemas.quiz import ALL_TYPES

# Used ONLY when the processed dataset stats file is absent. Recorded in quiz metadata.
FALLBACK_PROPORTIONS = {"single_choice": 0.5, "multiple_choice": 0.3, "true_false": 0.2}


def _dir() -> Path:
    return Path(get_settings().dataset_dir)


def load_stats() -> tuple[dict[str, float], str]:
    p = _dir() / "question_stats.json"
    if p.exists():
        props = json.loads(p.read_text("utf-8"))["proportions"]
        if all(t in props for t in ALL_TYPES):
            return props, "dataset"
    return FALLBACK_PROPORTIONS, "fallback"


def load_examples(per_type: int = 1) -> list[dict]:
    p = _dir() / "examples.json"
    if not p.exists():
        return []
    items = json.loads(p.read_text("utf-8"))
    out: list[dict] = []
    for t in ALL_TYPES:
        out += [e for e in items if e.get("type") == t][:per_type]
    return out

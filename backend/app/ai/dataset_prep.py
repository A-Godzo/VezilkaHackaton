"""Reproducible preprocessing of the FINKI exam-questions dataset.

Written without access to the real files: field detection is deliberately flexible
and every skipped record is counted in the report. Inspect the report after the
first run and adjust the key lists below if needed.
"""
import csv
import json
from pathlib import Path

EXCLUDE_TYPES = ("numer", "cloze", "match", "essay", "short", "ddw", "calc")
TF_TYPES = ("truefalse", "true_false", "true/false", "true-false")
Q_KEYS = ("question", "question_text", "prompt", "text", "questiontext")
OPT_KEYS = ("options", "choices", "answers_list")
ANS_KEYS = ("correct_answers", "correct_answer", "correct", "answer", "right_answer")
TYPE_KEYS = ("type", "question_type", "qtype", "format")


def load_records(path: Path) -> list[dict]:
    suf = path.suffix.lower()
    text = path.read_text("utf-8-sig")
    if suf == ".jsonl":
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    if suf == ".json":
        d = json.loads(text)
        if isinstance(d, dict):
            d = next((v for v in d.values() if isinstance(v, list)), [d])
        return d
    if suf == ".parquet":  # Hugging Face default; needs `pip install pandas pyarrow` (preprocessing only)
        import pandas as pd
        return pd.read_parquet(path).to_dict("records")
    if suf == ".csv":
        return list(csv.DictReader(text.splitlines()))
    raise ValueError(f"Unsupported dataset format: {suf}")


def _first(rec: dict, keys: tuple[str, ...]):
    for k in keys:
        if rec.get(k) not in (None, ""):
            return rec[k]
    return None


def _options(rec: dict) -> list[dict]:
    raw = _first(rec, OPT_KEYS)
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except json.JSONDecodeError:
            raw = [x.strip() for x in raw.split("|") if x.strip()]
    if isinstance(raw, dict):
        raw = list(raw.values())
    if not raw:
        raw = [rec[k] for k in sorted(rec) if k.lower().startswith("option") and rec[k] not in (None, "")]
    texts = [str(o.get("text") if isinstance(o, dict) else o).strip() for o in (raw or [])]
    return [{"id": chr(97 + i), "text": t} for i, t in enumerate(texts)]


def _correct_ids(rec: dict, options: list[dict]) -> list[str]:
    raw = _first(rec, ANS_KEYS)
    if raw is None:
        return []
    items = raw if isinstance(raw, list) else [x for x in str(raw).replace(";", ",").split(",")]
    ids = []
    for it in items:
        it = str(it).strip()
        hit = next((o["id"] for o in options if it.lower() == o["id"] or it.lower() == o["text"].lower()), None)
        if hit is None:
            return []  # unresolved: skip rather than guess
        ids.append(hit)
    return sorted(set(ids))


def _derive_true_false(ex: dict, parity: int) -> dict | None:
    correct = next(o for o in ex["options"] if o["id"] == ex["correct"][0])
    wrong = [o for o in ex["options"] if o["id"] not in ex["correct"]]
    if not wrong:
        return None
    use_true = parity % 2 == 0
    statement = f"{ex['question']} {(correct if use_true else wrong[0])['text']}"
    return {"type": "true_false", "question": statement, "derived": True,
            "options": [{"id": "true", "text": "True"}, {"id": "false", "text": "False"}],
            "correct": ["true" if use_true else "false"]}


def prepare(path: Path, out_dir: Path) -> dict:
    records = load_records(path)
    report = {"total_records": len(records), "excluded_by_type": 0, "unresolved": 0,
              "single_choice": 0, "multiple_choice": 0, "native_true_false": 0, "derived_true_false": 0}
    examples: list[dict] = []
    for rec in records:
        qtype = str(_first(rec, TYPE_KEYS) or "").lower()
        question = _first(rec, Q_KEYS)
        if any(x in qtype for x in EXCLUDE_TYPES) or not question:
            report["excluded_by_type"] += 1
            continue
        options = _options(rec)
        if any(x in qtype for x in TF_TYPES):
            examples.append({"type": "true_false", "question": str(question), "derived": False,
                             "options": [{"id": "true", "text": "True"}, {"id": "false", "text": "False"}],
                             "correct": ["true"] if str(_first(rec, ANS_KEYS)).lower() in ("true", "1", "yes") else ["false"]})
            report["native_true_false"] += 1
            continue
        correct = _correct_ids(rec, options) if len(options) >= 2 else []
        if not correct:
            report["unresolved"] += 1
            continue
        t = "single_choice" if len(correct) == 1 else "multiple_choice"
        examples.append({"type": t, "question": str(question), "options": options, "correct": correct, "derived": False})
        report[t] += 1

    if report["native_true_false"] == 0:  # derive only from supported single-choice facts
        for i, ex in enumerate([e for e in examples if e["type"] == "single_choice"]):
            d = _derive_true_false(ex, i)
            if d:
                examples.append(d)
                report["derived_true_false"] += 1

    counts = {t: sum(e["type"] == t for e in examples) for t in ("single_choice", "multiple_choice", "true_false")}
    total = sum(counts.values())
    if total == 0 or counts["single_choice"] == 0 or counts["multiple_choice"] == 0:
        raise ValueError(f"Dataset has no usable examples for every type: {report}")
    stats = {"source": "dataset", "counts": counts, "report": report,
             "proportions": {t: c / total for t, c in counts.items()},
             "note": "true_false examples are derived from single-choice records when no native ones exist."}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "question_stats.json").write_text(json.dumps(stats, indent=2, ensure_ascii=False), "utf-8")
    (out_dir / "examples.json").write_text(json.dumps(examples, indent=2, ensure_ascii=False), "utf-8")
    return stats

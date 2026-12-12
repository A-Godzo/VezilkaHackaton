import json

import pytest

from app.ai.dataset_prep import prepare

SAMPLE = [
    {"type": "multichoice", "question": "Which is a tree?", "options": ["B-tree", "Hash", "Queue"], "answer": "B-tree"},
    {"type": "multichoice", "question": "Pick sorts", "options": ["Quick", "Merge", "Stack"], "answer": "Quick,Merge"},
    {"type": "multichoice", "question": "Pick one", "options": ["x", "y"], "answer": "y"},
    {"type": "numerical", "question": "Compute 2+2", "answer": "4"},
    {"type": "essay", "question": "Discuss"},
    {"type": "multichoice", "question": "Broken", "options": ["a", "b"], "answer": "zzz"},
]


def test_prepare_filters_derives_and_is_reproducible(tmp_path):
    src = tmp_path / "d.json"; src.write_text(json.dumps(SAMPLE))
    s1 = prepare(src, tmp_path / "o1")
    s2 = prepare(src, tmp_path / "o2")
    assert s1 == s2
    r = s1["report"]
    assert (r["single_choice"], r["multiple_choice"], r["excluded_by_type"], r["unresolved"]) == (2, 1, 2, 1)
    assert r["native_true_false"] == 0 and r["derived_true_false"] == 2
    assert abs(sum(s1["proportions"].values()) - 1) < 1e-9
    ex = json.loads((tmp_path / "o1" / "examples.json").read_text())
    assert all(e["derived"] for e in ex if e["type"] == "true_false")


def test_prepare_fails_when_types_missing(tmp_path):
    src = tmp_path / "d.json"; src.write_text(json.dumps(SAMPLE[3:5]))
    with pytest.raises(ValueError):
        prepare(src, tmp_path / "o")


def test_runtime_uses_dataset_stats_when_present(tmp_path, monkeypatch):
    from app.ai import dataset
    from app.core.config import get_settings
    src = tmp_path / "d.json"; src.write_text(json.dumps(SAMPLE))
    prepare(src, tmp_path / "proc")
    monkeypatch.setenv("DATASET_DIR", str(tmp_path / "proc")); get_settings.cache_clear()
    props, source = dataset.load_stats()
    assert source == "dataset" and abs(sum(props.values()) - 1) < 1e-9
    monkeypatch.setenv("DATASET_DIR", "/nonexistent"); get_settings.cache_clear()
    assert dataset.load_stats()[1] == "fallback"

from app.services.grading_service import grade

QS = [
    {"id": "1", "correct_answers": ["a"]},
    {"id": "2", "correct_answers": ["a", "c"]},
    {"id": "3", "correct_answers": ["true"]},
    {"id": "4", "correct_answers": ["b"]},
]


def test_mixed_result():
    r = grade(QS, {"1": ["a"], "2": ["a"], "3": ["true"]})
    assert (r.correct, r.incorrect, r.unanswered, r.total) == (2, 1, 1, 4)
    assert r.percentage == 50.0


def test_multiple_requires_exact_set():
    assert grade(QS[1:2], {"2": ["c", "a"]}).correct == 1
    assert grade(QS[1:2], {"2": ["a", "b", "c"]}).correct == 0


def test_empty_submission():
    r = grade(QS, {})
    assert r.unanswered == 4 and r.correct == 0 and r.percentage == 0.0


def test_deterministic():
    s = {"1": ["a"], "3": ["false"]}
    assert grade(QS, s) == grade(QS, s)

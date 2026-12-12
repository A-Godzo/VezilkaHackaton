"""Deterministic grading. No LLM involvement, no partial credit."""
from dataclasses import dataclass


@dataclass(frozen=True)
class GradedAnswer:
    question_id: str
    selected: list[str]
    is_correct: bool
    answered: bool


@dataclass(frozen=True)
class GradeResult:
    answers: list[GradedAnswer]
    correct: int
    incorrect: int
    unanswered: int
    total: int
    percentage: float


def grade(questions: list[dict], submitted: dict[str, list[str]]) -> GradeResult:
    """questions: [{'id', 'correct_answers'}]; submitted: {question_id: [option ids]}.
    Single/true-false/multiple are all exact-set comparisons."""
    graded: list[GradedAnswer] = []
    for q in questions:
        selected = list(submitted.get(q["id"]) or [])
        answered = len(selected) > 0
        ok = answered and set(selected) == set(q["correct_answers"])
        graded.append(GradedAnswer(q["id"], selected, ok, answered))
    total = len(questions)
    correct = sum(a.is_correct for a in graded)
    unanswered = sum(not a.answered for a in graded)
    pct = round(correct / total * 100, 2) if total else 0.0
    return GradeResult(graded, correct, total - correct - unanswered, unanswered, total, pct)

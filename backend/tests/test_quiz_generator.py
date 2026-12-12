import json

import pytest

from app.ai.quiz_generator import build_context, generate_quiz, parse_json
from app.core.exceptions import ProcessingError
from app.document_processing.types import Section
from tests.conftest import make_question

SECS = [Section("Slide 1", "text " * 50)]
DIST = {"single_choice": 2, "multiple_choice": 1, "true_false": 1}


def good(dist=DIST):
    qs = [make_question(t, i * 10 + j) for i, (t, n) in enumerate(dist.items()) for j in range(n)]
    return json.dumps({"questions": qs})


def test_valid_first_try(ai):
    ai.quiz_outputs = [good()]
    quiz, tries = generate_quiz(SECS, "hard", DIST, [])
    assert tries == 1 and len(quiz.questions) == 4 and all(q.difficulty == "hard" for q in quiz.questions)


def test_repairs_after_invalid_output(ai):
    ai.quiz_outputs = ["not json at all", "```json\n" + good() + "\n```"]
    _, tries = generate_quiz(SECS, "easy", DIST, [])
    assert tries == 2
    assert "invalid" in ai.calls[1][-1]["content"]


def test_wrong_counts_rejected_then_fail(ai):
    ai.quiz_outputs = [good({"single_choice": 4, "multiple_choice": 0, "true_false": 0})] * 3
    with pytest.raises(ProcessingError):
        generate_quiz(SECS, "easy", DIST, [])


def test_gateway_down_fails_cleanly(ai):
    ai.fail_chat = True
    with pytest.raises(ProcessingError):
        generate_quiz(SECS, "easy", DIST, [])


def test_true_false_normalised(ai):
    q = make_question("true_false", 1) | {"correct_answers": ["True"], "options": [{"id": "T", "text": "x"}, {"id": "F", "text": "y"}]}
    d = {"single_choice": 0, "multiple_choice": 0, "true_false": 1}
    ai.quiz_outputs = [json.dumps({"questions": [q]})]
    quiz, _ = generate_quiz(SECS, "easy", d, [])
    assert quiz.questions[0].correct_answers == ["true"]


def test_parse_json_strips_think_and_fences():
    assert parse_json('<think>hmm</think>```json\n{"a":1}\n```') == {"a": 1}


def test_context_is_bounded_but_covers_all_sections():
    secs = [Section(f"Slide {i}", "x" * 5000) for i in range(20)]
    ctx = build_context(secs, max_chars=24000)
    assert len(ctx) < 25500 and "[Slide 19]" in ctx

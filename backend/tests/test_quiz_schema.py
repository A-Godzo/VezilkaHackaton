import pytest
from pydantic import ValidationError
from app.schemas.quiz import GeneratedQuestion, GeneratedQuiz, validate_quiz


def q(t, **kw):
    base = dict(question_text="What is the capital?", question_type=t, difficulty="easy",
                explanation="Because the slides say so.")
    if t == "single_choice":
        base |= dict(options=[{"id": i, "text": i} for i in "abc"], correct_answers=["a"])
    elif t == "multiple_choice":
        base |= dict(options=[{"id": i, "text": i} for i in "abcd"], correct_answers=["a", "b"])
    else:
        base |= dict(options=[{"id": "true", "text": "True"}, {"id": "false", "text": "False"}],
                     correct_answers=["true"])
    return GeneratedQuestion(**(base | kw))


def test_invalid_single_with_two_answers():
    with pytest.raises(ValidationError):
        q("single_choice", correct_answers=["a", "b"])


def test_unknown_answer_id():
    with pytest.raises(ValidationError):
        q("true_false", correct_answers=["maybe"])


def test_validate_counts_and_duplicates():
    qs = [q("single_choice", question_text="Question one?"),
          q("multiple_choice", question_text="Question two?"),
          q("true_false", question_text="Question three?")]
    req = {"single_choice": 1, "multiple_choice": 1, "true_false": 1}
    validate_quiz(GeneratedQuiz(questions=qs), req)
    with pytest.raises(ValueError):
        validate_quiz(GeneratedQuiz(questions=qs[:2]), req)
    dup = [qs[0], qs[1], q("true_false", question_text="Question two?")]
    with pytest.raises(ValueError):
        validate_quiz(GeneratedQuiz(questions=dup), req)

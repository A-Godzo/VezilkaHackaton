"""Strict schema + semantic validation for LLM-generated quizzes."""
from collections import Counter
from typing import Literal

from pydantic import BaseModel, Field, model_validator

QuestionType = Literal["single_choice", "multiple_choice", "true_false"]
ALL_TYPES: tuple[str, ...] = ("single_choice", "multiple_choice", "true_false")


class Option(BaseModel):
    id: str = Field(min_length=1)
    text: str = Field(min_length=1)


class GeneratedQuestion(BaseModel):
    question_text: str = Field(min_length=5)
    question_type: QuestionType
    difficulty: Literal["easy", "medium", "hard"]
    options: list[Option]
    correct_answers: list[str]
    explanation: str = Field(min_length=10)
    source_reference: str | None = None

    @model_validator(mode="after")
    def _check(self):
        ids = [o.id for o in self.options]
        if len(set(ids)) != len(ids):
            raise ValueError("Duplicate option ids.")
        if not self.correct_answers or len(set(self.correct_answers)) != len(self.correct_answers):
            raise ValueError("Correct answers must be non-empty and unique.")
        if not set(self.correct_answers) <= set(ids):
            raise ValueError("A correct answer id does not match any option.")
        t = self.question_type
        if t == "single_choice":
            if len(self.options) < 3 or len(self.correct_answers) != 1:
                raise ValueError("Single-choice needs 3+ options and exactly one answer.")
        elif t == "multiple_choice":
            if len(self.options) < 4 or len(self.correct_answers) < 2:
                raise ValueError("Multiple-choice needs 4+ options and 2+ answers.")
        else:
            if set(ids) != {"true", "false"} or len(self.correct_answers) != 1:
                raise ValueError("True/false needs options 'true' and 'false' and one answer.")
        return self


class GeneratedQuiz(BaseModel):
    questions: list[GeneratedQuestion]


def validate_quiz(quiz: GeneratedQuiz, required: dict[str, int]) -> None:
    """Raise ValueError unless count and per-type counts match exactly,
    and no question text is duplicated."""
    total = sum(required.values())
    if len(quiz.questions) != total:
        raise ValueError(f"Expected {total} questions, got {len(quiz.questions)}.")
    got = Counter(q.question_type for q in quiz.questions)
    for t in ALL_TYPES:
        if got.get(t, 0) != required.get(t, 0):
            raise ValueError(f"Expected {required.get(t, 0)} {t}, got {got.get(t, 0)}.")
    texts = [q.question_text.strip().lower() for q in quiz.questions]
    if len(set(texts)) != len(texts):
        raise ValueError("Duplicate questions.")

import json
import logging
import re

from pydantic import ValidationError

from app.ai import vezilka_client
from app.ai.prompts.quiz import build_messages
from app.core.config import get_settings
from app.core.exceptions import ProcessingError
from app.document_processing.types import Section
from app.schemas.quiz import GeneratedQuiz, validate_quiz

log = logging.getLogger("app.quiz")
MAX_TRIES = 3


def build_context(sections: list[Section], max_chars: int = 24000) -> str:
    blocks = [f"[{s.label}]\n{s.text}" for s in sections]
    if sum(len(b) + 2 for b in blocks) <= max_chars:
        return "\n\n".join(blocks)
    cap = max(200, max_chars // len(blocks))  # spread budget evenly across the whole document
    return "\n\n".join(b[:cap] for b in blocks)


def parse_json(text: str) -> dict:
    t = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    a, b = t.find("{"), t.rfind("}")
    if a < 0 or b <= a:
        raise ValueError("No JSON object found in the response.")
    return json.loads(t[a:b + 1])


def normalize(data: dict, difficulty: str) -> dict:
    """Lossless cleanup of cosmetic model quirks before strict validation."""
    for q in data.get("questions", []):
        if not isinstance(q, dict):
            continue
        q["difficulty"] = difficulty
        for o in q.get("options") or []:
            if isinstance(o, dict) and "id" in o:
                o["id"] = str(o["id"]).strip().lower()
        q["correct_answers"] = [str(a).strip().lower() for a in (q.get("correct_answers") or [])]
        if q.get("question_type") == "true_false":
            q["options"] = [{"id": "true", "text": "True"}, {"id": "false", "text": "False"}]
    return data


def generate_quiz(sections: list[Section], difficulty: str, distribution: dict[str, int],
                  examples: list[dict]) -> tuple[GeneratedQuiz, int]:
    messages = build_messages(build_context(sections), difficulty, distribution, examples)
    json_mode = get_settings().vezilka_json_mode
    last = "unknown error"
    for attempt in range(1, MAX_TRIES + 1):
        try:
            raw = vezilka_client.chat(messages, json_mode=json_mode)
        except Exception as e:
            log.warning("Quiz LLM call failed: %s", type(e).__name__)
            last = "The AI service could not be reached."
            continue
        try:
            quiz = GeneratedQuiz.model_validate(normalize(parse_json(raw), difficulty))
            validate_quiz(quiz, distribution)
            return quiz, attempt
        except (ValueError, ValidationError) as e:
            last = str(e)[:400]
            messages = messages + [
                {"role": "assistant", "content": raw[:6000]},
                {"role": "user", "content": f"That output was invalid: {last}\nReturn the complete corrected JSON object only. "
                                            f"Required counts: {distribution}."}]
    raise ProcessingError(f"We couldn't generate a valid quiz from this material ({last}). Please retry.")

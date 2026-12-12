from app.ai import vezilka_client
from app.ai.prompts.chat import build_messages

MAX_CONTEXT_CHARS = 7000


def format_quiz(questions: list[dict]) -> str:
    out = []
    for q in questions:
        opts = "; ".join(f"{o['id']}) {o['text']}" for o in q["options"])
        out.append(f"Q{q['position']} [{q['question_type']}] {q['question_text']}\nOptions: {opts}\n"
                   f"Correct: {', '.join(q['correct_answers'])}\nExplanation: {q['explanation']}")
    return "\n\n".join(out)[:MAX_CONTEXT_CHARS]


def format_attempt(a: dict) -> str:
    lines = [f"Attempt #{a['attempt_number']}: {a['correct_count']}/{a['correct_count'] + a['incorrect_count'] + a['unanswered_count']} correct ({a['percentage']}%)"]
    for q in a["questions"]:
        status = "unanswered" if not q["selected_answers"] else ("correct" if q["is_correct"] else "incorrect")
        lines.append(f"Q{q['position']}: chose {q['selected_answers'] or 'nothing'} ({status}); correct is {q['correct_answers']}")
    return "\n".join(lines)


def answer(question: str, chunks: list[dict], questions: list[dict], attempt: dict | None, history: list[dict]) -> str:
    msgs = build_messages(question, chunks, format_quiz(questions), format_attempt(attempt) if attempt else None, history)
    reply = vezilka_client.chat(msgs).strip()
    if not reply:
        raise RuntimeError("Empty reply from model.")
    return reply

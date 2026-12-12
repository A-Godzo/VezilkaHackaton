from app.db import Db
from app.services.common import own, page

PUBLIC_Q = ("id", "position", "question_text", "question_type", "options")  # no answers before submission


def _quiz_row(q: dict) -> dict:
    return {k: q[k] for k in ("id", "presentation_id", "title", "difficulty", "question_count", "generation_status", "created_at")}


def list_quizzes(db: Db, user_id: str, limit: int, offset: int) -> dict:
    rows = db.select("quizzes", eq={"user_id": user_id}, order="created_at", desc=True, limit=limit, offset=offset)
    return page([_quiz_row(r) for r in rows], db.count("quizzes", eq={"user_id": user_id}), limit, offset)


def get_quiz(db: Db, user_id: str, quiz_id: str) -> dict:
    q = own(db, "quizzes", quiz_id, user_id)
    qs = db.select("questions", eq={"quiz_id": quiz_id}, order="position")
    out = _quiz_row(q)
    out["questions"] = [{k: x[k] for k in PUBLIC_Q} for x in qs]
    return out

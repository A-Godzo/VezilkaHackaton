from app.core.exceptions import Conflict, NotFound, ValidationFailed
from app.db import Db
from app.services.common import now_iso, own
from app.services.grading_service import grade


def _completed_numbered(db: Db, quiz_id: str, user_id: str) -> list[dict]:
    rows = [a for a in db.select("quiz_attempts", eq={"quiz_id": quiz_id, "user_id": user_id}) if a["completed_at"]]
    rows.sort(key=lambda a: a["completed_at"])
    for i, a in enumerate(rows, start=1):
        a["attempt_number"] = i
    return rows


def _summary(a: dict, number: int | None = None) -> dict:
    return {"id": a["id"], "quiz_id": a["quiz_id"], "status": "completed" if a["completed_at"] else "in_progress",
            "attempt_number": number, "score": a["score"], "percentage": a["percentage"],
            "correct_count": a["correct_count"], "incorrect_count": a["incorrect_count"],
            "unanswered_count": a["unanswered_count"], "started_at": a["started_at"], "completed_at": a["completed_at"]}


def start_attempt(db: Db, user_id: str, quiz_id: str) -> dict:
    quiz = own(db, "quizzes", quiz_id, user_id)
    if quiz["generation_status"] != "ready":
        raise Conflict("This quiz isn't ready yet.")
    open_ = db.select("quiz_attempts", eq={"quiz_id": quiz_id, "user_id": user_id, "completed_at": None}, limit=1)
    if open_:  # resume instead of creating duplicates on refresh
        return _summary(open_[0])
    a = db.insert("quiz_attempts", {"quiz_id": quiz_id, "user_id": user_id, "started_at": now_iso()})[0]
    return _summary(a)


def list_attempts(db: Db, user_id: str, quiz_id: str) -> list[dict]:
    own(db, "quizzes", quiz_id, user_id)
    rows = _completed_numbered(db, quiz_id, user_id)
    return [_summary(a, a["attempt_number"]) for a in reversed(rows)]


def get_attempt(db: Db, user_id: str, attempt_id: str) -> dict:
    a = own(db, "quiz_attempts", attempt_id, user_id)
    if not a["completed_at"]:
        return _summary(a)  # nothing revealed until submission
    number = next(x["attempt_number"] for x in _completed_numbered(db, a["quiz_id"], user_id) if x["id"] == attempt_id)
    out = _summary(a, number)
    answers = {r["question_id"]: r for r in db.select("attempt_answers", eq={"attempt_id": attempt_id})}
    out["questions"] = []
    for q in db.select("questions", eq={"quiz_id": a["quiz_id"]}, order="position"):
        r = answers.get(q["id"], {"selected_answers": [], "is_correct": False})
        out["questions"].append({k: q[k] for k in ("id", "position", "question_text", "question_type", "options",
                                                    "correct_answers", "explanation", "source_reference")}
                                | {"selected_answers": r["selected_answers"], "is_correct": r["is_correct"]})
    return out


def submit_attempt(db: Db, user_id: str, attempt_id: str, answers: dict[str, list[str]]) -> dict:
    a = own(db, "quiz_attempts", attempt_id, user_id)
    if a["completed_at"]:
        raise Conflict("This attempt has already been submitted.")
    questions = db.select("questions", eq={"quiz_id": a["quiz_id"]}, order="position")
    by_id = {q["id"]: q for q in questions}
    for qid, sel in answers.items():
        q = by_id.get(qid)
        if q is None:
            raise ValidationFailed("Answer refers to an unknown question.")
        if not set(sel) <= {o["id"] for o in q["options"]} or len(set(sel)) != len(sel):
            raise ValidationFailed("Answer contains an invalid option.")
        if q["question_type"] != "multiple_choice" and len(sel) > 1:
            raise ValidationFailed("Only one answer is allowed for this question.")
    res = grade(questions, answers)
    db.insert("attempt_answers", [{"attempt_id": attempt_id, "question_id": g.question_id,
                                   "selected_answers": g.selected, "is_correct": g.is_correct} for g in res.answers])
    db.update("quiz_attempts", {"score": res.correct, "percentage": res.percentage, "correct_count": res.correct,
                                "incorrect_count": res.incorrect, "unanswered_count": res.unanswered,
                                "completed_at": now_iso()}, eq={"id": attempt_id})
    return get_attempt(db, user_id, attempt_id)

from app.db import Db
from app.services import presentation_service


def dashboard(db: Db, user_id: str) -> dict:
    recent = presentation_service.list_presentations(db, user_id, 5, 0)["items"]
    attempts = [a for a in db.select("quiz_attempts", eq={"user_id": user_id}, order="started_at", desc=True, limit=30) if a["completed_at"]][:5]
    titles = {q["id"]: q["title"] for q in db.select("quizzes", in_={"id": list({a["quiz_id"] for a in attempts})})}
    return {
        "totals": {"presentations": db.count("presentations", eq={"user_id": user_id}),
                   "quizzes": db.count("quizzes", eq={"user_id": user_id, "generation_status": "ready"}),
                   "attempts": len([1 for a in db.select("quiz_attempts", eq={"user_id": user_id}, columns="id,completed_at") if a["completed_at"]])},
        "recent_presentations": recent,
        "recent_attempts": [{"id": a["id"], "quiz_id": a["quiz_id"], "quiz_title": titles.get(a["quiz_id"], ""),
                             "percentage": a["percentage"], "completed_at": a["completed_at"]} for a in attempts],
    }

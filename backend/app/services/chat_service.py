import logging
from datetime import datetime, timedelta, timezone

from app.ai import chat_generator
from app.ai.embeddings import embed_texts, to_pgvector
from app.core.exceptions import NotFound, UpstreamError
from app.db import Db
from app.services import attempt_service
from app.services.common import own

log = logging.getLogger("app.chat")
HISTORY_LIMIT = 10


def _chat(db: Db, quiz_id: str, user_id: str) -> dict:
    rows = db.select("quiz_chats", eq={"quiz_id": quiz_id}, limit=1)
    return rows[0] if rows else db.insert("quiz_chats", {"quiz_id": quiz_id, "user_id": user_id})[0]


def get_chat(db: Db, user_id: str, quiz_id: str) -> dict:
    own(db, "quizzes", quiz_id, user_id)
    chat = _chat(db, quiz_id, user_id)
    msgs = db.select("chat_messages", eq={"chat_id": chat["id"]}, order="created_at", limit=500)
    return {"id": chat["id"], "quiz_id": quiz_id, "messages": [_msg(m) for m in msgs]}


def _msg(m: dict) -> dict:
    return {k: m[k] for k in ("id", "role", "content", "attempt_id", "created_at")}


def post_message(db: Db, user_id: str, quiz_id: str, content: str, attempt_id: str | None = None) -> dict:
    quiz = own(db, "quizzes", quiz_id, user_id)
    presentation_id = quiz["presentation_id"]  # retrieval is scoped to exactly this presentation
    chat = _chat(db, quiz_id, user_id)

    attempt = None
    if attempt_id:
        a = own(db, "quiz_attempts", attempt_id, user_id)
        if a["quiz_id"] != quiz_id or not a["completed_at"]:
            raise NotFound("Not found.")
        attempt = attempt_service.get_attempt(db, user_id, attempt_id)

    history = db.select("chat_messages", eq={"chat_id": chat["id"]}, order="created_at", desc=True, limit=HISTORY_LIMIT)[::-1]
    questions = db.select("questions", eq={"quiz_id": quiz_id}, order="position")
    try:
        qvec = embed_texts([content])[0]
        chunks = db.rpc("match_document_chunks", {"p_presentation_id": presentation_id,
                                                  "query_embedding": to_pgvector(qvec), "match_count": 5})
        reply = chat_generator.answer(content, chunks, questions, attempt, history)
    except Exception as e:
        log.warning("Chat generation failed: %s", type(e).__name__)
        raise UpstreamError("The tutor is unavailable right now. Your message wasn't sent, so you can try again.") from e

    t = datetime.now(timezone.utc)
    rows = db.insert("chat_messages", [
        {"chat_id": chat["id"], "role": "user", "content": content, "attempt_id": attempt_id, "created_at": t.isoformat()},
        {"chat_id": chat["id"], "role": "assistant", "content": reply, "attempt_id": attempt_id,
         "created_at": (t + timedelta(milliseconds=1)).isoformat()}])
    return {"user_message": _msg(rows[0]), "assistant_message": _msg(rows[1])}

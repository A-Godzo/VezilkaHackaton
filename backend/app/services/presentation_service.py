import logging
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import PurePath

from app.ai import dataset
from app.ai.embeddings import embed_texts, to_pgvector
from app.ai.quiz_generator import generate_quiz
from app.core.config import get_settings
from app.core.exceptions import AppError, Conflict, ValidationFailed
from app.db import Db, Storage
from app.document_processing.chunker import chunk_sections
from app.document_processing.processor import CONTENT_TYPES, extract_sections, validate_upload
from app.schemas.quiz import validate_quiz
from app.services.common import now_iso, own, page
from app.services.distribution import calculate_distribution

log = logging.getLogger("app.pipeline")
IN_PROGRESS = ("uploaded", "extracting", "embedding", "generating", "validating")
STALE_AFTER = timedelta(minutes=10)  # background tasks die with the process; don't leave rows "in progress" forever
PUBLIC_COLS = ("id", "filename", "file_type", "file_size", "processing_status", "processing_error", "created_at")


def _public(p: dict, quiz: dict | None) -> dict:
    out = {k: p[k] for k in PUBLIC_COLS}
    out["quiz"] = None if not quiz else {k: quiz[k] for k in ("id", "title", "difficulty", "question_count", "generation_status")}
    return out


def _expire_stale(db: Db, rows: list[dict]) -> list[dict]:
    """Mark in-progress presentations that haven't moved for STALE_AFTER as failed so the user can retry."""
    now = datetime.now(timezone.utc)
    for r in rows:
        ts = r.get("updated_at")
        if r["processing_status"] not in IN_PROGRESS or not ts:
            continue
        if now - datetime.fromisoformat(ts.replace("Z", "+00:00")) > STALE_AFTER:
            msg = "Processing was interrupted. Please retry."
            db.update("presentations", {"processing_status": "failed", "processing_error": msg}, eq={"id": r["id"]})
            db.update("quizzes", {"generation_status": "failed"}, eq={"presentation_id": r["id"]})
            r["processing_status"], r["processing_error"] = "failed", msg
    return rows


def create_presentation(db: Db, storage: Storage, user_id: str, filename: str, data: bytes,
                        difficulty: str, question_count: int) -> dict:
    s = get_settings()
    file_type = validate_upload(filename, data)
    if difficulty not in ("easy", "medium", "hard"):
        raise ValidationFailed("Difficulty must be easy, medium or hard.")
    if not s.min_questions <= question_count <= s.max_questions:
        raise ValidationFailed(f"Question count must be between {s.min_questions} and {s.max_questions}.")
    pid = str(uuid.uuid4())
    path = f"{user_id}/{pid}.{file_type}"
    storage.upload(path, data, CONTENT_TYPES[file_type])
    try:
        p = db.insert("presentations", {"id": pid, "user_id": user_id, "filename": PurePath(filename).name[:200],
                                        "storage_path": path, "file_type": file_type, "file_size": len(data),
                                        "processing_status": "uploaded"})[0]
        q = db.insert("quizzes", {"presentation_id": pid, "user_id": user_id, "title": PurePath(filename).stem[:200],
                                  "difficulty": difficulty, "question_count": question_count,
                                  "generation_status": "pending", "generation_metadata": {}})[0]
    except Exception:
        storage.remove([path])
        raise
    return _public(p, q)


def _set(db: Db, pid: str, status: str, error: str | None = None) -> None:
    db.update("presentations", {"processing_status": status, "processing_error": error, "updated_at": now_iso()}, eq={"id": pid})


def run_pipeline(db: Db, storage: Storage, presentation_id: str) -> None:
    """extract -> embed -> generate -> validate -> store. Safe to re-run: it clears prior
    chunks/questions first and the unique quiz-per-presentation row is reused."""
    try:
        pres = db.select("presentations", eq={"id": presentation_id}, limit=1)[0]
        quiz = db.select("quizzes", eq={"presentation_id": presentation_id}, limit=1)[0]
        db.delete("questions", eq={"quiz_id": quiz["id"]})
        db.delete("document_chunks", eq={"presentation_id": presentation_id})
        db.update("quizzes", {"generation_status": "pending"}, eq={"id": quiz["id"]})

        _set(db, presentation_id, "extracting")
        sections = extract_sections(storage.download(pres["storage_path"]), pres["file_type"])
        db.update("presentations", {"extracted_text": "\n\n".join(f"[{s.label}]\n{s.text}" for s in sections)}, eq={"id": presentation_id})

        _set(db, presentation_id, "embedding")
        chunks = chunk_sections(sections)
        vecs = embed_texts([c.content for c in chunks])
        rows = [{"presentation_id": presentation_id, "chunk_index": c.index, "content": c.content,
                 "embedding": to_pgvector(v), "metadata": c.metadata} for c, v in zip(chunks, vecs)]
        for i in range(0, len(rows), 50):
            db.insert("document_chunks", rows[i:i + 50])

        _set(db, presentation_id, "generating")
        proportions, source = dataset.load_stats()
        dist = calculate_distribution(quiz["question_count"], proportions)
        generated, tries = generate_quiz(sections, quiz["difficulty"], dist, dataset.load_examples())

        _set(db, presentation_id, "validating")
        validate_quiz(generated, dist)  # final gate before anything is stored
        db.insert("questions", [{"quiz_id": quiz["id"], "position": i, "question_text": q.question_text,
                                 "question_type": q.question_type, "difficulty": q.difficulty,
                                 "options": [o.model_dump() for o in q.options], "correct_answers": q.correct_answers,
                                 "explanation": q.explanation, "source_reference": q.source_reference}
                                for i, q in enumerate(generated.questions, start=1)])
        db.update("quizzes", {"generation_status": "ready", "generation_metadata": {
            "distribution": dist, "proportions_source": source, "generation_attempts": tries,
            "chat_model": get_settings().vezilka_chat_model}}, eq={"id": quiz["id"]})
        _set(db, presentation_id, "ready")
    except Exception as e:
        msg = e.message if isinstance(e, AppError) else "Something went wrong while processing this file. Please retry."
        if not isinstance(e, AppError):
            log.exception("Pipeline failed for %s", presentation_id)
        try:  # never leave a half-built quiz marked ready
            q = db.select("quizzes", eq={"presentation_id": presentation_id}, limit=1)
            if q:
                db.delete("questions", eq={"quiz_id": q[0]["id"]})
                db.update("quizzes", {"generation_status": "failed"}, eq={"id": q[0]["id"]})
            _set(db, presentation_id, "failed", msg)
        except Exception:
            log.exception("Could not record failure for %s", presentation_id)


def list_presentations(db: Db, user_id: str, limit: int, offset: int) -> dict:
    rows = _expire_stale(db, db.select("presentations", eq={"user_id": user_id}, order="created_at", desc=True, limit=limit, offset=offset))
    quizzes = {q["presentation_id"]: q for q in db.select("quizzes", in_={"presentation_id": [r["id"] for r in rows]})}
    return page([_public(r, quizzes.get(r["id"])) for r in rows], db.count("presentations", eq={"user_id": user_id}), limit, offset)


def get_presentation(db: Db, user_id: str, pid: str) -> dict:
    p = _expire_stale(db, [own(db, "presentations", pid, user_id)])[0]
    q = db.select("quizzes", eq={"presentation_id": pid}, limit=1)
    return _public(p, q[0] if q else None)


def file_url(db: Db, storage: Storage, user_id: str, pid: str) -> dict:
    return {"url": storage.signed_url(own(db, "presentations", pid, user_id)["storage_path"])}


def delete_presentation(db: Db, storage: Storage, user_id: str, pid: str) -> None:
    p = own(db, "presentations", pid, user_id)
    db.delete("presentations", eq={"id": pid})  # cascades to quiz, questions, attempts, chat, chunks
    storage.remove([p["storage_path"]])


def retry_generation(db: Db, user_id: str, quiz_id: str) -> dict:
    quiz = own(db, "quizzes", quiz_id, user_id)
    pres = _expire_stale(db, [own(db, "presentations", quiz["presentation_id"], user_id)])[0]
    if pres["processing_status"] in IN_PROGRESS:
        raise Conflict("This quiz is already being generated.")
    if pres["processing_status"] == "ready":
        raise Conflict("This quiz is already generated.")
    return pres

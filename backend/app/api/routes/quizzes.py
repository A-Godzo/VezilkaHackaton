from fastapi import APIRouter, BackgroundTasks, Depends, Query

from app.api.dependencies import current_user
from app.core.rate_limit import ai_limit
from app.core.security import AuthUser
from app.db import Db, Storage, get_db, get_storage
from app.services import attempt_service, presentation_service, quiz_service

router = APIRouter(prefix="/quizzes", tags=["quizzes"])


@router.get("")
def list_quizzes(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0),
                 user: AuthUser = Depends(current_user), db: Db = Depends(get_db)):
    return quiz_service.list_quizzes(db, user.id, limit, offset)


@router.get("/{quiz_id}")
def get_quiz(quiz_id: str, user: AuthUser = Depends(current_user), db: Db = Depends(get_db)):
    return quiz_service.get_quiz(db, user.id, quiz_id)


@router.post("/{quiz_id}/generate", status_code=202)
def generate(quiz_id: str, background: BackgroundTasks, user: AuthUser = Depends(current_user),
             db: Db = Depends(get_db), storage: Storage = Depends(get_storage), _: None = Depends(ai_limit)):
    pres = presentation_service.retry_generation(db, user.id, quiz_id)
    db.update("presentations", {"processing_status": "uploaded", "processing_error": None}, eq={"id": pres["id"]})
    background.add_task(presentation_service.run_pipeline, db, storage, pres["id"])
    return presentation_service.get_presentation(db, user.id, pres["id"])


@router.post("/{quiz_id}/attempts", status_code=201)
def start_attempt(quiz_id: str, user: AuthUser = Depends(current_user), db: Db = Depends(get_db)):
    return attempt_service.start_attempt(db, user.id, quiz_id)


@router.get("/{quiz_id}/attempts")
def list_attempts(quiz_id: str, user: AuthUser = Depends(current_user), db: Db = Depends(get_db)):
    return {"items": attempt_service.list_attempts(db, user.id, quiz_id)}

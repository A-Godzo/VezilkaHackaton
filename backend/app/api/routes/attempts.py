from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.api.dependencies import current_user
from app.core.security import AuthUser
from app.db import Db, get_db
from app.services import attempt_service

router = APIRouter(prefix="/attempts", tags=["attempts"])


class SubmitRequest(BaseModel):
    answers: dict[str, list[str]] = {}


@router.get("/{attempt_id}")
def get_attempt(attempt_id: str, user: AuthUser = Depends(current_user), db: Db = Depends(get_db)):
    return attempt_service.get_attempt(db, user.id, attempt_id)


@router.post("/{attempt_id}/submit")
def submit(attempt_id: str, body: SubmitRequest, user: AuthUser = Depends(current_user), db: Db = Depends(get_db)):
    return attempt_service.submit_attempt(db, user.id, attempt_id, body.answers)

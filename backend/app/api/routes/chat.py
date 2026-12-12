from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.api.dependencies import current_user
from app.core.rate_limit import ai_limit
from app.core.security import AuthUser
from app.db import Db, get_db
from app.services import chat_service

router = APIRouter(prefix="/quizzes", tags=["chat"])


class ChatRequest(BaseModel):
    content: str = Field(min_length=1, max_length=4000)
    attempt_id: str | None = None


@router.get("/{quiz_id}/chat")
def get_chat(quiz_id: str, user: AuthUser = Depends(current_user), db: Db = Depends(get_db)):
    return chat_service.get_chat(db, user.id, quiz_id)


@router.post("/{quiz_id}/chat/messages", status_code=201)
def send(quiz_id: str, body: ChatRequest, user: AuthUser = Depends(current_user), db: Db = Depends(get_db),
         _: None = Depends(ai_limit)):
    return chat_service.post_message(db, user.id, quiz_id, body.content.strip(), body.attempt_id)

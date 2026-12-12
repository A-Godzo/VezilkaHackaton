from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, Query, UploadFile
from fastapi.concurrency import run_in_threadpool

from app.api.dependencies import current_user
from app.core.config import get_settings
from app.core.exceptions import ValidationFailed
from app.core.rate_limit import ai_limit
from app.core.security import AuthUser
from app.db import Db, Storage, get_db, get_storage
from app.services import presentation_service as svc

router = APIRouter(prefix="/presentations", tags=["presentations"])


@router.post("", status_code=202)
async def upload(background: BackgroundTasks, file: UploadFile = File(...), difficulty: str = Form("medium"),
                 question_count: int = Form(10), user: AuthUser = Depends(current_user),
                 db: Db = Depends(get_db), storage: Storage = Depends(get_storage), _: None = Depends(ai_limit)):
    limit = get_settings().max_upload_bytes
    data = await file.read(limit + 1)
    pres = await run_in_threadpool(svc.create_presentation, db, storage, user.id, file.filename or "", data, difficulty, question_count)
    background.add_task(svc.run_pipeline, db, storage, pres["id"])
    return pres


@router.get("")
def list_all(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0),
             user: AuthUser = Depends(current_user), db: Db = Depends(get_db)):
    return svc.list_presentations(db, user.id, limit, offset)


@router.get("/{pid}")
def get_one(pid: str, user: AuthUser = Depends(current_user), db: Db = Depends(get_db)):
    return svc.get_presentation(db, user.id, pid)


@router.get("/{pid}/file")
def file(pid: str, user: AuthUser = Depends(current_user), db: Db = Depends(get_db), storage: Storage = Depends(get_storage)):
    return svc.file_url(db, storage, user.id, pid)


@router.delete("/{pid}", status_code=204)
def delete(pid: str, user: AuthUser = Depends(current_user), db: Db = Depends(get_db), storage: Storage = Depends(get_storage)):
    svc.delete_presentation(db, storage, user.id, pid)

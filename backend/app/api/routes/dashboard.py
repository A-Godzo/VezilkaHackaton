from fastapi import APIRouter, Depends, Query

from app.api.dependencies import current_user
from app.core.security import AuthUser
from app.db import Db, get_db
from app.services import dashboard_service, presentation_service

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard")
def dashboard(user: AuthUser = Depends(current_user), db: Db = Depends(get_db)):
    return dashboard_service.dashboard(db, user.id)


@router.get("/library")
def library(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0),
            user: AuthUser = Depends(current_user), db: Db = Depends(get_db)):
    return presentation_service.list_presentations(db, user.id, limit, offset)

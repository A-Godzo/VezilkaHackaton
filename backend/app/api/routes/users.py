from fastapi import APIRouter, Depends

from app.api.dependencies import current_user
from app.core.security import AuthUser
from app.db import Db, Storage, get_db, get_storage

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me")
def me(user: AuthUser = Depends(current_user)) -> dict:
    return {"id": user.id, "email": user.email}


@router.delete("/me", status_code=204)
def delete_me(user: AuthUser = Depends(current_user), db: Db = Depends(get_db), storage: Storage = Depends(get_storage)):
    paths = [p["storage_path"] for p in db.select("presentations", eq={"user_id": user.id})]
    storage.remove(paths)
    db.delete_auth_user(user.id)  # FK cascades remove all application rows

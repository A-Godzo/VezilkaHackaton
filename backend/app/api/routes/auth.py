from fastapi import APIRouter, Depends

from app.api.dependencies import current_user
from app.core.security import AuthUser

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/verify")
def verify(user: AuthUser = Depends(current_user)) -> dict:
    return {"valid": True, "user_id": user.id}

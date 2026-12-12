from fastapi import Header

from app.core.exceptions import Unauthorized
from app.core.security import AuthUser, verify_access_token


async def current_user(authorization: str | None = Header(default=None)) -> AuthUser:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise Unauthorized("Missing access token.")
    return await verify_access_token(authorization.split(" ", 1)[1])

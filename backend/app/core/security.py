"""Token verification. Asks Supabase Auth to validate the access token, which
works with both legacy and asymmetric JWT signing keys."""
from dataclasses import dataclass

import httpx

from app.core.config import get_settings
from app.core.exceptions import Unauthorized


@dataclass(frozen=True)
class AuthUser:
    id: str
    email: str | None


async def verify_access_token(token: str) -> AuthUser:
    s = get_settings()
    if not s.supabase_url:
        raise Unauthorized("Authentication is not configured.")
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(
            f"{s.supabase_url}/auth/v1/user",
            headers={"Authorization": f"Bearer {token}", "apikey": s.supabase_anon_key},
        )
    if r.status_code != 200:
        raise Unauthorized("Your session has expired. Please sign in again.")
    data = r.json()
    return AuthUser(id=data["id"], email=data.get("email"))

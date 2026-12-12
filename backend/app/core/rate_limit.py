import time
from collections import defaultdict, deque

from fastapi import Depends

from app.api.dependencies import current_user
from app.core.config import get_settings
from app.core.exceptions import TooManyRequests
from app.core.security import AuthUser

_hits: dict[str, deque] = defaultdict(deque)


def check(user_id: str, limit: int, window: float = 60.0) -> None:
    now = time.monotonic()
    q = _hits[user_id]
    while q and now - q[0] > window:
        q.popleft()
    if len(q) >= limit:
        raise TooManyRequests("You're sending requests too quickly. Wait a moment and try again.")
    q.append(now)


def ai_limit(user: AuthUser = Depends(current_user)) -> None:
    check(user.id, get_settings().ai_rate_limit_per_min)

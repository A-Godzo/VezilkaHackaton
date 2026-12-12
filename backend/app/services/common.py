from datetime import datetime, timezone

from app.core.exceptions import NotFound
from app.db import Db


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def own(db: Db, table: str, row_id: str, user_id: str) -> dict:
    """Fetch a row owned by user_id, or 404 (same response for missing and foreign rows)."""
    rows = db.select(table, eq={"id": row_id, "user_id": user_id}, limit=1)
    if not rows:
        raise NotFound("Not found.")
    return rows[0]


def page(items: list, total: int, limit: int, offset: int) -> dict:
    return {"items": items, "total": total, "limit": limit, "offset": offset}

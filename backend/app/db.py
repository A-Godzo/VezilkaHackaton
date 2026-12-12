"""Thin data-access layer. Services talk to the `Db`/`Storage` protocols;
SupabaseDb is the real implementation (service-role key, so ownership is
always checked in services). Tests use an in-memory fake with the same API."""
from functools import lru_cache
from typing import Any, Iterable, Protocol

from app.core.config import get_settings
from app.core.exceptions import ServiceUnavailable


class Db(Protocol):
    def select(self, table: str, *, eq: dict | None = None, in_: dict | None = None,
               order: str | None = None, desc: bool = False, limit: int | None = None,
               offset: int = 0, columns: str = "*") -> list[dict]: ...
    def count(self, table: str, *, eq: dict | None = None) -> int: ...
    def insert(self, table: str, rows: dict | list[dict]) -> list[dict]: ...
    def update(self, table: str, values: dict, *, eq: dict) -> list[dict]: ...
    def delete(self, table: str, *, eq: dict) -> None: ...
    def rpc(self, fn: str, params: dict) -> list[dict]: ...
    def delete_auth_user(self, user_id: str) -> None: ...


class Storage(Protocol):
    def upload(self, path: str, data: bytes, content_type: str) -> None: ...
    def download(self, path: str) -> bytes: ...
    def remove(self, paths: Iterable[str]) -> None: ...
    def signed_url(self, path: str, expires: int = 300) -> str: ...


class SupabaseDb:
    def __init__(self, client: Any):
        self.c = client

    @staticmethod
    def _filter(q: Any, eq: dict | None, in_: dict | None = None) -> Any:
        for k, v in (eq or {}).items():
            q = q.is_(k, "null") if v is None else q.eq(k, v)
        for k, v in (in_ or {}).items():
            q = q.in_(k, list(v))
        return q

    def select(self, table, *, eq=None, in_=None, order=None, desc=False, limit=None, offset=0, columns="*"):
        if in_ and any(len(list(v)) == 0 for v in in_.values()):
            return []
        q = self._filter(self.c.table(table).select(columns), eq, in_)
        if order:
            q = q.order(order, desc=desc)
        if limit is not None:
            q = q.range(offset, offset + limit - 1)
        return q.execute().data or []

    def count(self, table, *, eq=None):
        q = self._filter(self.c.table(table).select("id", count="exact"), eq).limit(1)
        return q.execute().count or 0

    def insert(self, table, rows):
        return self.c.table(table).insert(rows).execute().data or []

    def update(self, table, values, *, eq):
        return self._filter(self.c.table(table).update(values), eq).execute().data or []

    def delete(self, table, *, eq):
        self._filter(self.c.table(table).delete(), eq).execute()

    def rpc(self, fn, params):
        return self.c.rpc(fn, params).execute().data or []

    def delete_auth_user(self, user_id):
        self.c.auth.admin.delete_user(user_id)


class SupabaseStorage:
    def __init__(self, client: Any, bucket: str):
        self.b = client.storage.from_(bucket)

    def upload(self, path, data, content_type):
        self.b.upload(path, data, {"content-type": content_type})

    def download(self, path):
        return self.b.download(path)

    def remove(self, paths):
        paths = list(paths)
        if paths:
            self.b.remove(paths)

    def signed_url(self, path, expires=300):
        r = self.b.create_signed_url(path, expires)
        return r.get("signedURL") or r["signedUrl"]


@lru_cache
def _client() -> Any:
    from supabase import create_client
    s = get_settings()
    if not (s.supabase_url and s.supabase_service_role_key):
        raise ServiceUnavailable("The server isn't connected to its database yet.")
    return create_client(s.supabase_url, s.supabase_service_role_key)


def get_db() -> Db:
    return SupabaseDb(_client())


def get_storage() -> Storage:
    return SupabaseStorage(_client(), get_settings().storage_bucket)

"""In-memory stand-ins for Supabase (same Db/Storage protocol). They mimic cascades,
unique constraints and the completed-attempt immutability trigger from the SQL migration."""
import math
import uuid
from collections import defaultdict
from datetime import datetime, timezone

CASCADE = {"presentations": [("quizzes", "presentation_id"), ("document_chunks", "presentation_id")],
           "quizzes": [("questions", "quiz_id"), ("quiz_attempts", "quiz_id"), ("quiz_chats", "quiz_id")],
           "quiz_attempts": [("attempt_answers", "attempt_id")],
           "quiz_chats": [("chat_messages", "chat_id")]}
UNIQUE = {"quizzes": ["presentation_id"], "quiz_chats": ["quiz_id"], "attempt_answers": ["attempt_id", "question_id"],
          "questions": ["quiz_id", "position"], "document_chunks": ["presentation_id", "chunk_index"]}


DEFAULTS = {"presentations": {"processing_error": None, "extracted_text": None, "processing_status": "uploaded"},
            "quizzes": {"generation_status": "pending", "generation_metadata": {}},
            "quiz_attempts": {"score": None, "percentage": None, "correct_count": None, "incorrect_count": None,
                              "unanswered_count": None, "completed_at": None}}


class FakeDb:
    def __init__(self):
        self.t: dict[str, list[dict]] = defaultdict(list)
        self.auth_deleted: list[str] = []

    @staticmethod
    def _m(row, eq, in_):
        return all(row.get(k) == v for k, v in (eq or {}).items()) and all(row.get(k) in set(v) for k, v in (in_ or {}).items())

    def select(self, table, *, eq=None, in_=None, order=None, desc=False, limit=None, offset=0, columns="*"):
        rows = [dict(r) for r in self.t[table] if self._m(r, eq, in_)]
        if order:
            rows.sort(key=lambda r: r[order], reverse=desc)
        return rows[offset: offset + limit] if limit is not None else rows[offset:]

    def count(self, table, *, eq=None):
        return len(self.select(table, eq=eq))

    def insert(self, table, rows):
        out = []
        for r in ([rows] if isinstance(rows, dict) else rows):
            r = dict(r)
            r.setdefault("id", str(uuid.uuid4()))
            r.setdefault("created_at", datetime.now(timezone.utc).isoformat())
            for k, v in DEFAULTS.get(table, {}).items():
                r.setdefault(k, v)
            cols = UNIQUE.get(table)
            if cols and any(all(x.get(c) == r.get(c) for c in cols) for x in self.t[table]):
                raise RuntimeError(f"unique violation on {table}{cols}")
            self.t[table].append(r)
            out.append(dict(r))
        return out

    def update(self, table, values, *, eq):
        out = []
        for r in self.t[table]:
            if self._m(r, eq, None):
                if table == "quiz_attempts" and r.get("completed_at"):
                    raise RuntimeError("Completed attempts cannot be modified")
                r.update(values)
                out.append(dict(r))
        return out

    def delete(self, table, *, eq):
        gone = [r for r in self.t[table] if self._m(r, eq, None)]
        self.t[table] = [r for r in self.t[table] if r not in gone]
        for child, fk in CASCADE.get(table, []):
            for g in gone:
                self.delete(child, eq={fk: g["id"]})

    def rpc(self, fn, params):
        assert fn == "match_document_chunks"
        q = [float(x) for x in params["query_embedding"].strip("[]").split(",")]
        rows = []
        for c in self.t["document_chunks"]:
            if c["presentation_id"] != params["p_presentation_id"]:
                continue
            v = [float(x) for x in c["embedding"].strip("[]").split(",")]
            sim = sum(a * b for a, b in zip(q, v)) / ((math.hypot(*q) * math.hypot(*v)) or 1)
            rows.append({"id": c["id"], "chunk_index": c["chunk_index"], "content": c["content"],
                         "metadata": c["metadata"], "similarity": sim})
        return sorted(rows, key=lambda r: -r["similarity"])[: params["match_count"]]

    def delete_auth_user(self, user_id):
        self.auth_deleted.append(user_id)
        for table in ("presentations", "quizzes", "quiz_attempts", "quiz_chats"):
            self.t[table] = [r for r in self.t[table] if r.get("user_id") != user_id]


class FakeStorage:
    def __init__(self):
        self.files: dict[str, bytes] = {}

    def upload(self, path, data, content_type):
        self.files[path] = data

    def download(self, path):
        return self.files[path]

    def remove(self, paths):
        for p in paths:
            self.files.pop(p, None)

    def signed_url(self, path, expires=300):
        return f"https://storage.test/{path}?token=x"

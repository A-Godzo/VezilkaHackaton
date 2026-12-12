import hashlib
import io
import json
import os
import re

os.environ.update({"AI_RATE_LIMIT_PER_MIN": "1000", "VEZILKA_EMBEDDING_MODEL": "fake-embed",
                   "DATASET_DIR": "/nonexistent", "MIN_TEXT_CHARS": "200"})

import pymupdf
import pytest
from fastapi import Header
from fastapi.testclient import TestClient
from pptx import Presentation

from app.api.dependencies import current_user
from app.core.config import get_settings
from app.core.security import AuthUser
from app.db import get_db, get_storage
from tests.fakes import FakeDb, FakeStorage

get_settings.cache_clear()

LOREM = ["The B-tree is a self-balancing search tree that keeps keys sorted in every node.",
         "A hash table maps keys to buckets using a hash function and resolves collisions by chaining.",
         "Dijkstra's algorithm finds shortest paths in graphs with non-negative edge weights.",
         "Quicksort partitions an array around a pivot and recursively sorts both parts in place.",
         "A transaction must satisfy atomicity, consistency, isolation and durability properties."]


def make_pdf(lines=LOREM, repeat=2) -> bytes:
    doc = pymupdf.open()
    for i, line in enumerate(lines * repeat):
        page = doc.new_page()
        page.insert_text((72, 100), line, fontsize=11)
    return doc.tobytes()


def make_pptx(lines=LOREM) -> bytes:
    prs = Presentation()
    for i, line in enumerate(lines):
        s = prs.slides.add_slide(prs.slide_layouts[1])
        s.shapes.title.text = f"Topic {i + 1}"
        s.placeholders[1].text = line + " " + line
    s = prs.slides.add_slide(prs.slide_layouts[5])
    s.shapes.title.text = "Table slide"
    t = s.shapes.add_table(2, 2, 0, 0, 3000000, 1000000).table
    t.cell(0, 0).text, t.cell(0, 1).text, t.cell(1, 0).text, t.cell(1, 1).text = "Name", "Complexity", "Quicksort", "n log n"
    buf = io.BytesIO()
    prs.save(buf)
    return buf.getvalue()


def _vec(text: str, dim: int = 16) -> list[float]:
    v = [0.0] * dim
    for w in re.findall(r"\w+", text.lower()):
        v[int(hashlib.md5(w.encode()).hexdigest(), 16) % dim] += 1.0
    return v


def make_question(t: str, i: int) -> dict:
    base = {"question_text": f"Sample {t} question number {i}?", "question_type": t, "difficulty": "medium",
            "explanation": f"Explanation for question {i} grounded in the slides.", "source_reference": "Slide 1"}
    if t == "single_choice":
        return base | {"options": [{"id": c, "text": f"Option {c}"} for c in "abcd"], "correct_answers": ["b"]}
    if t == "multiple_choice":
        return base | {"options": [{"id": c, "text": f"Option {c}"} for c in "abcd"], "correct_answers": ["a", "c"]}
    return base | {"options": [{"id": "true", "text": "True"}, {"id": "false", "text": "False"}], "correct_answers": ["true"]}


class FakeAI:
    """Replaces the VEZILKA gateway. Records every prompt so tests can inspect context."""
    def __init__(self):
        self.calls: list[list[dict]] = []
        self.fail_chat = False
        self.fail_embed = False
        self.quiz_outputs: list[str] | None = None  # scripted raw outputs for quiz generation

    def chat(self, messages, json_mode=False):
        self.calls.append(messages)
        if self.fail_chat:
            raise ConnectionError("gateway down")
        if "study tutor" in messages[0]["content"]:
            return "Here is an explanation based on your slides."
        if self.quiz_outputs is not None:
            return self.quiz_outputs.pop(0)
        counts = {t: int(n) for t, n in re.findall(r"^(single_choice|multiple_choice|true_false): (\d+)$", messages[1]["content"], re.M)}
        qs, i = [], 1
        for t, n in counts.items():
            for _ in range(n):
                qs.append(make_question(t, i)); i += 1
        return json.dumps({"questions": qs})

    def embed(self, texts):
        if self.fail_embed:
            raise ConnectionError("embedding down")
        return [_vec(t) for t in texts]


@pytest.fixture
def ai(monkeypatch):
    f = FakeAI()
    monkeypatch.setattr("app.ai.vezilka_client.chat", f.chat)
    monkeypatch.setattr("app.ai.vezilka_client.embed", f.embed)
    return f


@pytest.fixture
def db():
    return FakeDb()


@pytest.fixture
def storage():
    return FakeStorage()


@pytest.fixture
def client(db, storage, ai):
    from app.main import app

    async def fake_user(x_test_user: str = Header(default="alice")):
        return AuthUser(id=x_test_user, email=f"{x_test_user}@test.io")

    app.dependency_overrides[current_user] = fake_user
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_storage] = lambda: storage
    yield TestClient(app)
    app.dependency_overrides.clear()


def hdr(user="alice"):
    return {"X-Test-User": user}


def upload(client, user="alice", data=None, name="lecture.pdf", difficulty="medium", count=10):
    return client.post("/api/v1/presentations", headers=hdr(user),
                       files={"file": (name, data if data is not None else make_pdf(), "application/octet-stream")},
                       data={"difficulty": difficulty, "question_count": str(count)})

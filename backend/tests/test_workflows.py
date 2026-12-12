"""End-to-end API workflows against in-memory Supabase fakes and a MOCKED AI gateway."""
import pytest

from tests.conftest import hdr, make_pdf, make_pptx, upload

V = "/api/v1"


def ready_quiz(client, user="alice", **kw):
    r = upload(client, user, **kw)
    assert r.status_code == 202, r.text
    pres = client.get(f"{V}/presentations/{r.json()['id']}", headers=hdr(user)).json()
    assert pres["processing_status"] == "ready", pres
    return pres



def correct_map(db, quiz_id):
    return {q["id"]: q["correct_answers"] for q in db.select("questions", eq={"quiz_id": quiz_id})}


# ---- Workflow A: upload -> generate -> attempt -> results ----
def test_workflow_a_upload_to_results(client, db):
    pres = ready_quiz(client, count=10)
    assert pres["quiz"]["question_count"] == 10 and pres["quiz"]["generation_status"] == "ready"
    quiz = client.get(f"{V}/quizzes/{pres['quiz']['id']}", headers=hdr()).json()
    assert len(quiz["questions"]) == 10
    types = {q["question_type"] for q in quiz["questions"]}
    assert types == {"single_choice", "multiple_choice", "true_false"}
    assert all("correct_answers" not in q and "explanation" not in q for q in quiz["questions"])  # no leaks

    att = client.post(f"{V}/quizzes/{quiz['id']}/attempts", headers=hdr()).json()
    assert client.get(f"{V}/attempts/{att['id']}", headers=hdr()).json().get("questions") is None  # hidden until submit
    cm = correct_map(db, quiz["id"])
    qids = list(cm)
    answers = {qid: cm[qid] for qid in qids[:6]}  # 6 correct
    wrong = qids[6]; answers[wrong] = ["d"] if "d" not in cm[wrong] and cm[wrong][0] != "true" and cm[wrong][0] != "false" else ["false" if cm[wrong] == ["true"] else "true"]
    res = client.post(f"{V}/attempts/{att['id']}/submit", json={"answers": answers}, headers=hdr()).json()
    assert (res["correct_count"], res["incorrect_count"], res["unanswered_count"]) == (6, 1, 3)
    assert res["percentage"] == 60.0 and res["attempt_number"] == 1
    assert all(q["explanation"] for q in res["questions"])  # explanations for every question
    again = client.get(f"{V}/attempts/{att['id']}", headers=hdr()).json()
    assert again == res
    # double submit refused
    assert client.post(f"{V}/attempts/{att['id']}/submit", json={"answers": {}}, headers=hdr()).status_code == 409


def test_pptx_upload_works(client):
    assert ready_quiz(client, data=make_pptx(), name="deck.pptx", count=3)["quiz"]["question_count"] == 3


@pytest.mark.parametrize("n", [3, 7, 20])
def test_question_counts_exact(client, db, n):
    pres = ready_quiz(client, count=n)
    assert len(db.select("questions", eq={"quiz_id": pres["quiz"]["id"]})) == n


# ---- Workflow B: retakes and immutability ----
def test_workflow_b_retake_keeps_previous_attempt(client, db):
    pres = ready_quiz(client, count=4)
    qid = pres["quiz"]["id"]
    cm = correct_map(db, qid)
    a1 = client.post(f"{V}/quizzes/{qid}/attempts", headers=hdr()).json()
    # resuming returns the same open attempt
    assert client.post(f"{V}/quizzes/{qid}/attempts", headers=hdr()).json()["id"] == a1["id"]
    r1 = client.post(f"{V}/attempts/{a1['id']}/submit", json={"answers": cm}, headers=hdr()).json()
    a2 = client.post(f"{V}/quizzes/{qid}/attempts", headers=hdr()).json()
    assert a2["id"] != a1["id"]
    r2 = client.post(f"{V}/attempts/{a2['id']}/submit", json={"answers": {}}, headers=hdr()).json()
    assert r1["percentage"] == 100.0 and r2["percentage"] == 0.0 and r2["attempt_number"] == 2
    assert client.get(f"{V}/attempts/{a1['id']}", headers=hdr()).json() == r1  # unchanged
    hist = client.get(f"{V}/quizzes/{qid}/attempts", headers=hdr()).json()["items"]
    assert [h["attempt_number"] for h in hist] == [2, 1]
    # DB-level immutability (mirrors the SQL trigger)
    with pytest.raises(RuntimeError):
        db.update("quiz_attempts", {"score": 0}, eq={"id": a1["id"]})


def test_submit_validation(client, db):
    pres = ready_quiz(client, count=3)
    qid = pres["quiz"]["id"]
    q = db.select("questions", eq={"quiz_id": qid})[0]
    att = client.post(f"{V}/quizzes/{qid}/attempts", headers=hdr()).json()
    bad = client.post(f"{V}/attempts/{att['id']}/submit", json={"answers": {q["id"]: ["zzz"]}}, headers=hdr())
    assert bad.status_code == 422
    assert client.post(f"{V}/attempts/{att['id']}/submit", json={"answers": {"nope": ["a"]}}, headers=hdr()).status_code == 422


# ---- Workflow C: chat ----
def test_workflow_c_chat_persistence_and_attempt_context(client, db, ai):
    pres = ready_quiz(client, count=4)
    qid = pres["quiz"]["id"]
    assert client.get(f"{V}/quizzes/{qid}/chat", headers=hdr()).json()["messages"] == []
    r = client.post(f"{V}/quizzes/{qid}/chat/messages", json={"content": "Explain B-tree"}, headers=hdr())
    assert r.status_code == 201 and r.json()["assistant_message"]["role"] == "assistant"
    # retrieval found the B-tree page
    system = ai.calls[-1][0]["content"]
    assert "B-tree" in system and "QUIZ:" in system

    att = client.post(f"{V}/quizzes/{qid}/attempts", headers=hdr()).json()
    client.post(f"{V}/attempts/{att['id']}/submit", json={"answers": {}}, headers=hdr())
    client.post(f"{V}/quizzes/{qid}/chat/messages", json={"content": "Why did I miss Q1?", "attempt_id": att["id"]}, headers=hdr())
    assert "STUDENT ATTEMPT BEING DISCUSSED" in ai.calls[-1][0]["content"]
    assert "Attempt #1" in ai.calls[-1][0]["content"]

    hist = client.get(f"{V}/quizzes/{qid}/chat", headers=hdr()).json()["messages"]  # "after refresh"
    assert [m["role"] for m in hist] == ["user", "assistant", "user", "assistant"]
    assert len(db.select("quiz_chats")) == 1  # exactly one chat per quiz


def test_chat_failure_stores_nothing(client, db, ai):
    qid = ready_quiz(client, count=3)["quiz"]["id"]
    ai.fail_chat = True
    r = client.post(f"{V}/quizzes/{qid}/chat/messages", json={"content": "hello"}, headers=hdr())
    assert r.status_code == 502 and "try again" in r.json()["error"]["message"]
    assert db.select("chat_messages") == []
    ai.fail_chat = False
    assert client.post(f"{V}/quizzes/{qid}/chat/messages", json={"content": "hello"}, headers=hdr()).status_code == 201


def test_chat_rejects_empty_and_foreign_attempt(client):
    qid = ready_quiz(client, count=3)["quiz"]["id"]
    assert client.post(f"{V}/quizzes/{qid}/chat/messages", json={"content": ""}, headers=hdr()).status_code == 422
    assert client.post(f"{V}/quizzes/{qid}/chat/messages", json={"content": "hi", "attempt_id": "nope"}, headers=hdr()).status_code == 404


# ---- Workflow D: isolation ----
def test_workflow_d_data_isolation(client, db, ai):
    pa = ready_quiz(client, "alice", data=make_pdf(["Alpha secret topic zebra."] * 4), count=3)
    pb = ready_quiz(client, "bob", data=make_pdf(["Bravo different subject giraffe."] * 4), count=3)
    for path in (f"/presentations/{pa['id']}", f"/presentations/{pa['id']}/file", f"/quizzes/{pa['quiz']['id']}",
                 f"/quizzes/{pa['quiz']['id']}/attempts", f"/quizzes/{pa['quiz']['id']}/chat"):
        assert client.get(V + path, headers=hdr("bob")).status_code == 404, path
    assert client.delete(f"{V}/presentations/{pa['id']}", headers=hdr("bob")).status_code == 404
    assert client.post(f"{V}/quizzes/{pa['quiz']['id']}/attempts", headers=hdr("bob")).status_code == 404
    assert client.post(f"{V}/quizzes/{pa['quiz']['id']}/chat/messages", json={"content": "x"}, headers=hdr("bob")).status_code == 404
    att = client.post(f"{V}/quizzes/{pa['quiz']['id']}/attempts", headers=hdr("alice")).json()
    assert client.get(f"{V}/attempts/{att['id']}", headers=hdr("bob")).status_code == 404
    assert client.post(f"{V}/attempts/{att['id']}/submit", json={"answers": {}}, headers=hdr("bob")).status_code == 404
    assert [p["id"] for p in client.get(f"{V}/presentations", headers=hdr("bob")).json()["items"]] == [pb["id"]]

    # bob chats about "zebra": retrieval must never surface alice's chunks
    client.post(f"{V}/quizzes/{pb['quiz']['id']}/chat/messages", json={"content": "Tell me about zebra"}, headers=hdr("bob"))
    system = ai.calls[-1][0]["content"]
    assert "zebra" not in system and "giraffe" in system
    # bob cannot attach alice's attempt
    r = client.post(f"{V}/quizzes/{pb['quiz']['id']}/chat/messages", json={"content": "x", "attempt_id": att["id"]}, headers=hdr("bob"))
    assert r.status_code == 404


def test_vector_rpc_is_scoped_by_presentation(db):
    from app.ai.embeddings import to_pgvector
    for pid in ("p1", "p2"):
        db.insert("document_chunks", {"presentation_id": pid, "chunk_index": 0, "content": pid, "embedding": to_pgvector([1, 0]), "metadata": {}})
    got = db.rpc("match_document_chunks", {"p_presentation_id": "p1", "query_embedding": to_pgvector([1, 0]), "match_count": 5})
    assert [g["content"] for g in got] == ["p1"]


def test_unauthenticated_requests_rejected():
    from fastapi.testclient import TestClient
    from app.main import app
    c = TestClient(app)
    for method, path in [("get", "/presentations"), ("get", "/dashboard"), ("get", "/library"), ("post", "/presentations"), ("delete", "/users/me")]:
        assert getattr(c, method)(V + path).status_code == 401


# ---- Workflow E: failures ----
def test_upload_validation_errors(client, db):
    assert upload(client, name="notes.txt", data=b"hello").status_code == 422
    assert upload(client, name="big.pdf", data=b"%PDF" + b"0" * (10 * 1024 * 1024)).status_code == 422
    assert upload(client, difficulty="extreme").status_code == 422
    assert upload(client, count=2).status_code == 422 and upload(client, count=21).status_code == 422
    assert db.select("presentations") == []  # nothing persisted for rejected uploads


def _failed(client, user="alice", **kw):
    r = upload(client, user, **kw)
    pres = client.get(f"{V}/presentations/{r.json()['id']}", headers=hdr(user)).json()
    assert pres["processing_status"] == "failed"
    return pres


def test_unreadable_pdf_fails_with_message(client, db):
    pres = _failed(client, data=b"%PDF-1.4 broken")
    assert pres["processing_error"] and pres["quiz"]["generation_status"] == "failed"
    assert db.select("questions") == []


def test_embedding_failure_then_retry_no_duplicates(client, db, ai):
    ai.fail_embed = True
    pres = _failed(client, count=5)
    assert "went wrong" in pres["processing_error"]
    ai.fail_embed = False
    r = client.post(f"{V}/quizzes/{pres['quiz']['id']}/generate", headers=hdr())
    assert r.status_code == 202
    pres2 = client.get(f"{V}/presentations/{pres['id']}", headers=hdr()).json()
    assert pres2["processing_status"] == "ready" and pres2["processing_error"] is None
    assert len(db.select("quizzes")) == 1 and len(db.select("questions")) == 5
    assert client.post(f"{V}/quizzes/{pres['quiz']['id']}/generate", headers=hdr()).status_code == 409  # already ready


def test_invalid_ai_output_never_marks_ready(client, db, ai):
    ai.quiz_outputs = ["garbage"] * 3
    pres = _failed(client, count=5)
    assert "valid quiz" in pres["processing_error"]
    assert db.select("questions") == [] and pres["quiz"]["generation_status"] == "failed"
    assert client.post(f"{V}/quizzes/{pres['quiz']['id']}/attempts", headers=hdr()).status_code == 409


def test_llm_outage_during_generation(client, ai):
    ai.fail_chat = True
    assert _failed(client)["processing_error"]


# ---- deletion, dashboard, library, account ----
def test_delete_cascades_and_removes_file(client, db, storage):
    pres = ready_quiz(client, count=3)
    qid = pres["quiz"]["id"]
    att = client.post(f"{V}/quizzes/{qid}/attempts", headers=hdr()).json()
    client.post(f"{V}/attempts/{att['id']}/submit", json={"answers": {}}, headers=hdr())
    client.post(f"{V}/quizzes/{qid}/chat/messages", json={"content": "hi"}, headers=hdr())
    assert client.delete(f"{V}/presentations/{pres['id']}", headers=hdr()).status_code == 204
    for t in ("presentations", "quizzes", "questions", "quiz_attempts", "attempt_answers", "quiz_chats", "chat_messages", "document_chunks"):
        assert db.select(t) == [], t
    assert storage.files == {}


def test_dashboard_library_and_pagination(client):
    d = client.get(f"{V}/dashboard", headers=hdr()).json()
    assert d["totals"] == {"presentations": 0, "quizzes": 0, "attempts": 0} and d["recent_presentations"] == []
    for _ in range(3):
        ready_quiz(client, count=3)
    qid = client.get(f"{V}/library", headers=hdr()).json()["items"][0]["quiz"]["id"]
    att = client.post(f"{V}/quizzes/{qid}/attempts", headers=hdr()).json()
    client.post(f"{V}/attempts/{att['id']}/submit", json={"answers": {}}, headers=hdr())
    d = client.get(f"{V}/dashboard", headers=hdr()).json()
    assert d["totals"] == {"presentations": 3, "quizzes": 3, "attempts": 1} and len(d["recent_attempts"]) == 1
    p = client.get(f"{V}/library?limit=2&offset=2", headers=hdr()).json()
    assert p["total"] == 3 and len(p["items"]) == 1
    assert client.get(f"{V}/library?limit=0", headers=hdr()).status_code == 422


def test_file_url_and_account_deletion(client, db, storage):
    pres = ready_quiz(client, count=3)
    assert client.get(f"{V}/presentations/{pres['id']}/file", headers=hdr()).json()["url"].startswith("https://")
    assert client.get(f"{V}/users/me", headers=hdr()).json()["id"] == "alice"
    assert client.delete(f"{V}/users/me", headers=hdr()).status_code == 204
    assert db.auth_deleted == ["alice"] and storage.files == {} and db.select("presentations") == []


def test_quiz_metadata_records_distribution_source(client, db):
    pres = ready_quiz(client, count=10)
    meta = db.select("quizzes")[0]["generation_metadata"]
    assert sum(meta["distribution"].values()) == 10 and meta["proportions_source"] == "fallback"


def test_rate_limiter():
    from app.core.exceptions import TooManyRequests
    from app.core.rate_limit import check
    for _ in range(3):
        check("rl-user", 3)
    with pytest.raises(TooManyRequests):
        check("rl-user", 3)


def test_stale_in_progress_presentation_becomes_retryable(client, db, ai):
    pres = ready_quiz(client)
    db.update("presentations", {"processing_status": "generating", "updated_at": "2020-01-01T00:00:00+00:00"}, eq={"id": pres["id"]})
    got = client.get(f"{V}/presentations/{pres['id']}", headers=hdr()).json()
    assert got["processing_status"] == "failed" and "interrupted" in got["processing_error"]
    r = client.post(f"{V}/quizzes/{pres['quiz']['id']}/generate", headers=hdr())
    assert r.status_code == 202
    assert client.get(f"{V}/presentations/{pres['id']}", headers=hdr()).json()["processing_status"] == "ready"

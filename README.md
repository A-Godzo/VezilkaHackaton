<<<<<<< HEAD
# StudyLoom: AI-powered personal study platform

Upload a PDF/PPTX → generate a quiz → take it → read explanations → chat with a tutor that has read your slides.

**Stack:** React + TypeScript + Vite + Tailwind · FastAPI · Supabase (Postgres, Auth, Storage, pgvector) · VEZILKA AI gateway (Qwen chat + embeddings).

## Repository layout
```
backend/    FastAPI app (app/), tests (tests/), dataset tooling (scripts/, data/)
frontend/   React app (src/), vitest tests
supabase/   migrations/0001_init.sql, tests/check_migration.py
render.yaml Render blueprint (web service + static site)
```

## What you must provide
| Item | Where |
|---|---|
| VEZILKA API key | `VEZILKA_API_KEY` (backend only) |
| Embedding model id + vector dimension | Prefilled from the VEZILKA presentation: `qwen3-embedding-0.6b`, `1024` (the model's native size). **Still confirm the length with the curl below**; if different, edit `vector(1024)` in the migration |
| Supabase URL, anon key, service-role key | backend `.env`; URL + anon key in frontend `.env` |
| FINKI dataset file | Download from https://huggingface.co/datasets/vezilka-ai/finki-exam-questions (licence CC BY 4.0: credit "Vezilka FINKI Exam Questions" if you redistribute it) into `backend/data/raw/` (git-ignored) |
| OCR model id | Prefilled: `dots.mocr` (scanned PDFs; called with temperature 0) |

## Local setup
1. **Supabase**: create a project. Verify the embedding dimension first (see below), then run `supabase/migrations/0001_init.sql` in the SQL editor. In Auth settings, decide whether email confirmation is required (the UI handles both).
2. **Verify the gateway** (needs your key):
   ```
   curl -s https://litellm.vezilka.ai/v1/models -H "Authorization: Bearer $VEZILKA_API_KEY"
   curl -s https://litellm.vezilka.ai/v1/embeddings -H "Authorization: Bearer $VEZILKA_API_KEY" \
     -H "Content-Type: application/json" -d '{"model":"<embedding id>","input":"test"}'   # count the vector length
   ```
3. **Backend**
   ```
   cd backend && python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env        # fill in
   uvicorn app.main:app --reload   # API docs: http://localhost:8000/docs
   pytest
   ```
4. **Frontend**
   ```
   cd frontend && cp .env.example .env   # fill in
   npm install && npm run dev            # http://localhost:5173
   npm test && npm run build
   ```
5. **Dataset (recommended)**: put the file in `backend/data/raw/`, run
   `pip install pandas pyarrow` (only needed for .parquet files), then `python -m scripts.prepare_dataset data/raw/<file>`, **read the printed report**, and adjust the key lists in `app/ai/dataset_prep.py` if many records are "unresolved". This writes `data/processed/question_stats.json` (drives the question-type distribution) and `examples.json` (style examples; git-ignored). Without them the app uses a documented fallback distribution (50/30/20) and records `proportions_source: "fallback"` on each quiz.
6. **Optional SQL check** (no Supabase needed): `pip install pgserver "psycopg[binary]"` then `python supabase/tests/check_migration.py` from the repo root.

## Deploy (Render + Supabase)
1. Push the repo to GitHub; in Render choose **New → Blueprint** and select it (`render.yaml`).
2. Backend service env: `VEZILKA_API_KEY`, `VEZILKA_EMBEDDING_MODEL`, `EMBEDDING_DIMENSIONS`, `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `FRONTEND_URL` (the static site's exact origin, no trailing slash; CORS allows only this).
3. Static site env: `VITE_API_URL` (backend URL), `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, `VITE_APP_NAME`. The blueprint includes the SPA rewrite so refreshes on deep links work.
4. In Supabase Auth → URL configuration, add the static site URL as Site URL / redirect.
5. Smoke test: open `<backend>/health`, then register, upload a small PDF, take the quiz.

## Architecture notes
- **Pipeline** (`services/presentation_service.run_pipeline`): extract → chunk → embed → generate → validate → store, run as a FastAPI background task. Status: uploaded, extracting, embedding, generating, validating, ready, failed. Re-runnable; one quiz per presentation is DB-enforced.
- **Generation**: backend computes exact per-type counts (`services/distribution.py`); the model returns JSON validated by Pydantic plus count/type/duplicate checks, with up to 3 attempts (invalid output is fed back for repair). Nothing invalid is ever stored as ready.
- **Grading** is pure Python (`services/grading_service.py`), exact-set matching, no partial credit. Completed attempts are immutable (service logic + DB trigger).
- **Chat**: one chat per quiz. Retrieval calls `match_document_chunks(presentation_id, ...)`, always scoped to the quiz's presentation. Context = excerpts + quiz/answers/explanations + optionally one chosen attempt + last 10 messages.
- **Security**: Supabase JWT verified server-side; backend uses the service-role key, so every query goes through an ownership check (404 for foreign rows); RLS is also enabled for defence in depth. Private bucket, per-user folders, in-memory per-user rate limit on AI endpoints.

## Known limitations
See the completion report delivered with this project (also summarized): live Supabase/VEZILKA integration untested; dataset not available; OCR unverified; rate limiter and background tasks are in-process (single instance); API responses are plain dicts (request bodies use Pydantic); no browser E2E suite.
=======
# VezilkaHackaton
Git Repo For the Vezilka AJ Hack hackaton for the team The Last Minutemen
>>>>>>> 66674394cb6d4b59618cb6ce47f59e3e2472a7df

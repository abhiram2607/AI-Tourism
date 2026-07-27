# plan.md — AI Tourism RAG-First Upgrade (Production-grade V1)

## 1) Objectives
- Prove the **core RAG workflow** works end-to-end with real components: **BGE-M3 → Chroma retrieval → BGE rerank → LLM → grounded answer + sources**, fully traceable in **Langfuse**.
- Build a **RAG-first FastAPI** backend (all `/api/*`) with ingestion, observability, health, and structured outputs.
- Add **React** tourist UI + admin dashboard (MNC-level polish) and a **terminal chat** for debugging.
- Add **RBAC** (JWT + bcrypt) using **MongoDB only for app data** (users/feedback/logs/metrics). Keep **all tourism knowledge in ChromaDB only**.
- Ship tests + README (Windows/VS Code + Ollama/Qwen switch) and final validation report.

---

## 2) Implementation Steps

### Phase 1 — Core POC (isolation; do not proceed until PASS)
**Goal:** Validate the riskiest integrations: embeddings (BGE-M3), vector store (Chroma), reranker (bge-reranker), LLM (Emergent now / Ollama later), Langfuse tracing.

1. **Websearch best practices**
   - Chroma idempotent upsert with deterministic IDs + metadata filtering.
   - CPU-friendly BGE reranker usage patterns.
   - Langfuse Python SDK tracing for RAG pipelines.

2. **Create `test_core.py` (single-file POC) that runs locally in repo**
   - Load **BGE-M3** embeddings (singleton-like), embed a few sample texts.
   - Create **persistent Chroma** collection, **upsert** with deterministic IDs, query top-K.
   - Run **bge-reranker-base** cross-encoder rerank on retrieved candidates.
   - Call **Emergent LLM** once with grounded prompt using retrieved context.
   - Create **Langfuse trace** with spans: embed/retrieve/rerank/prompt/llm; flush.

3. **Acceptance checks (must pass)**
   - Embedding dimension stable; no OOM.
   - Chroma persists between runs; upsert is idempotent (count stable).
   - Reranker produces ordered list and scores.
   - LLM returns output within timeout.
   - Langfuse shows trace + spans; no secrets logged.

**Phase 1 user stories**
1. As a developer, I can run `python test_core.py` and see PASS for embedding, retrieval, rerank, LLM, and Langfuse.
2. As a developer, I can rerun the script and confirm Chroma doc count doesn’t duplicate.
3. As a developer, I can see reranked results differ from raw retrieval order.
4. As a developer, I can open Langfuse and see one trace per run with stage latencies.
5. As a developer, I can switch `LLM_PROVIDER` to `ollama` (later on laptop) without code changes.

---

### Phase 2 — V1 App Development (core RAG + UI; **no auth yet**)
**Goal:** Build working tourism assistant with ingestion + RAG endpoints + React UI using proven Phase-1 core.

1. **Backend restructuring (`app/` package) around the proven core**
   - `app/config` (env, settings, logging)
   - `app/rag`: embeddings, vectorstore, ingestion (CSV+PDF), retrieval, rerank, context builder, prompt builder, pipeline
   - `app/observability/langfuse` (trace/span helpers; graceful degradation)
   - `app/api/routes`: `/api/query`, `/api/recommendations`, `/api/itinerary`, `/api/health`, `/api/assets`

2. **Ingestion V1 (CLI + API, idempotent)**
   - CSV: row→Document (never split), preserve rich metadata, deterministic `doc_id`.
   - PDF: page-aware extraction, heading/table handling, chunking config; extracted images stored as assets; metadata references `asset_path`.
   - Commands: `ingest_all`, `reset_and_rebuild`.

3. **RAG-first pipeline V1**
   - Intent routing: QA / recommendation / itinerary / FAQ / emergency / doc-QA.
   - Retrieve top-K → rerank → context build (dedupe + citations) → intent prompt → LLM.
   - Strict grounding + fallback: “not in knowledge base” for missing facts; emergency rules (no fabricated numbers).

4. **FastAPI endpoints (structured responses)**
   - `/api/query` (chat QA) + trace_id, sources, retrieval debug (candidates/reranked).
   - `/api/recommendations` (preference-based output + sources).
   - `/api/itinerary` (day-wise plan + sources).
   - `/api/health` (api/chroma/embedding/llm/langfuse).
   - `/api/assets/*` static serving of map images.

5. **React Frontend V1**
   - Tourist: Landing + Chat (sources + map assets) + Recommendations form + Itinerary planner + feedback thumbs (stored later in Phase 3).
   - Admin (public for now): health + rag stats + ingest trigger UI (protected later).

6. **End Phase 2: run testing_agent_v3 (1 full E2E pass)**

**Phase 2 user stories**
1. As a tourist, I can ask “Tell me about Kashi Vishwanath Temple” and get a sourced answer.
2. As a tourist, I can request “Plan a 2-day spiritual trip in Varanasi” and get day-wise itinerary with citations.
3. As a tourist, I can view referenced map images directly in the UI when relevant.
4. As a tourist, I can ask an emergency question and get only verified numbers from the dataset (or safe fallback).
5. As a user, I can see “why” results were chosen via retrieval/rerank debug (toggle).

---

### Phase 3 — RBAC + App Data (MongoDB) + Admin Dashboard (protected)
**Goal:** Add JWT auth + RBAC; store feedback + query logs; admin analytics.

1. **MongoDB models (app-only data)**
   - `users` (bcrypt hash, role user/admin)
   - `feedback` (query_id, rating, comment)
   - `query_logs` (intent, latency, success/failure, trace_id)

2. **Auth + RBAC**
   - `/api/auth/register`, `/api/auth/login`, `/api/auth/me`.
   - Seed admin account via env.
   - Protect: `/api/ingest`, `/api/rag/stats`, `/api/admin/dashboard`.

3. **Admin dashboard (React)**
   - Business metrics: totals, success rate, avg latency, feedback trends.
   - RAG stats: doc counts by category/city, last ingest time.
   - Health panel + deep-link to Langfuse trace search.

4. **End Phase 3: run testing_agent_v3 (RBAC + metrics E2E)**

**Phase 3 user stories**
1. As a user, I can register/login and keep a session.
2. As an admin, I can trigger ingestion and view RAG stats.
3. As a user, I can’t access admin endpoints (403).
4. As a user, I can submit feedback on an answer.
5. As an admin, I can view aggregated query/feedback metrics in the dashboard.

---

### Phase 4 — Hardening, tests, docs, and final validation
1. **Terminal RAG chat**: `python -m app.terminal.chat` with debug mode (retrieval/rerank/context preview).
2. **Tests**
   - Unit: deterministic ID builder, CSV row→Document mapping, filters.
   - Integration: ingest→query happy path; emergency non-fabrication.
3. **README + .env.example**
   - Windows VS Code setup, venv, BGE-M3 download notes, ingestion, run backend/frontend.
   - Ollama/Qwen switch instructions (`LLM_PROVIDER=ollama`).
4. **Final validation report** (PASS/FAIL/NOT TESTED) for: ingestion, RAG, rerank, Langfuse, auth, admin, UI.

**Phase 4 user stories**
1. As a developer, I can debug RAG in terminal and inspect sources quickly.
2. As a developer, I can run tests and catch regressions.
3. As a user, I always see sources or a clear “not available” fallback.
4. As an admin, I can audit query history and trace_id links.
5. As a maintainer, I can switch LLM providers via `.env` without code edits.

---

## 3) Next Actions
1. Implement Phase 1 `test_core.py` + env wiring (Emergent + Langfuse) and run until PASS.
2. Freeze core configs: `TOP_K_CANDIDATES`, `FINAL_K`, chunking, reranker model.
3. Build Phase 2 backend `app/` package + ingest pipeline + `/api/*` endpoints.
4. Build Phase 2 React V1 (tourist flows + minimal admin preview).
5. Run testing_agent_v3; fix issues before moving to Phase 3.

---

## 4) Success Criteria
- Phase 1: `test_core.py` PASS and Langfuse traces visible.
- Phase 2: E2E working UI: chat/recommendations/itinerary return grounded answers with sources + assets; health OK.
- Phase 3: JWT RBAC enforced; admin dashboard shows real metrics; feedback stored.
- Phase 4: Terminal chat works; tests + README complete; final validation report produced.
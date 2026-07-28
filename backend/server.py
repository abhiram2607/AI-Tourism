"""AI Tourism Recommendation & Itinerary Planner — FastAPI entrypoint.

Architecture:
- ChromaDB  : 100% of tourism knowledge (RAG store)
- MongoDB   : app-level data ONLY (users/RBAC, query logs, feedback)
- Langfuse  : AI observability / tracing / evaluation / prompt management
- LLM       : Emergent key (preview) or Ollama/Qwen (laptop) via LLM_PROVIDER
"""
import os
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Optional

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

from fastapi import Depends, FastAPI, HTTPException, APIRouter  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402
from starlette.middleware.cors import CORSMiddleware  # noqa: E402

from app import config  # noqa: E402
from app.auth import (  # noqa: E402
    create_token,
    get_current_user,
    new_user_doc,
    require_admin,
    verify_password,
)
from app.observability.langfuse_client import tracer  # noqa: E402
from app.rag import ingestion  # noqa: E402
from app.rag.embeddings import Embedder  # noqa: E402
from app.rag.llm import get_llm  # noqa: E402
from app.rag.pipeline import build_itinerary_query, build_recommendation_query, pipeline  # noqa: E402
from app.rag.prompts import LOCAL_PROMPTS  # noqa: E402
from app.rag.reranker import Reranker  # noqa: E402
from app.rag.vectorstore import ChromaStore  # noqa: E402
from app.schemas import (  # noqa: E402
    AuthResponse,
    FeedbackRequest,
    IngestRequest,
    ItineraryRequest,
    LoginRequest,
    QueryRequest,
    RecommendationRequest,
    RegisterRequest,
)

logger = config.get_logger("server")

# ---------------- Mongo (app data only) ----------------
mongo_client = AsyncIOMotorClient(config.MONGO_URL)
db = mongo_client[config.DB_NAME]

app = FastAPI(title=config.APP_NAME, version=config.APP_VERSION)
api = APIRouter(prefix="/api")


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def public_user(doc: Dict) -> Dict:
    return {"id": doc["id"], "email": doc["email"], "name": doc.get("name", ""), "role": doc.get("role", "user")}


# ======================================================================
# Root + health
# ======================================================================

@api.get("/")
async def root():
    return {"app": config.APP_NAME, "version": config.APP_VERSION, "status": "running"}


@api.get("/health")
async def health():
    """Component-level health. Optional services degrade, never crash."""
    if Embedder.is_ready():
        embedding_state = "healthy"
    elif Embedder.is_loading():
        embedding_state = "loading"
    else:
        embedding_state = "not_loaded"
    try:
        llm_state = await get_llm().health()
    except Exception:  # noqa: BLE001
        llm_state = "unconfigured"
    try:
        await db.command("ping")
        mongo_state = "healthy"
    except Exception:  # noqa: BLE001
        mongo_state = "unreachable"
    chroma_state = ChromaStore.health()
    doc_count = ChromaStore.count()
    return {
        "api": "healthy",
        "chromadb": chroma_state if doc_count > 0 else ("empty" if chroma_state == "healthy" else chroma_state),
        "chromadb_documents": doc_count,
        "embedding_model": embedding_state,
        "reranker": "healthy" if Reranker.is_ready() else "not_loaded",
        "llm": llm_state,
        "llm_provider": config.LLM_PROVIDER,
        "langfuse": tracer.health(),
        "mongodb": mongo_state,
    }


# ======================================================================
# Auth + RBAC
# ======================================================================

@api.post("/auth/register", response_model=AuthResponse)
async def register(payload: RegisterRequest):
    existing = await db.users.find_one({"email": payload.email.lower().strip()})
    if existing:
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    doc = new_user_doc(payload.email, payload.name, payload.password, role="user")
    await db.users.insert_one({**doc})
    token = create_token(doc)
    return {"token": token, "user": public_user(doc)}


@api.post("/auth/login", response_model=AuthResponse)
async def login(payload: LoginRequest):
    doc = await db.users.find_one({"email": payload.email.lower().strip()}, {"_id": 0})
    if not doc or not verify_password(payload.password, doc.get("password_hash", "")):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_token(doc)
    return {"token": token, "user": public_user(doc)}


@api.get("/auth/me")
async def me(user: Dict = Depends(get_current_user)):
    return {"id": user["sub"], "email": user["email"], "name": user.get("name", ""), "role": user.get("role", "user")}


# ======================================================================
# RAG endpoints
# ======================================================================

async def _log_query(user: Dict, query: str, mode: str, result: Optional[Dict], error: Optional[str] = None) -> str:
    log_id = str(uuid.uuid4())
    doc = {
        "id": log_id,
        "user_id": user.get("sub", "anonymous"),
        "user_email": user.get("email", ""),
        "query": query[:1000],
        "mode": mode,
        "intent": (result or {}).get("intent"),
        "success": error is None,
        "error": (error or "")[:500] or None,
        "latency_ms": (result or {}).get("latency_ms"),
        "trace_id": (result or {}).get("trace_id"),
        "candidates": ((result or {}).get("retrieval") or {}).get("candidates"),
        "reranked": ((result or {}).get("retrieval") or {}).get("reranked"),
        "grounded": (result or {}).get("grounded"),
        "created_at": now_iso(),
    }
    await db.query_logs.insert_one(doc)
    return log_id


def _ensure_models_ready():
    if not Embedder.is_ready():
        raise HTTPException(
            status_code=503,
            detail="AI models are still warming up (BGE-M3). Please retry in ~30 seconds.",
        )


@api.post("/query")
async def query_endpoint(payload: QueryRequest, user: Dict = Depends(get_current_user)):
    _ensure_models_ready()
    try:
        result = await pipeline.run(
            query=payload.query,
            mode="qa",
            user_id=user.get("email", user.get("sub", "anonymous")),
            session_id=payload.session_id,
            history=payload.history,
        )
    except Exception as exc:  # noqa: BLE001
        await _log_query(user, payload.query, "qa", None, error=str(exc))
        logger.exception("query failed")
        raise HTTPException(status_code=500, detail="RAG pipeline error — please try again")
    result["query_log_id"] = await _log_query(user, payload.query, "qa", result)
    return result


@api.post("/recommendations")
async def recommendations_endpoint(payload: RecommendationRequest, user: Dict = Depends(get_current_user)):
    _ensure_models_ready()
    prefs = payload.model_dump(exclude={"session_id"})
    query = build_recommendation_query(prefs)
    try:
        result = await pipeline.run(
            query=query,
            mode="recommendation",
            preferences=prefs,
            user_id=user.get("email", "anonymous"),
            session_id=payload.session_id,
        )
    except Exception as exc:  # noqa: BLE001
        await _log_query(user, query, "recommendation", None, error=str(exc))
        logger.exception("recommendations failed")
        raise HTTPException(status_code=500, detail="Recommendation engine error — please try again")
    result["query_log_id"] = await _log_query(user, query, "recommendation", result)
    return result


@api.post("/itinerary")
async def itinerary_endpoint(payload: ItineraryRequest, user: Dict = Depends(get_current_user)):
    _ensure_models_ready()
    prefs = payload.model_dump(exclude={"session_id"})
    query = build_itinerary_query(prefs)
    try:
        result = await pipeline.run(
            query=query,
            mode="itinerary",
            preferences=prefs,
            user_id=user.get("email", "anonymous"),
            session_id=payload.session_id,
        )
    except Exception as exc:  # noqa: BLE001
        await _log_query(user, query, "itinerary", None, error=str(exc))
        logger.exception("itinerary failed")
        raise HTTPException(status_code=500, detail="Itinerary engine error — please try again")
    result["query_log_id"] = await _log_query(user, query, "itinerary", result)
    return result


@api.post("/feedback")
async def feedback_endpoint(payload: FeedbackRequest, user: Dict = Depends(get_current_user)):
    doc = {
        "id": str(uuid.uuid4()),
        "user_id": user.get("sub"),
        "user_email": user.get("email", ""),
        "trace_id": payload.trace_id,
        "query_log_id": payload.query_log_id,
        "rating": payload.rating,
        "comment": payload.comment,
        "created_at": now_iso(),
    }
    await db.feedback.insert_one(doc)
    # attach the score to the Langfuse trace (graceful no-op if unavailable)
    if payload.trace_id:
        tracer.score(trace_id=payload.trace_id, name="user_feedback", value=float(payload.rating), comment=payload.comment)
    return {"status": "ok", "id": doc["id"]}


# ======================================================================
# Admin — RAG ops + business dashboard
# ======================================================================

@api.get("/rag/stats")
async def rag_stats(_: Dict = Depends(require_admin)):
    stats = ChromaStore.stats()
    stats["last_ingest"] = ingestion.last_ingest_info()
    stats["embedding_model"] = config.EMBEDDING_MODEL
    stats["reranker_model"] = config.RERANKER_MODEL
    stats["retrieval_top_k"] = config.RETRIEVAL_TOP_K
    stats["rerank_top_k"] = config.RERANK_TOP_K
    return stats


@api.post("/ingest")
async def trigger_ingest(payload: IngestRequest, _: Dict = Depends(require_admin)):
    if ingestion.INGEST_STATUS.get("state") == "running":
        raise HTTPException(status_code=409, detail="Ingestion already running")
    thread = threading.Thread(target=ingestion.ingest_all, kwargs={"reset": payload.reset, "only": payload.only}, daemon=True)
    thread.start()
    return {"status": "started", "reset": payload.reset}


@api.get("/ingest/status")
async def ingest_status(_: Dict = Depends(require_admin)):
    return ingestion.INGEST_STATUS


@api.get("/admin/dashboard")
async def admin_dashboard(_: Dict = Depends(require_admin)):
    total = await db.query_logs.count_documents({})
    success = await db.query_logs.count_documents({"success": True})
    failed = total - success
    pipeline_agg = [
        {"$match": {"success": True, "latency_ms": {"$ne": None}}},
        {"$group": {"_id": None, "avg": {"$avg": "$latency_ms"}}},
    ]
    avg_latency = None
    async for row in db.query_logs.aggregate(pipeline_agg):
        avg_latency = round(row["avg"]) if row.get("avg") else None
    # by mode
    by_mode = {}
    async for row in db.query_logs.aggregate([{"$group": {"_id": "$mode", "count": {"$sum": 1}}}]):
        by_mode[row["_id"] or "unknown"] = row["count"]
    # by intent
    by_intent = {}
    async for row in db.query_logs.aggregate([{"$group": {"_id": "$intent", "count": {"$sum": 1}}}]):
        by_intent[row["_id"] or "unknown"] = row["count"]
    # daily trend (last 14 buckets by date prefix)
    trend = []
    async for row in db.query_logs.aggregate([
        {"$group": {"_id": {"$substr": ["$created_at", 0, 10]}, "count": {"$sum": 1}, "avg_latency": {"$avg": "$latency_ms"}}},
        {"$sort": {"_id": 1}},
        {"$limit": 30},
    ]):
        trend.append({"date": row["_id"], "queries": row["count"], "avg_latency": round(row["avg_latency"]) if row.get("avg_latency") else 0})
    fb_total = await db.feedback.count_documents({})
    fb_positive = await db.feedback.count_documents({"rating": 1})
    users_total = await db.users.count_documents({})
    return {
        "total_queries": total,
        "successful_queries": success,
        "failed_queries": failed,
        "success_rate": round(success / total * 100, 1) if total else 100.0,
        "avg_latency_ms": avg_latency,
        "by_mode": by_mode,
        "by_intent": by_intent,
        "trend": trend,
        "feedback": {
            "total": fb_total,
            "positive": fb_positive,
            "negative": fb_total - fb_positive,
            "score": round(fb_positive / fb_total * 100, 1) if fb_total else None,
        },
        "users_total": users_total,
        "langfuse_host": config.LANGFUSE_HOST,
        "langfuse_project_url": _langfuse_project_url(),
    }


@api.get("/admin/queries")
async def admin_queries(limit: int = 25, _: Dict = Depends(require_admin)):
    rows = await db.query_logs.find({}, {"_id": 0}).sort("created_at", -1).to_list(min(limit, 100))
    project_url = _langfuse_project_url()
    for r in rows:
        if r.get("trace_id") and project_url:
            r["trace_url"] = f"{project_url}/traces/{r['trace_id']}"
    return {"queries": rows, "langfuse_project_url": project_url}


def _langfuse_project_url() -> Optional[str]:
    try:
        client = tracer.client
        if not client:
            return None
        url = client.get_trace_url(trace_id="placeholder")
        return url.rsplit("/traces/", 1)[0]
    except Exception:  # noqa: BLE001
        return None


@api.get("/admin/feedback")
async def admin_feedback(limit: int = 25, _: Dict = Depends(require_admin)):
    rows = await db.feedback.find({}, {"_id": 0}).sort("created_at", -1).to_list(min(limit, 100))
    return {"feedback": rows}


# ======================================================================
# assembly
# ======================================================================

app.include_router(api)

# map/image assets extracted from PDFs — binaries on disk, referenced by Chroma metadata
assets_root = config.ASSETS_DIR / "images"
assets_root.mkdir(parents=True, exist_ok=True)
app.mount("/api/assets", StaticFiles(directory=str(assets_root)), name="assets")

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get("CORS_ORIGINS", "*").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


def _warmup():
    """Load heavy models once per process, off the request path."""
    try:
        Embedder.load()
        Reranker.load()
        logger.info("Model warmup complete")
    except Exception as exc:  # noqa: BLE001
        logger.error("Model warmup failed: %s", exc)
    try:
        tracer.seed_prompts(LOCAL_PROMPTS)
    except Exception:  # noqa: BLE001
        pass


@app.on_event("startup")
async def startup():
    # idempotent admin seed
    existing = await db.users.find_one({"email": config.ADMIN_EMAIL.lower()})
    if not existing:
        doc = new_user_doc(config.ADMIN_EMAIL, "Administrator", config.ADMIN_PASSWORD, role="admin")
        await db.users.insert_one(doc)
        logger.info("Seeded admin account: %s", config.ADMIN_EMAIL)
    threading.Thread(target=_warmup, daemon=True).start()
    logger.info("%s v%s started (LLM=%s)", config.APP_NAME, config.APP_VERSION, config.LLM_PROVIDER)


@app.on_event("shutdown")
async def shutdown():
    tracer.flush()
    mongo_client.close()

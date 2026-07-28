"""The RAG-first pipeline — fully instrumented with Langfuse.

QUERY -> intent -> BGE-M3 embed -> Chroma retrieve (top-K candidates)
     -> BGE rerank (top-N) -> context build (dedupe/budget/sources)
     -> prompt build (Langfuse-managed prompts) -> LLM -> grounded answer
"""
import asyncio
import time
from typing import Dict, List, Optional

from app import config
from app.observability.langfuse_client import tracer
from app.rag import intent as intent_mod
from app.rag import prompts as prompts_mod
from app.rag.embeddings import Embedder
from app.rag.llm import get_llm
from app.rag.reranker import Reranker
from app.rag.vectorstore import ChromaStore

logger = config.get_logger("pipeline")

MAX_CONTEXT_CHARS = 9000

NO_DATA_MESSAGE = (
    "I couldn't find reliable information for that in the tourism knowledge base. "
    "This system currently has verified data for **Varanasi** — attractions, hotels, "
    "restaurants, festivals, travel tips, restrictions, emergency services and official "
    "tourism documents. Please ask about Varanasi, or rephrase your question."
)


def _build_context(docs: List[Dict]) -> (str, List[Dict], List[Dict]):
    """Dedupe, enforce budget, keep source refs and map assets."""
    seen_texts = set()
    parts, sources, assets = [], [], []
    used = 0
    for i, d in enumerate(docs):
        key = d["text"][:160]
        if key in seen_texts:
            continue
        seen_texts.add(key)
        if used + len(d["text"]) > MAX_CONTEXT_CHARS and parts:
            break
        used += len(d["text"])
        md = d["metadata"]
        label = f"[Source {len(sources) + 1}] ({md.get('category', 'unknown')} — {md.get('source', 'unknown')})"
        parts.append(f"{label}\n{d['text']}")
        sources.append(
            {
                "index": len(sources) + 1,
                "entity_name": md.get("entity_name", ""),
                "category": md.get("category", ""),
                "source": md.get("source", ""),
                "source_type": md.get("source_type", ""),
                "page_number": md.get("page_number"),
                "rerank_score": d.get("rerank_score"),
                "distance": d.get("distance"),
                "excerpt": d["text"][:320],
            }
        )
        if md.get("asset_path") and md["asset_path"] not in [a["asset_path"] for a in assets]:
            assets.append(
                {
                    "asset_path": md["asset_path"],
                    "url": f"/api/assets/{md['asset_path']}",
                    "title": md.get("entity_name", "Map"),
                    "page_number": md.get("page_number"),
                    "document_name": md.get("document_name", ""),
                }
            )
    return "\n\n".join(parts), sources, assets


class RAGPipeline:
    """Application-lifetime singleton orchestrating the full RAG flow."""

    async def run(
        self,
        query: str,
        mode: str = "qa",  # qa | recommendation | itinerary
        preferences: Optional[Dict] = None,
        user_id: str = "anonymous",
        session_id: Optional[str] = None,
        history: Optional[List[Dict]] = None,
        top_k: Optional[int] = None,
        final_k: Optional[int] = None,
    ) -> Dict:
        t0 = time.time()
        stage_latency: Dict[str, int] = {}

        top_k = top_k or (30 if mode == "itinerary" else config.RETRIEVAL_TOP_K)
        final_k = final_k or (10 if mode in ("itinerary", "recommendation") else config.RERANK_TOP_K)

        with tracer.observation(name=f"rag-{mode}", as_type="span", input={"query": query[:500], "mode": mode}) as root:
            with tracer.propagate(
                user_id=user_id,
                session_id=session_id,
                trace_name=f"rag-{mode}",
                tags=["rag", mode],
                metadata={"app": "ai-tourism", "provider": config.LLM_PROVIDER},
            ):
                trace_id = getattr(root, "trace_id", None)

                # 1 — query processing / intent routing
                ts = time.time()
                with tracer.observation(name="query_processing", as_type="span", input={"query": query[:300]}) as s:
                    detected = intent_mod.classify(query)
                    if mode == "recommendation":
                        detected = "recommendation"
                    elif mode == "itinerary":
                        detected = "itinerary"
                    where = intent_mod.build_where(detected)
                    s.update(output={"intent": detected, "filter": str(where)})
                stage_latency["query_processing_ms"] = int((time.time() - ts) * 1000)

                # 2 — BGE-M3 query embedding
                ts = time.time()
                with tracer.observation(name="embedding", as_type="embedding", metadata={"model": config.EMBEDDING_MODEL}) as s:
                    qvec = await asyncio.to_thread(Embedder.encode_query, query)
                    s.update(output={"dim": len(qvec)})
                stage_latency["embedding_ms"] = int((time.time() - ts) * 1000)

                # 3 — Chroma candidate retrieval
                ts = time.time()
                with tracer.observation(
                    name="retrieval", as_type="retriever", metadata={"backend": "chromadb", "top_k": top_k, "where": str(where)}
                ) as s:
                    candidates = await asyncio.to_thread(ChromaStore.query, qvec, top_k, where)
                    # map-intent: also fetch visual assets
                    if intent_mod.wants_map(query) and detected != "emergency":
                        extra = await asyncio.to_thread(ChromaStore.query, qvec, 3, {"content_type": "map"})
                        known = {d["id"] for d in candidates}
                        candidates += [d for d in extra if d["id"] not in known]
                    s.update(output={"candidates": len(candidates)})
                stage_latency["retrieval_ms"] = int((time.time() - ts) * 1000)

                if not candidates:
                    root.update(output={"answer": NO_DATA_MESSAGE, "grounded": False})
                    tracer.flush()
                    return {
                        "answer": NO_DATA_MESSAGE,
                        "sources": [],
                        "assets": [],
                        "retrieval": {"candidates": 0, "reranked": 0},
                        "intent": detected,
                        "trace_id": trace_id,
                        "latency_ms": int((time.time() - t0) * 1000),
                        "stage_latency": stage_latency,
                        "grounded": False,
                    }

                # 4 — cross-encoder reranking
                ts = time.time()
                with tracer.observation(name="reranking", as_type="span", metadata={"model": config.RERANKER_MODEL, "final_k": final_k}) as s:
                    reranked = await asyncio.to_thread(Reranker.rerank, query, candidates, final_k)
                    s.update(output={"kept": len(reranked), "top_score": reranked[0]["rerank_score"] if reranked else None})
                stage_latency["reranking_ms"] = int((time.time() - ts) * 1000)

                # 5 — context building
                ts = time.time()
                with tracer.observation(name="context_builder", as_type="span") as s:
                    context, sources, assets = _build_context(reranked)
                    s.update(output={"context_chars": len(context), "sources": len(sources), "assets": len(assets)})
                stage_latency["context_ms"] = int((time.time() - ts) * 1000)

                # 6 — prompt building (Langfuse-managed, local fallback)
                ts = time.time()
                with tracer.observation(name="prompt_builder", as_type="span", metadata={"prompt_name": prompts_mod.PROMPT_FOR_INTENT.get(detected, 'tourism-qa')}) as s:
                    system_prompt = await asyncio.to_thread(prompts_mod.get_system_prompt, detected)
                    user_prompt = prompts_mod.build_user_prompt(query, context, preferences, history)
                    s.update(output={"prompt_chars": len(system_prompt) + len(user_prompt)})
                stage_latency["prompt_ms"] = int((time.time() - ts) * 1000)

                # 7 — LLM generation
                ts = time.time()
                llm = get_llm()
                with tracer.observation(
                    name="llm_generation", as_type="generation", model=llm.model, input={"query": query[:300], "context_chars": len(context)}
                ) as g:
                    answer, usage = await llm.generate(system_prompt, user_prompt)
                    g.update(output=answer[:2000], metadata=usage)
                stage_latency["llm_ms"] = int((time.time() - ts) * 1000)

                root.update(output={"answer": answer[:1500], "sources": len(sources)})

        tracer.flush()
        return {
            "answer": answer,
            "sources": sources,
            "assets": assets,
            "retrieval": {"candidates": len(candidates), "reranked": len(reranked)},
            "intent": detected,
            "trace_id": trace_id,
            "latency_ms": int((time.time() - t0) * 1000),
            "stage_latency": stage_latency,
            "grounded": True,
        }


pipeline = RAGPipeline()


def build_recommendation_query(p: Dict) -> str:
    bits = [f"Best places to visit in {p.get('destination', 'Varanasi')}"]
    if p.get("interests"):
        bits.append(f"for interests: {', '.join(p['interests'])}")
    if p.get("budget"):
        bits.append(f"budget: {p['budget']}")
    if p.get("traveller_type"):
        bits.append(f"traveller type: {p['traveller_type']}")
    if p.get("accessibility"):
        bits.append(f"accessibility needs: {', '.join(p['accessibility'])}")
    return " | ".join(bits)


def build_itinerary_query(p: Dict) -> str:
    bits = [f"Plan a {p.get('days', 2)}-day trip itinerary in {p.get('destination', 'Varanasi')}"]
    if p.get("interests"):
        bits.append(f"interests: {', '.join(p['interests'])}")
    if p.get("budget"):
        bits.append(f"budget: {p['budget']}")
    if p.get("traveller_type"):
        bits.append(f"traveller type: {p['traveller_type']}")
    if p.get("accessibility"):
        bits.append(f"accessibility: {', '.join(p['accessibility'])}")
    if p.get("starting_point"):
        bits.append(f"starting from: {p['starting_point']}")
    return " | ".join(bits)

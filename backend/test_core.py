"""
CORE POC — AI Tourism RAG System
Tests ALL core integrations in isolation before app build:
  1. BGE-M3 embeddings (real model, CPU)
  2. ChromaDB persistent store — idempotent upsert + metadata-filtered query
  3. BGE cross-encoder reranker
  4. LLM generation (Emergent LLM key, modular provider)
  5. Langfuse trace with nested spans + flush (graceful degradation)
Run: cd /app/backend && python test_core.py
"""
import os
import sys
import time

from dotenv import load_dotenv

load_dotenv("/app/backend/.env")

RESULTS = {}


def report(name, ok, detail=""):
    RESULTS[name] = (ok, detail)
    print(f"{'PASS' if ok else 'FAIL'} | {name} | {detail}")


# ---------------------------------------------------------------
# Sample tourism docs (from real dataset style)
# ---------------------------------------------------------------
SAMPLE_DOCS = [
    {
        "id": "varanasi::attractions::VNS002",
        "text": "Kashi Vishwanath Temple is one of the twelve sacred Jyotirlingas dedicated to Lord Shiva. Located on the western bank of the Ganges in Varanasi, it is one of the holiest Hindu shrines, attracting millions of devotees annually. Opening hours: 03:00 to 23:00. Entry: Free (VIP darshan at extra cost). Estimated visit duration: 2 to 3 hours. Best time: October to March.",
        "metadata": {"city": "varanasi", "category": "attractions", "entity_name": "Kashi Vishwanath Temple", "source": "attractions.csv"},
    },
    {
        "id": "varanasi::attractions::VNS001",
        "text": "Dashashwamedh Ghat is the most famous and lively ghat on the River Ganges in Varanasi, renowned for its grand evening Ganga Aarti ritual conducted daily by priests. Free entry, open all day. Estimated visit: 2 hours.",
        "metadata": {"city": "varanasi", "category": "attractions", "entity_name": "Dashashwamedh Ghat", "source": "attractions.csv"},
    },
    {
        "id": "varanasi::faqs::Q1",
        "text": "Q: What is the best time to visit Varanasi? A: October to March offers pleasant weather ideal for ghat walks, boat rides and temple visits.",
        "metadata": {"city": "varanasi", "category": "faqs", "entity_name": "best time to visit", "source": "faqs.csv"},
    },
    {
        "id": "varanasi::hotels::H1",
        "text": "BrijRama Palace is a luxury heritage hotel at Darbhanga Ghat, Varanasi with river views. Budget category: Luxury. Approx price INR 15000+ per night. Near Dashashwamedh Ghat.",
        "metadata": {"city": "varanasi", "category": "hotels", "entity_name": "BrijRama Palace", "source": "hotels.csv"},
    },
]

QUERY = "Tell me about Kashi Vishwanath Temple timings"


def test_embeddings():
    from sentence_transformers import SentenceTransformer

    t0 = time.time()
    model = SentenceTransformer(os.environ["EMBEDDING_MODEL"], device=os.environ.get("EMBEDDING_DEVICE", "cpu"))
    load_s = time.time() - t0
    t0 = time.time()
    vecs = model.encode([d["text"] for d in SAMPLE_DOCS], normalize_embeddings=True, batch_size=8)
    embed_s = time.time() - t0
    qvec = model.encode([QUERY], normalize_embeddings=True)
    assert vecs.shape[0] == len(SAMPLE_DOCS) and vecs.shape[1] == 1024, f"bad shape {vecs.shape}"
    report("bge_m3_embeddings", True, f"dim=1024 load={load_s:.1f}s embed4docs={embed_s:.1f}s")
    return model, vecs, qvec


def test_chroma(vecs, qvec):
    import chromadb

    client = chromadb.PersistentClient(path=os.environ["CHROMA_PATH"])
    col = client.get_or_create_collection("poc_test", metadata={"hnsw:space": "cosine"})
    ids = [d["id"] for d in SAMPLE_DOCS]
    # upsert twice to test idempotency
    for _ in range(2):
        col.upsert(ids=ids, embeddings=vecs.tolist(), documents=[d["text"] for d in SAMPLE_DOCS], metadatas=[d["metadata"] for d in SAMPLE_DOCS])
    count = col.count()
    assert count == len(SAMPLE_DOCS), f"idempotency broken: count={count}"
    res = col.query(query_embeddings=qvec.tolist(), n_results=3, where={"city": "varanasi"})
    top_doc = res["metadatas"][0][0]["entity_name"]
    assert "Kashi" in top_doc, f"retrieval wrong top: {top_doc}"
    report("chromadb_persist_upsert_query", True, f"count={count} (idempotent), top='{top_doc}', dist={res['distances'][0][0]:.3f}")
    client.delete_collection("poc_test")
    return res


def test_reranker():
    from sentence_transformers import CrossEncoder

    t0 = time.time()
    reranker = CrossEncoder(os.environ["RERANKER_MODEL"], device="cpu")
    pairs = [(QUERY, d["text"]) for d in SAMPLE_DOCS]
    scores = reranker.predict(pairs)
    ranked = sorted(zip([d["metadata"]["entity_name"] for d in SAMPLE_DOCS], scores), key=lambda x: -x[1])
    assert "Kashi" in ranked[0][0], f"reranker wrong top: {ranked}"
    report("bge_reranker", True, f"top='{ranked[0][0]}' score={ranked[0][1]:.2f} took={time.time()-t0:.1f}s")
    return ranked


def test_llm():
    import asyncio
    from emergentintegrations.llm.chat import LlmChat, UserMessage

    context = "\n\n".join(d["text"] for d in SAMPLE_DOCS[:2])
    system = (
        "You are a grounded tourism assistant. Answer ONLY from the supplied context. "
        "Do not invent opening hours, prices or facts. If information is missing say so."
    )
    prompt = f"CONTEXT:\n{context}\n\nQUESTION: {QUERY}\n\nAnswer briefly with the timings from context."

    async def run():
        chat = LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id="poc-test", system_message=system).with_model("openai", os.environ.get("LLM_MODEL", "gpt-5.4"))
        return await chat.send_message(UserMessage(text=prompt))

    t0 = time.time()
    resp = asyncio.run(run())
    text = str(resp)
    assert "03:00" in text or "3:00" in text or "3 AM" in text.lower() or "23:00" in text, f"not grounded: {text[:200]}"
    report("llm_generation_grounded", True, f"latency={time.time()-t0:.1f}s answer='{text[:110]}...'")
    return text


def test_langfuse(answer):
    from langfuse import Langfuse, propagate_attributes

    lf = Langfuse(
        public_key=os.environ["LANGFUSE_PUBLIC_KEY"],
        secret_key=os.environ["LANGFUSE_SECRET_KEY"],
        host=os.environ.get("LANGFUSE_HOST", "https://cloud.langfuse.com"),
    )
    assert lf.auth_check(), "Langfuse auth failed"

    with lf.start_as_current_observation(name="poc-rag-request", as_type="span", input={"query": QUERY}) as root:
        with propagate_attributes(user_id="poc-tester", session_id="poc-session", tags=["poc", "rag"], trace_name="poc-rag-request", metadata={"env": "poc"}):
            trace_id = root.trace_id
            with lf.start_as_current_observation(name="embedding", as_type="embedding", metadata={"model": os.environ["EMBEDDING_MODEL"], "dim": 1024}) as s:
                s.update(output={"dim": 1024})
            with lf.start_as_current_observation(name="retrieval", as_type="retriever", metadata={"backend": "chromadb", "candidates": 4}) as s:
                s.update(output={"top": "Kashi Vishwanath Temple"})
            with lf.start_as_current_observation(name="reranking", as_type="span", metadata={"model": os.environ["RERANKER_MODEL"]}) as s:
                s.update(output={"final_k": 2})
            with lf.start_as_current_observation(name="llm_generation", as_type="generation", model=os.environ.get("LLM_MODEL", "gpt-5.4"), input={"query": QUERY}) as g:
                g.update(output=answer[:300])
            root.update(output={"answer": answer[:200]})

    lf.create_score(trace_id=trace_id, name="poc_user_feedback", value=1, data_type="NUMERIC")
    lf.flush()
    report("langfuse_trace_spans_score", True, f"trace_id={trace_id} flushed to cloud")
    return trace_id


def main():
    print("=" * 70)
    print("CORE POC — AI Tourism RAG")
    print("=" * 70)
    answer = "n/a"
    try:
        model, vecs, qvec = test_embeddings()
    except Exception as e:
        report("bge_m3_embeddings", False, str(e)[:200])
        sys.exit(1)
    try:
        test_chroma(vecs, qvec)
    except Exception as e:
        report("chromadb_persist_upsert_query", False, str(e)[:200])
    try:
        test_reranker()
    except Exception as e:
        report("bge_reranker", False, str(e)[:200])
    try:
        answer = test_llm()
    except Exception as e:
        report("llm_generation_grounded", False, str(e)[:300])
    try:
        test_langfuse(answer)
    except Exception as e:
        report("langfuse_trace_spans_score", False, str(e)[:300])

    print("=" * 70)
    failed = [k for k, (ok, _) in RESULTS.items() if not ok]
    print(f"SUMMARY: {len(RESULTS) - len(failed)}/{len(RESULTS)} passed" + (f" | FAILED: {failed}" if failed else " | ALL CORE COMPONENTS WORKING"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

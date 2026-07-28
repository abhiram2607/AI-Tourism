"""Terminal RAG chat — test the full pipeline without any frontend.

Usage:
    cd /app/backend
    python -m app.terminal.chat            # normal mode
    python -m app.terminal.chat --debug    # show retrieval/rerank details
"""
import asyncio
import sys

from app.rag.pipeline import pipeline
from app.rag.vectorstore import ChromaStore


BANNER = r"""
==========================================================
   AI TOURISM RAG — Terminal Chat (Varanasi knowledge)
   BGE-M3 -> ChromaDB -> BGE Reranker -> LLM (grounded)
==========================================================
Type your question, or 'exit' to quit.
"""


async def main():
    debug = "--debug" in sys.argv
    print(BANNER)
    print(f"Knowledge base documents: {ChromaStore.count()}")
    if debug:
        print("[debug mode ON — retrieval details will be shown]\n")
    while True:
        try:
            q = input("\nAsk: > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not q or q.lower() in ("exit", "quit"):
            break
        print("\n... running RAG pipeline (embed -> retrieve -> rerank -> prompt -> LLM) ...\n")
        result = await pipeline.run(query=q, mode="qa", user_id="terminal-user")
        print("-" * 60)
        print(result["answer"])
        print("-" * 60)
        print(f"intent={result['intent']}  candidates={result['retrieval']['candidates']}  "
              f"reranked={result['retrieval']['reranked']}  latency={result['latency_ms']}ms")
        if result.get("trace_id"):
            print(f"langfuse trace_id: {result['trace_id']}")
        if result["sources"]:
            print("\nSources:")
            for s in result["sources"][:6]:
                print(f"  [{s['index']}] {s['entity_name']} ({s['category']} — {s['source']})")
        if debug:
            print("\n[debug] stage latency:", result["stage_latency"])
            for s in result["sources"]:
                print(f"  [debug] rerank={s.get('rerank_score')} dist={s.get('distance')} :: {s['excerpt'][:100]}")


if __name__ == "__main__":
    asyncio.run(main())

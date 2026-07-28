"""ChromaDB abstraction — the ONLY store for tourism knowledge.

Design decision: ONE well-designed collection ('tourism_knowledge') with
strong metadata (city, category, entity_name, source_type, ...) instead of
many collections. This enables cross-dataset semantic retrieval (e.g. an
itinerary needs attractions + restaurants + tips together) while metadata
filters still allow precise category-scoped search.
"""
import threading
from collections import Counter
from typing import Dict, List, Optional

from app import config

logger = config.get_logger("vectorstore")


class ChromaStore:
    _client = None
    _lock = threading.Lock()

    @classmethod
    def client(cls):
        if cls._client is None:
            with cls._lock:
                if cls._client is None:
                    import chromadb

                    cls._client = chromadb.PersistentClient(path=config.CHROMA_PATH)
                    logger.info("Chroma persistent client ready at %s", config.CHROMA_PATH)
        return cls._client

    @classmethod
    def collection(cls):
        return cls.client().get_or_create_collection(
            config.CHROMA_COLLECTION,
            metadata={"hnsw:space": "cosine"},
        )

    # ---------------- write ----------------
    @classmethod
    def upsert(cls, ids: List[str], embeddings: List[List[float]], documents: List[str], metadatas: List[Dict]):
        """Idempotent write — deterministic ids mean re-ingestion never duplicates."""
        col = cls.collection()
        col.upsert(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)

    @classmethod
    def reset(cls):
        try:
            cls.client().delete_collection(config.CHROMA_COLLECTION)
            logger.info("Collection %s deleted", config.CHROMA_COLLECTION)
        except Exception:  # noqa: BLE001
            pass

    # ---------------- read ----------------
    @classmethod
    def query(cls, query_embedding: List[float], n_results: int, where: Optional[Dict] = None) -> List[Dict]:
        col = cls.collection()
        if col.count() == 0:
            return []
        res = col.query(
            query_embeddings=[query_embedding],
            n_results=min(max(1, n_results), col.count()),
            where=where or None,
        )
        docs = []
        for i in range(len(res["ids"][0])):
            docs.append(
                {
                    "id": res["ids"][0][i],
                    "text": res["documents"][0][i],
                    "metadata": res["metadatas"][0][i] or {},
                    "distance": round(float(res["distances"][0][i]), 4),
                }
            )
        return docs

    @classmethod
    def count(cls) -> int:
        try:
            return cls.collection().count()
        except Exception:  # noqa: BLE001
            return 0

    @classmethod
    def stats(cls) -> Dict:
        """Collection statistics for the admin dashboard."""
        col = cls.collection()
        total = col.count()
        by_category: Counter = Counter()
        by_source_type: Counter = Counter()
        if total:
            got = col.get(include=["metadatas"])
            for md in got["metadatas"]:
                by_category[md.get("category", "unknown")] += 1
                by_source_type[md.get("source_type", "unknown")] += 1
        return {
            "collection": config.CHROMA_COLLECTION,
            "total_documents": total,
            "by_category": dict(by_category.most_common()),
            "by_source_type": dict(by_source_type.most_common()),
        }

    @classmethod
    def health(cls) -> str:
        try:
            cls.collection().count()
            return "healthy"
        except Exception:  # noqa: BLE001
            return "unreachable"

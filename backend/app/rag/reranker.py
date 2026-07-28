"""BGE cross-encoder reranker singleton."""
import threading
from typing import Dict, List

from app import config

logger = config.get_logger("reranker")


class Reranker:
    _model = None
    _lock = threading.Lock()

    @classmethod
    def is_ready(cls) -> bool:
        return cls._model is not None

    @classmethod
    def load(cls):
        if cls._model is not None:
            return cls._model
        with cls._lock:
            if cls._model is None:
                logger.info("Loading reranker %s ...", config.RERANKER_MODEL)
                from sentence_transformers import CrossEncoder

                cls._model = CrossEncoder(config.RERANKER_MODEL, device=config.EMBEDDING_DEVICE)
                logger.info("Reranker ready")
        return cls._model

    @classmethod
    def rerank(cls, query: str, docs: List[Dict], top_k: int) -> List[Dict]:
        """Score (query, doc) pairs with the cross-encoder and keep the best top_k.

        Each doc dict must contain a 'text' key; a 'rerank_score' is added.
        """
        if not docs:
            return []
        model = cls.load()
        pairs = [(query, d["text"]) for d in docs]
        scores = model.predict(pairs)
        for d, s in zip(docs, scores):
            d["rerank_score"] = round(float(s), 4)
        ranked = sorted(docs, key=lambda d: -d["rerank_score"])
        return ranked[: max(1, top_k)]

"""BGE-M3 embedding singleton — loaded once per process, reused everywhere."""
import threading
from typing import List

from app import config

logger = config.get_logger("embeddings")


class Embedder:
    _model = None
    _lock = threading.Lock()
    _loading = False

    @classmethod
    def is_ready(cls) -> bool:
        return cls._model is not None

    @classmethod
    def is_loading(cls) -> bool:
        return cls._loading

    @classmethod
    def load(cls):
        if cls._model is not None:
            return cls._model
        with cls._lock:
            if cls._model is None:
                cls._loading = True
                logger.info("Loading embedding model %s on %s ...", config.EMBEDDING_MODEL, config.EMBEDDING_DEVICE)
                from sentence_transformers import SentenceTransformer

                cls._model = SentenceTransformer(config.EMBEDDING_MODEL, device=config.EMBEDDING_DEVICE)
                cls._loading = False
                logger.info("Embedding model ready (dim=%s)", cls._model.get_sentence_embedding_dimension())
        return cls._model

    @classmethod
    def encode_documents(cls, texts: List[str]) -> List[List[float]]:
        model = cls.load()
        vecs = model.encode(
            texts,
            normalize_embeddings=True,
            batch_size=config.EMBEDDING_BATCH_SIZE,
            show_progress_bar=False,
        )
        return vecs.tolist()

    @classmethod
    def encode_query(cls, text: str) -> List[float]:
        model = cls.load()
        vec = model.encode([text], normalize_embeddings=True, show_progress_bar=False)
        return vec[0].tolist()

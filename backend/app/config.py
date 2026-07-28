"""Central configuration — all values environment-driven."""
import logging
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

# ---------------- App ----------------
APP_NAME = "AI Tourism Recommendation & Itinerary Planner"
APP_VERSION = "2.0.0"
DEBUG = os.environ.get("DEBUG", "false").lower() == "true"

# ---------------- Mongo (app data ONLY — never tourism knowledge) ----------------
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "test_database")

# ---------------- ChromaDB (tourism knowledge ONLY) ----------------
CHROMA_PATH = os.environ.get("CHROMA_PATH", str(ROOT_DIR / "storage" / "chroma"))
CHROMA_COLLECTION = os.environ.get("CHROMA_COLLECTION", "tourism_knowledge")

# ---------------- Data / assets ----------------
DATA_DIR = Path(os.environ.get("DATA_DIR", str(ROOT_DIR / "data")))
ASSETS_DIR = Path(os.environ.get("ASSETS_DIR", str(ROOT_DIR / "storage" / "assets")))
PROCESSED_DIR = DATA_DIR / "processed"
PDF_DIR = DATA_DIR / "pdf"

# ---------------- Embeddings ----------------
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "BAAI/bge-m3")
EMBEDDING_DEVICE = os.environ.get("EMBEDDING_DEVICE", "cpu")
EMBEDDING_BATCH_SIZE = int(os.environ.get("EMBEDDING_BATCH_SIZE", "16"))

# ---------------- Reranker ----------------
RERANKER_MODEL = os.environ.get("RERANKER_MODEL", "BAAI/bge-reranker-base")
RETRIEVAL_TOP_K = int(os.environ.get("RETRIEVAL_TOP_K", "20"))
RERANK_TOP_K = int(os.environ.get("RERANK_TOP_K", "6"))

# ---------------- Chunking ----------------
CHUNK_SIZE = int(os.environ.get("CHUNK_SIZE", "900"))
CHUNK_OVERLAP = int(os.environ.get("CHUNK_OVERLAP", "150"))

# ---------------- LLM ----------------
LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "emergent")  # emergent | ollama
EMERGENT_LLM_KEY = os.environ.get("EMERGENT_LLM_KEY", "")
LLM_MODEL = os.environ.get("LLM_MODEL", "gpt-5.4")
LLM_TEMPERATURE = float(os.environ.get("LLM_TEMPERATURE", "0.3"))
LLM_MAX_TOKENS = int(os.environ.get("LLM_MAX_TOKENS", "3000"))
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:7b")

# ---------------- Langfuse ----------------
LANGFUSE_PUBLIC_KEY = os.environ.get("LANGFUSE_PUBLIC_KEY", "")
LANGFUSE_SECRET_KEY = os.environ.get("LANGFUSE_SECRET_KEY", "")
LANGFUSE_HOST = os.environ.get("LANGFUSE_HOST", "https://cloud.langfuse.com")
LANGFUSE_ENV = os.environ.get("LANGFUSE_TRACING_ENVIRONMENT", "production")

# ---------------- Auth ----------------
JWT_SECRET = os.environ.get("JWT_SECRET", "change-me")
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_HOURS = int(os.environ.get("JWT_EXPIRY_HOURS", "72"))
ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@tourism.ai")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Admin@123")

DEFAULT_CITY = "varanasi"


def get_logger(name: str) -> logging.Logger:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    return logging.getLogger(name)

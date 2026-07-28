"""Langfuse observability layer with graceful degradation.

If Langfuse keys are missing or the service is unreachable, every call
becomes a silent no-op — application requests are NEVER broken by
observability failures.
"""
import contextlib
from typing import Any, Dict, List, Optional

from app import config

logger = config.get_logger("observability")

_client = None
_client_initialized = False


class NoopSpan:
    """Fallback span used when Langfuse is unavailable."""

    trace_id: Optional[str] = None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def update(self, **kwargs):
        pass


def get_langfuse():
    """Lazily initialise the Langfuse client (singleton)."""
    global _client, _client_initialized
    if _client_initialized:
        return _client
    _client_initialized = True
    if not (config.LANGFUSE_PUBLIC_KEY and config.LANGFUSE_SECRET_KEY):
        logger.warning("Langfuse keys not configured — observability disabled")
        return None
    try:
        from langfuse import Langfuse

        _client = Langfuse(
            public_key=config.LANGFUSE_PUBLIC_KEY,
            secret_key=config.LANGFUSE_SECRET_KEY,
            host=config.LANGFUSE_HOST,
            environment=config.LANGFUSE_ENV,
        )
        logger.info("Langfuse client initialised (host=%s)", config.LANGFUSE_HOST)
    except Exception as exc:  # noqa: BLE001
        logger.error("Langfuse init failed — continuing without observability: %s", exc)
        _client = None
    return _client


class Tracer:
    """Thin abstraction over Langfuse used across the RAG pipeline."""

    @property
    def client(self):
        return get_langfuse()

    # ---------------- spans ----------------
    def observation(self, name: str, as_type: str = "span", **kwargs):
        client = self.client
        if not client:
            return NoopSpan()
        try:
            return client.start_as_current_observation(name=name, as_type=as_type, **kwargs)
        except Exception:  # noqa: BLE001
            return NoopSpan()

    def propagate(self, **kwargs):
        """Propagate trace attributes (user_id, session_id, tags...)."""
        if not self.client:
            return contextlib.nullcontext()
        try:
            from langfuse import propagate_attributes

            return propagate_attributes(**kwargs)
        except Exception:  # noqa: BLE001
            return contextlib.nullcontext()

    # ---------------- scores ----------------
    def score(self, trace_id: str, name: str, value: float, data_type: str = "NUMERIC", comment: Optional[str] = None):
        client = self.client
        if not client or not trace_id:
            return
        try:
            client.create_score(trace_id=trace_id, name=name, value=value, data_type=data_type, comment=comment)
            client.flush()
        except Exception as exc:  # noqa: BLE001
            logger.warning("Langfuse score failed: %s", exc)

    # ---------------- prompt management ----------------
    def get_prompt_text(self, name: str, fallback: str) -> str:
        """Fetch a managed prompt from Langfuse; fall back to the local template."""
        client = self.client
        if not client:
            return fallback
        try:
            prompt = client.get_prompt(name, cache_ttl_seconds=300)
            text = getattr(prompt, "prompt", None)
            if isinstance(text, str) and text.strip():
                return text
        except Exception:  # noqa: BLE001
            # Prompt not in Langfuse yet — try to seed it once so the team
            # can manage/version it in the Langfuse UI going forward.
            try:
                client.create_prompt(name=name, prompt=fallback, type="text", labels=["production"])
                logger.info("Seeded prompt '%s' into Langfuse prompt management", name)
            except Exception:  # noqa: BLE001
                pass
        return fallback

    def seed_prompts(self, prompts: Dict[str, str]):
        """Push local prompts to Langfuse Prompt Management if missing."""
        client = self.client
        if not client:
            return
        for name, text in prompts.items():
            try:
                client.get_prompt(name, cache_ttl_seconds=300)
            except Exception:  # noqa: BLE001
                try:
                    client.create_prompt(name=name, prompt=text, type="text", labels=["production"])
                    logger.info("Seeded Langfuse prompt: %s", name)
                except Exception as exc:  # noqa: BLE001
                    logger.warning("Could not seed prompt %s: %s", name, exc)

    # ---------------- lifecycle ----------------
    def flush(self):
        client = self.client
        if not client:
            return
        try:
            client.flush()
        except Exception:  # noqa: BLE001
            pass

    def health(self) -> str:
        client = self.client
        if not client:
            return "disabled"
        try:
            return "healthy" if client.auth_check() else "unauthorized"
        except Exception:  # noqa: BLE001
            return "unreachable"


tracer = Tracer()

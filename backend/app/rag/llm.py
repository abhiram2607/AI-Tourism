"""Modular LLM layer.

Providers:
- EmergentProvider : Emergent LLM key (OpenAI/Anthropic/Gemini) — used in cloud preview
- OllamaProvider   : Qwen 2.5 via local Ollama — switch with LLM_PROVIDER=ollama on your laptop

Swapping providers is purely an .env change; the RAG pipeline is provider-agnostic.
"""
import uuid
from abc import ABC, abstractmethod
from typing import Tuple

import httpx

from app import config

logger = config.get_logger("llm")


class LLMProvider(ABC):
    name: str = "base"
    model: str = ""

    @abstractmethod
    async def generate(self, system_prompt: str, user_prompt: str) -> Tuple[str, dict]:
        """Return (text, usage)."""

    @abstractmethod
    async def health(self) -> str:
        ...


class EmergentProvider(LLMProvider):
    name = "emergent"

    def __init__(self):
        if not config.EMERGENT_LLM_KEY:
            raise ValueError("EMERGENT_LLM_KEY missing")
        self.model = config.LLM_MODEL

    async def generate(self, system_prompt: str, user_prompt: str) -> Tuple[str, dict]:
        from emergentintegrations.llm.chat import LlmChat, UserMessage

        chat = (
            LlmChat(
                api_key=config.EMERGENT_LLM_KEY,
                session_id=f"rag-{uuid.uuid4().hex[:10]}",
                system_message=system_prompt,
            ).with_model("openai", self.model)
        )
        last_err = None
        for attempt in range(2):  # one retry
            try:
                resp = await chat.send_message(UserMessage(text=user_prompt))
                return str(resp), {"model": self.model, "provider": self.name}
            except Exception as exc:  # noqa: BLE001
                last_err = exc
                logger.warning("LLM attempt %s failed: %s", attempt + 1, exc)
        raise RuntimeError(f"LLM generation failed: {last_err}")

    async def health(self) -> str:
        return "healthy" if config.EMERGENT_LLM_KEY else "unconfigured"


class OllamaProvider(LLMProvider):
    """Qwen 2.5 (or any model) served by a local/remote Ollama instance."""

    name = "ollama"

    def __init__(self):
        self.base_url = config.OLLAMA_BASE_URL.rstrip("/")
        self.model = config.OLLAMA_MODEL

    async def generate(self, system_prompt: str, user_prompt: str) -> Tuple[str, dict]:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
            "options": {"temperature": config.LLM_TEMPERATURE, "num_predict": config.LLM_MAX_TOKENS},
        }
        last_err = None
        for attempt in range(2):
            try:
                async with httpx.AsyncClient(timeout=180) as client:
                    r = await client.post(f"{self.base_url}/api/chat", json=payload)
                    r.raise_for_status()
                    data = r.json()
                    text = data.get("message", {}).get("content", "")
                    usage = {
                        "model": self.model,
                        "provider": self.name,
                        "prompt_tokens": data.get("prompt_eval_count"),
                        "completion_tokens": data.get("eval_count"),
                    }
                    return text, usage
            except Exception as exc:  # noqa: BLE001
                last_err = exc
                logger.warning("Ollama attempt %s failed: %s", attempt + 1, exc)
        raise RuntimeError(f"Ollama generation failed: {last_err}")

    async def health(self) -> str:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                r = await client.get(f"{self.base_url}/api/tags")
                return "healthy" if r.status_code == 200 else "degraded"
        except Exception:  # noqa: BLE001
            return "unreachable"


_provider = None


def get_llm() -> LLMProvider:
    global _provider
    if _provider is None:
        if config.LLM_PROVIDER.lower() == "ollama":
            _provider = OllamaProvider()
        else:
            _provider = EmergentProvider()
        logger.info("LLM provider: %s (model=%s)", _provider.name, _provider.model)
    return _provider

"""Embedding and LLM providers. 'mock' is deterministic and offline; 'openai_compatible'
calls any OpenAI-style /embeddings and /chat/completions endpoint."""
import hashlib
import math
import re
from typing import Protocol

import httpx

from app.core.config import get_settings


class EmbeddingProvider(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...


class LLMProvider(Protocol):
    def complete(self, system: str, user: str) -> str: ...


_TOKEN = re.compile(r"[a-z0-9]+")


class MockEmbeddingProvider:
    """Hashed bag-of-words vectors, L2-normalized. Lexical, not semantic: for development and tests."""

    def __init__(self, dim: int):
        self.dim = dim

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._one(t) for t in texts]

    def _one(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        for token in _TOKEN.findall(text.lower()):
            h = int(hashlib.md5(token.encode()).hexdigest(), 16)
            vec[h % self.dim] += 1.0  # unsigned counts: no shared tokens gives zero similarity
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]


class OpenAICompatibleEmbeddings:
    def __init__(self, base_url: str, api_key: str, model: str, dim: int):
        self.base_url, self.api_key, self.model, self.dim = base_url.rstrip("/"), api_key, model, dim

    def embed(self, texts: list[str]) -> list[list[float]]:
        resp = httpx.post(
            f"{self.base_url}/embeddings",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"model": self.model, "input": texts},
            timeout=60,
        )
        resp.raise_for_status()
        data = sorted(resp.json()["data"], key=lambda d: d["index"])
        return [d["embedding"][: self.dim] for d in data]


class MockLLMProvider:
    """Extractive stand-in for development and tests: quotes the first sentence of each
    supplied passage with its citation label. No model is involved."""

    _BLOCK = re.compile(r'<document label="([^"]+)"[^>]*>\n(.*?)\n</document>', re.S)

    def complete(self, system: str, user: str) -> str:
        lines = ["[Development mode: no LLM configured. Extractive answer from retrieved passages.]"]
        for label, body in self._BLOCK.findall(user):
            first = re.split(r"(?<=[.!?])\s+", body.strip(), maxsplit=1)[0]
            lines.append(f"- {first} [{label}]")
        return "\n".join(lines)


class OpenAICompatibleLLM:
    def __init__(self, base_url: str, api_key: str, model: str):
        self.base_url, self.api_key, self.model = base_url.rstrip("/"), api_key, model

    def complete(self, system: str, user: str) -> str:
        resp = httpx.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "model": self.model,
                "temperature": 0.1,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            },
            timeout=120,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]


def get_embedding_provider() -> EmbeddingProvider:
    s = get_settings()
    if s.embedding_provider == "openai_compatible":
        return OpenAICompatibleEmbeddings(s.llm_base_url, s.llm_api_key, s.embedding_model, s.embedding_dim)
    return MockEmbeddingProvider(s.embedding_dim)


def get_llm_provider() -> LLMProvider:
    s = get_settings()
    if s.llm_provider == "openai_compatible":
        return OpenAICompatibleLLM(s.llm_base_url, s.llm_api_key, s.llm_model)
    return MockLLMProvider()

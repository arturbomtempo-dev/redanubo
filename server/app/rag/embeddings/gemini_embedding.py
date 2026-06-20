"""Gemini embedding provider via REST API.

Uses ``text-embedding-004`` (768 dims, multilingual, free tier: 1500 req/day).
No local model is loaded — every call hits the Gemini embedding endpoint,
so this provider works on any RAM-constrained deployment.
"""

from __future__ import annotations

import httpx

from app.core.config import settings

_BASE_URL = 'https://generativelanguage.googleapis.com/v1beta'
_TIMEOUT = 30


class GeminiEmbeddingProvider:
    dimension = 768  # text-embedding-004 output size

    def __init__(
        self,
        model_name: str = 'text-embedding-004',
        api_key: str | None = None,
    ) -> None:
        self.model_name = model_name
        self.api_key = api_key or settings.gemini_api_key

    def _embed(self, texts: list[str], task_type: str) -> list[list[float]]:
        url = (
            f'{_BASE_URL}/models/{self.model_name}'
            f':embedContent?key={self.api_key}'
        )
        vectors: list[list[float]] = []
        for text in texts:
            body = {
                'model': f'models/{self.model_name}',
                'content': {'parts': [{'text': text}]},
                'taskType': task_type,
            }
            response = httpx.post(url, json=body, timeout=_TIMEOUT)
            response.raise_for_status()
            vectors.append(response.json()['embedding']['values'])
        return vectors

    def embed_query(self, text: str) -> list[float]:
        return self._embed([text], 'RETRIEVAL_QUERY')[0]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        return self._embed(texts, 'RETRIEVAL_DOCUMENT')

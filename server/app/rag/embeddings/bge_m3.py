"""Local BGE-m3 embedding provider (sentence-transformers).

Free, offline, multilingual (strong PT), 8192-token context (a whole essay
fits), 1024-dim. The model is loaded lazily and once, on first use.
"""

from __future__ import annotations

import threading


class BgeM3EmbeddingProvider:
    dimension = 1024

    def __init__(self, model_name: str = 'BAAI/bge-m3') -> None:
        self.model_name = model_name
        self._model = None
        self._lock = threading.Lock()

    def _ensure_model(self):
        if self._model is None:
            with self._lock:
                if self._model is None:
                    from sentence_transformers import SentenceTransformer

                    self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed_query(self, text: str) -> list[float]:
        model = self._ensure_model()
        vector = model.encode([text], normalize_embeddings=True)[0]
        return vector.tolist()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        model = self._ensure_model()
        vectors = model.encode(list(texts), normalize_embeddings=True)
        return [vector.tolist() for vector in vectors]

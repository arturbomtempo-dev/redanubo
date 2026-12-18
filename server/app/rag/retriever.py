from __future__ import annotations

from app.rag.interfaces import EmbeddingProvider, RetrievedReference, VectorStore
from app.rag.theme_key import normalize_theme


class Retriever:
    def __init__(
        self,
        embedder: EmbeddingProvider,
        store: VectorStore,
        top_k: int = 3,
        score_floor: float = 0.5,
    ) -> None:
        self.embedder = embedder
        self.store = store
        self.top_k = top_k
        self.score_floor = score_floor

    def retrieve(
        self,
        essay_text: str,
        theme: str | None,
        exclude_ids: list[str] | None = None,
    ) -> list[RetrievedReference]:
        theme_key = normalize_theme(theme)
        if not theme_key or not essay_text or not essay_text.strip():
            return []

        vector = self.embedder.embed_query(essay_text)
        return self.store.search(
            vector=vector,
            theme_key=theme_key,
            k=self.top_k,
            score_floor=self.score_floor,
            exclude_ids=exclude_ids or [],
        )

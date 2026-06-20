"""Builds the concrete RAG stack from settings.

Backends are imported lazily so the app stays importable (and the heavy
sentence-transformers/qdrant-client deps stay unloaded) when RAG is disabled.
To add a backend, register it here and document the new setting value in
``HANDOFF_RAG.md``.
"""

from __future__ import annotations

import logging

from app.core.config import Settings, settings
from app.rag.interfaces import EmbeddingProvider, VectorStore
from app.rag.retriever import Retriever

logger = logging.getLogger(__name__)


def build_embedding_provider(config: Settings) -> EmbeddingProvider:
    provider = config.rag_embedding_provider.strip().lower()
    if provider == 'gemini':
        from app.rag.embeddings.gemini_embedding import GeminiEmbeddingProvider

        return GeminiEmbeddingProvider(model_name=config.rag_embedding_model)
    if provider in ('bge-m3', 'bge_m3', 'local', 'sentence-transformers'):
        from app.rag.embeddings.bge_m3 import BgeM3EmbeddingProvider

        return BgeM3EmbeddingProvider(model_name=config.rag_embedding_model)
    raise ValueError(f'Unknown rag_embedding_provider: {config.rag_embedding_provider}')


def build_vector_store(config: Settings) -> VectorStore:
    store = config.rag_vector_store.strip().lower()
    if store == 'qdrant':
        from app.rag.vectorstores.qdrant_store import QdrantVectorStore

        return QdrantVectorStore(
            host=config.qdrant_host,
            port=config.qdrant_port,
            collection=config.qdrant_collection,
            url=config.qdrant_url,
            api_key=config.qdrant_api_key,
        )
    raise ValueError(f'Unknown rag_vector_store: {config.rag_vector_store}')


def build_retriever(config: Settings = settings) -> Retriever | None:
    """Return a ready Retriever, or None if RAG is off or unavailable.

    Never raises: any backend failure degrades gracefully to no-RAG grading.
    """
    if not config.rag_enabled:
        return None
    try:
        embedder = build_embedding_provider(config)
        store = build_vector_store(config)
        return Retriever(
            embedder=embedder,
            store=store,
            top_k=config.rag_top_k,
            score_floor=config.rag_score_floor,
        )
    except Exception as exc:  # noqa: BLE001 - degrade gracefully
        logger.warning('RAG retriever unavailable, grading without it: %s', exc)
        return None

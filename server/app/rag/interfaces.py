"""Portability contract for the RAG layer.

These types are the seam the client implements against. Adding a new vector
store means writing a class that satisfies ``VectorStore``; a new embedding
model means a class that satisfies ``EmbeddingProvider``. Nothing here imports
a concrete backend, so the contract stays neutral.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

from pydantic import BaseModel, Field

COMPETENCY_CODES: tuple[str, ...] = ('C1', 'C2', 'C3', 'C4', 'C5')


@dataclass
class ReferenceRecord:
    """A human-graded reference essay as it enters the vector index."""

    essay_id: str
    theme: str
    theme_key: str
    essay_text: str
    scores: dict[str, int | None] = field(default_factory=dict)
    justifications: dict[str, str] = field(default_factory=dict)
    source_filename: str = ''


class RetrievedReference(BaseModel):
    """A reference essay returned from the index (payload, no vector).

    Flows into the internal ``CompetencyEvaluationRequest.rag_references``
    property and is rendered into the prompt by ``rag.formatting``.
    """

    essay_id: str
    similarity: float = 0.0
    theme: str = ''
    scores: dict[str, int | None] = Field(default_factory=dict)
    justifications: dict[str, str] = Field(default_factory=dict)
    essay_snippet: str = ''


@runtime_checkable
class EmbeddingProvider(Protocol):
    """Turns text into vectors. Swap this to change the embedding model."""

    dimension: int

    def embed_query(self, text: str) -> list[float]:
        """Embed a single query (the essay being graded)."""
        ...

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Embed reference essays for ingestion."""
        ...


@runtime_checkable
class VectorStore(Protocol):
    """Stores reference vectors + payload and searches by similarity.

    Swap this to change the vector database. ``search`` filters by
    ``theme_key`` (a hard pre-filter) before ranking by similarity.
    """

    def ensure_collection(self, dimension: int, distance: str = 'cosine') -> None:
        """Create the collection/index if it does not exist."""
        ...

    def upsert(
        self, records: list[ReferenceRecord], vectors: list[list[float]]
    ) -> None:
        """Insert or update reference records with their (parallel) vectors."""
        ...

    def search(
        self,
        vector: list[float],
        theme_key: str,
        k: int,
        score_floor: float,
        exclude_ids: list[str] | None = None,
    ) -> list[RetrievedReference]:
        """Return up to ``k`` same-theme references above ``score_floor``."""
        ...

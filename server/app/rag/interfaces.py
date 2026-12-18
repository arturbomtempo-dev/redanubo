from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

from pydantic import BaseModel, Field

COMPETENCY_CODES: tuple[str, ...] = ('C1', 'C2', 'C3', 'C4', 'C5')


@dataclass
class ReferenceRecord:
    essay_id: str
    theme: str
    theme_key: str
    essay_text: str
    scores: dict[str, int | None] = field(default_factory=dict)
    justifications: dict[str, str] = field(default_factory=dict)
    source_filename: str = ''


class RetrievedReference(BaseModel):
    essay_id: str
    similarity: float = 0.0
    theme: str = ''
    scores: dict[str, int | None] = Field(default_factory=dict)
    justifications: dict[str, str] = Field(default_factory=dict)
    essay_snippet: str = ''


@runtime_checkable
class EmbeddingProvider(Protocol):
    dimension: int

    def embed_query(self, text: str) -> list[float]: ...

    def embed_documents(self, texts: list[str]) -> list[list[float]]: ...


@runtime_checkable
class VectorStore(Protocol):
    def ensure_collection(self, dimension: int, distance: str = 'cosine') -> None: ...

    def upsert(
        self, records: list[ReferenceRecord], vectors: list[list[float]]
    ) -> None: ...

    def search(
        self,
        vector: list[float],
        theme_key: str,
        k: int,
        score_floor: float,
        exclude_ids: list[str] | None = None,
    ) -> list[RetrievedReference]: ...

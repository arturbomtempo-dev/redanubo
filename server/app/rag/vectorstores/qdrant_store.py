"""Qdrant-backed vector store.

Hard-filters by ``theme_key`` (an indexed keyword payload) before ranking by
cosine similarity, and supports excluding ids (leave-one-out for benchmarks).
"""

from __future__ import annotations

import uuid

from app.rag.interfaces import ReferenceRecord, RetrievedReference

_SNIPPET_CHARS = 280

_DISTANCES = {
    'cosine': 'Cosine',
    'dot': 'Dot',
    'euclid': 'Euclid',
}


def _to_point_id(essay_id: str) -> str:
    try:
        return str(uuid.UUID(essay_id))
    except ValueError:
        return str(uuid.uuid5(uuid.NAMESPACE_URL, essay_id))


class QdrantVectorStore:
    def __init__(
        self,
        host: str = 'localhost',
        port: int = 6333,
        collection: str = 'redacoes_referencia',
        url: str | None = None,
        api_key: str | None = None,
    ) -> None:
        from qdrant_client import QdrantClient

        self.collection = collection
        if url:
            self.client = QdrantClient(url=url, api_key=api_key)
        else:
            self.client = QdrantClient(host=host, port=port)

    def ensure_collection(self, dimension: int, distance: str = 'cosine') -> None:
        from qdrant_client import models

        distance_enum = models.Distance[_DISTANCES[distance.lower()].upper()]
        if not self.client.collection_exists(self.collection):
            self.client.create_collection(
                collection_name=self.collection,
                vectors_config=models.VectorParams(
                    size=dimension, distance=distance_enum
                ),
            )
        try:
            self.client.create_payload_index(
                collection_name=self.collection,
                field_name='theme_key',
                field_schema=models.PayloadSchemaType.KEYWORD,
            )
        except Exception:  # noqa: BLE001 - index may already exist
            pass

    def upsert(
        self, records: list[ReferenceRecord], vectors: list[list[float]]
    ) -> None:
        from qdrant_client import models

        points = [
            models.PointStruct(
                id=_to_point_id(record.essay_id),
                vector=vector,
                payload={
                    'essay_id': record.essay_id,
                    'theme': record.theme,
                    'theme_key': record.theme_key,
                    'essay_snippet': record.essay_text[:_SNIPPET_CHARS],
                    'scores': record.scores,
                    'justifications': record.justifications,
                    'source_filename': record.source_filename,
                },
            )
            for record, vector in zip(records, vectors, strict=False)
        ]
        if points:
            self.client.upsert(collection_name=self.collection, points=points)

    def search(
        self,
        vector: list[float],
        theme_key: str,
        k: int,
        score_floor: float,
        exclude_ids: list[str] | None = None,
    ) -> list[RetrievedReference]:
        from qdrant_client import models

        must = [
            models.FieldCondition(
                key='theme_key', match=models.MatchValue(value=theme_key)
            )
        ]
        must_not = []
        if exclude_ids:
            must_not.append(
                models.FieldCondition(
                    key='essay_id', match=models.MatchAny(any=list(exclude_ids))
                )
            )

        response = self.client.query_points(
            collection_name=self.collection,
            query=vector,
            query_filter=models.Filter(must=must, must_not=must_not or None),
            limit=k,
            score_threshold=score_floor,
            with_payload=True,
        )

        results: list[RetrievedReference] = []
        for hit in response.points:
            payload = hit.payload or {}
            results.append(
                RetrievedReference(
                    essay_id=payload.get('essay_id', ''),
                    similarity=float(hit.score),
                    theme=payload.get('theme', ''),
                    scores=payload.get('scores') or {},
                    justifications=payload.get('justifications') or {},
                    essay_snippet=payload.get('essay_snippet', ''),
                )
            )
        return results

    def count(self) -> int:
        return self.client.count(collection_name=self.collection).count

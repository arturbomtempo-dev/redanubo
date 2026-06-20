"""Portable Retrieval-Augmented Generation layer for essay grading.

The vector store and embedding model are hidden behind the Protocols in
``interfaces``. Concrete implementations are selected at runtime by ``factory``
from application settings, so the client can swap either one without touching
the competency agents. See ``HANDOFF_RAG.md`` for the swap procedure.
"""

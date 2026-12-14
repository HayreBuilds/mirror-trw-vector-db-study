"""Adapter registry. An adapter translates one run request into one system API."""

from __future__ import annotations

from typing import Any


def build_adapter(system: str, config: dict[str, Any], dataset: dict[str, Any]):
    system = system.lower()
    if system in {"faiss", "faiss-flat"}:
        from .faiss_adapter import FaissAdapter

        return FaissAdapter(config, dataset)
    if system in {"pgvector", "postgres", "postgresql"}:
        from .pgvector_adapter import PgvectorAdapter

        return PgvectorAdapter(config, dataset)
    if system == "qdrant":
        from .qdrant_adapter import QdrantAdapter

        return QdrantAdapter(config, dataset)
    if system in {"mongodb", "mongo"}:
        from .mongodb_adapter import MongoAdapter

        return MongoAdapter(config, dataset)
    raise ValueError(f"unknown system {system!r}; add an adapter in benchmark/adapters/")

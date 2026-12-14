"""Qdrant adapter (v1.20.x)."""

from __future__ import annotations

import os
import time
from typing import Any

import numpy as np

DEFAULT_URL = "http://localhost:6333"
COLLECTION = "trw_items"


class QdrantAdapter:
    def __init__(self, config: dict[str, Any], dataset: dict[str, Any]):
        self.config = config
        self.dataset = dataset
        self.dim = int(dataset["dim"])
        self.metric = dataset["metric"]
        self.index_name = config.get("index", "hnsw")
        self.batch_size = int(config.get("batch_size", 1000))
        self.client = None
        self.build_seconds = 0.0
        self.ingest_seconds = 0.0
        self.size_bytes = 0

    def _distance(self):
        from qdrant_client.models import Distance  # type: ignore

        return {
            "l2": Distance.EUCLID,
            "cosine": Distance.COSINE,
            "ip": Distance.DOT,
        }[self.metric]

    def build(self, base: np.ndarray) -> None:
        try:
            from qdrant_client import QdrantClient  # type: ignore
            from qdrant_client.models import HnswConfigDiff, VectorParams  # type: ignore
        except ImportError as exc:  # pragma: no cover
            raise SystemExit("qdrant-client is not installed. See benchmark/requirements.txt") from exc

        url = os.environ.get("QDRANT_URL", DEFAULT_URL)
        self.client = QdrantClient(url=url, timeout=120)
        params = self.config.get("params", {})
        self.client.recreate_collection(
            collection_name=COLLECTION,
            vectors_config=VectorParams(size=self.dim, distance=self._distance()),
            hnsw_config=HnswConfigDiff(
                m=int(params.get("m", 16)),
                ef_construct=int(params.get("ef_construct", 64)),
            ),
        )
        started = time.perf_counter()
        for start in range(0, len(base), self.batch_size):
            chunk = base[start:start + self.batch_size]
            self.client.upsert(
                collection_name=COLLECTION,
                points=[
                    {"id": int(start + i), "vector": vector.tolist()}
                    for i, vector in enumerate(chunk)
                ],
                wait=True,
            )
        self.ingest_seconds = time.perf_counter() - started
        self.build_seconds = self.ingest_seconds  # Qdrant indexes during upsert
        self._measure_size()

    def _measure_size(self) -> None:
        assert self.client is not None
        try:
            info = self.client.get_collection(COLLECTION)
            # The client does not expose on-disk bytes in all versions; leave 0 rather than guess.
            self.size_bytes = int(getattr(info, "disk_data_size", 0) or 0)
        except Exception:
            self.size_bytes = 0

    def search(self, query: np.ndarray, k: int, params: dict[str, Any]) -> list[int]:
        assert self.client is not None
        from qdrant_client.models import SearchParams  # type: ignore

        search_params = SearchParams(hnsw_ef=int(params.get("hnsw_ef", 160)))
        vector = query.tolist()
        try:
            response = self.client.query_points(
                collection_name=COLLECTION,
                query=vector,
                limit=k,
                search_params=search_params,
            )
            points = response.points
        except AttributeError:  # older client
            points = self.client.search(
                collection_name=COLLECTION,
                query_vector=vector,
                limit=k,
                search_params=search_params,
            )
        return [int(point.id) for point in points]

    def close(self) -> None:
        if self.client is not None:
            self.client.close()
            self.client = None

    def metadata(self) -> dict[str, Any]:
        version = "unknown"
        if self.client is not None:
            try:
                version = self.client.info().version
            except Exception:
                pass
        return {
            "system_version": f"Qdrant {version}",
            "index_build_s": round(self.build_seconds, 3),
            "ingestion_s": round(self.ingest_seconds, 3),
            "index_size_bytes": self.size_bytes,
            "collection": COLLECTION,
        }

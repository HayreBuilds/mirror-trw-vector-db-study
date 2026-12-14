"""FAISS adapter. This is a library baseline, not a database."""

from __future__ import annotations

import tempfile
import time
from pathlib import Path
from typing import Any

import numpy as np


class FaissAdapter:
    def __init__(self, config: dict[str, Any], dataset: dict[str, Any]):
        self.config = config
        self.dataset = dataset
        self.dim = int(dataset["dim"])
        self.metric = dataset["metric"]
        self.index_name = config.get("index", "hnsw")
        self.index = None
        self.build_seconds = 0.0
        self.size_bytes = 0
        self._tmpdir: tempfile.TemporaryDirectory | None = None

    def _normalized(self, vectors: np.ndarray) -> np.ndarray:
        if self.metric != "cosine":
            return np.ascontiguousarray(vectors, dtype=np.float32)
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        return np.ascontiguousarray(vectors / np.maximum(norms, 1e-12), dtype=np.float32)

    def build(self, base: np.ndarray) -> None:
        try:
            import faiss  # type: ignore
        except ImportError as exc:  # pragma: no cover
            raise SystemExit("faiss is not installed. `pip install -r benchmark/requirements.txt`") from exc

        base = self._normalized(base)
        params = self.config.get("params", {})
        started = time.perf_counter()
        if self.index_name in {"flat", "exact", "indexflat"}:
            index = faiss.IndexFlatL2(self.dim) if self.metric == "l2" else faiss.IndexFlatIP(self.dim)
        elif self.index_name == "hnsw":
            m = int(params.get("M", 16))
            metric = faiss.METRIC_L2 if self.metric == "l2" else faiss.METRIC_INNER_PRODUCT
            index = faiss.IndexHNSWFlat(self.dim, m, metric)
            index.hnsw.efConstruction = int(params.get("efConstruction", 64))
        elif self.index_name in {"ivf", "ivfpq"}:
            quantizer = faiss.IndexFlatL2(self.dim)
            nlist = int(params.get("nlist", 1024))
            if self.index_name == "ivfpq":
                m = int(params.get("m", 16))
                nbits = int(params.get("nbits", 8))
                index = faiss.IndexIVFPQ(quantizer, self.dim, nlist, m, nbits)
            else:
                index = faiss.IndexIVFFlat(quantizer, self.dim, nlist)
            index.train(base)
            index.nprobe = int(params.get("nprobe", 8))
        else:
            raise ValueError(f"unsupported FAISS index {self.index_name!r}")

        index.add(base)
        self.build_seconds = time.perf_counter() - started
        self.index = index
        self._measure_size()

    def _measure_size(self) -> None:
        import faiss  # type: ignore

        self._tmpdir = tempfile.TemporaryDirectory(prefix="trw-faiss-")
        path = Path(self._tmpdir.name) / "index.faiss"
        faiss.write_index(self.index, str(path))
        self.size_bytes = path.stat().st_size

    def search(self, query: np.ndarray, k: int, params: dict[str, Any]) -> list[int]:
        assert self.index is not None
        if self.index_name == "hnsw":
            self.index.hnsw.efSearch = int(params.get("efSearch", 160))
        if self.index_name in {"ivf", "ivfpq"}:
            self.index.nprobe = int(params.get("nprobe", 8))
        vector = self._normalized(query.reshape(1, -1))
        _, ids = self.index.search(vector, k)
        return [int(i) for i in ids[0] if i >= 0]

    def close(self) -> None:
        if self._tmpdir is not None:
            self._tmpdir.cleanup()
            self._tmpdir = None

    def metadata(self) -> dict[str, Any]:
        return {
            "system_version": _faiss_version(),
            "index_build_s": round(self.build_seconds, 3),
            "index_size_bytes": self.size_bytes,
            "persistence": "none — library baseline",
        }


def _faiss_version() -> str:
    try:
        import faiss  # type: ignore

        return getattr(faiss, "__version__", "unknown")
    except ImportError:  # pragma: no cover
        return "not installed"

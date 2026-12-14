"""Dataset loaders. Data lives outside the repository (see data/README.md)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from common import DEFAULT_DATA_DIR, exact_topk, read_fvecs, read_ivecs


def _find(root: Path, *names: str) -> Path:
    for name in names:
        for candidate in (root / name, root / "sift" / name):
            if candidate.exists():
                return candidate
    raise FileNotFoundError(f"none of {names} found under {root}")


def load_sift1m(data_dir: str | Path | None = None, limit: int | None = None,
                query_limit: int | None = None, k: int = 100) -> dict[str, Any]:
    root = Path(data_dir or DEFAULT_DATA_DIR) / "sift1m"
    if not root.exists():
        raise FileNotFoundError(
            f"SIFT1M not found at {root}. Run `python scripts/download_data.py --dataset sift1m` "
            "or set TRW_DATA_DIR."
        )
    base = read_fvecs(_find(root, "sift_base.fvecs"))
    queries = read_fvecs(_find(root, "sift_query.fvecs"))
    gt_path = root / "sift_groundtruth.ivecs"
    ground_truth = read_ivecs(gt_path) if gt_path.exists() else None

    if limit is not None and limit < len(base):
        base = base[:limit]
        ground_truth = None  # the official GT is for the full base set
    if query_limit is not None and query_limit < len(queries):
        queries = queries[:query_limit]
        if ground_truth is not None:
            ground_truth = ground_truth[:query_limit]

    if ground_truth is None:
        ground_truth = exact_topk(base, queries, k=min(k, len(base)), metric="l2")

    return {
        "name": "sift1m" if limit in (None, 1_000_000) else f"sift1m-{len(base)}",
        "base": base.astype(np.float32, copy=False),
        "queries": queries.astype(np.float32, copy=False),
        "ground_truth": ground_truth.astype(np.int32, copy=False),
        "metric": "l2",
        "dim": int(base.shape[1]),
        "ids": np.arange(len(base), dtype=np.int64),
    }


def load_msmarco(data_dir: str | Path | None = None, limit: int | None = None,
                 query_limit: int | None = None, k: int = 100) -> dict[str, Any]:
    root = Path(data_dir or DEFAULT_DATA_DIR) / "msmarco-50k"
    base_path = root / "embeddings.npy"
    query_path = root / "queries.npy"
    gt_path = root / "groundtruth.npy"
    if not base_path.exists() or not query_path.exists():
        raise FileNotFoundError(
            f"MS MARCO embeddings not found under {root}. This workload is conditional (D-008); "
            "see data/README.md."
        )
    base = np.load(base_path)
    queries = np.load(query_path)
    if limit is not None:
        base = base[:limit]
    if query_limit is not None:
        queries = queries[:query_limit]
    if gt_path.exists() and limit is None and query_limit is None:
        ground_truth = np.load(gt_path)
    else:
        ground_truth = exact_topk(base, queries, k=min(k, len(base)), metric="cosine")
    ids_path = root / "passage_ids.npy"
    ids = np.load(ids_path) if ids_path.exists() else np.arange(len(base), dtype=np.int64)
    return {
        "name": "msmarco-50k" if limit is None else f"msmarco-{len(base)}",
        "base": base.astype(np.float32, copy=False),
        "queries": queries.astype(np.float32, copy=False),
        "ground_truth": ground_truth.astype(np.int32, copy=False),
        "metric": "cosine",
        "dim": int(base.shape[1]),
        "ids": ids[: len(base)],
    }


def load_dataset(name: str, data_dir: str | Path | None = None, limit: int | None = None,
                 query_limit: int | None = None, k: int = 100) -> dict[str, Any]:
    normalized = name.lower()
    if normalized.startswith("sift"):
        return load_sift1m(data_dir, limit, query_limit, k)
    if normalized.startswith("msmarco"):
        return load_msmarco(data_dir, limit, query_limit, k)
    raise ValueError(f"unknown dataset {name!r}")

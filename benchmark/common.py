"""Shared benchmark utilities: config, data formats, run IDs, metrics, JSONL."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import platform
import socket
import subprocess
from pathlib import Path
from typing import Any, Iterable

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = Path(os.environ.get("TRW_DATA_DIR", ROOT.parent / "trw-data"))


def load_config(path: str | Path) -> dict[str, Any]:
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    if path.suffix in {".json"}:
        return json.loads(text)
    try:
        import yaml  # type: ignore
    except ImportError as exc:  # pragma: no cover
        raise SystemExit(
            "PyYAML is required for YAML configs. Install benchmark/requirements.txt "
            "or use a .json config."
        ) from exc
    data = yaml.safe_load(text)
    if not isinstance(data, dict):
        raise SystemExit(f"{path}: config must be a mapping")
    return data


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def run_id(system: str, dataset: str, index: str, rep: int) -> str:
    stamp = utc_now().strftime("%Y-%m-%dT%H-%M")
    safe = lambda value: "".join(c if c.isalnum() or c in "-_" else "-" for c in value)
    return f"{stamp}_{safe(system)}_{safe(dataset)}_{safe(index)}_r{rep}"


def config_hash(config: dict[str, Any]) -> str:
    blob = json.dumps(config, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(blob).hexdigest()[:16]


def sha256_file(path: str | Path, chunk: int = 1 << 20) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while block := handle.read(chunk):
            digest.update(block)
    return digest.hexdigest()


def read_fvecs(path: str | Path) -> np.ndarray:
    """Read a .fvecs file (int32 dim, then float32 values) into a 2-D array."""
    raw = np.fromfile(path, dtype=np.int32)
    if raw.size == 0:
        raise ValueError(f"{path}: empty")
    dim = int(raw[0])
    if dim <= 0 or raw.size % (dim + 1) != 0:
        raise ValueError(f"{path}: not a valid .fvecs file (dim={dim}, ints={raw.size})")
    records = raw.reshape(-1, dim + 1)
    if not np.all(records[:, 0] == dim):
        raise ValueError(f"{path}: inconsistent dimension header")
    return records[:, 1:].view(np.float32).copy()


def read_ivecs(path: str | Path) -> np.ndarray:
    """Read a .ivecs file (int32 dim, then int32 values) into a 2-D array."""
    raw = np.fromfile(path, dtype=np.int32)
    if raw.size == 0:
        raise ValueError(f"{path}: empty")
    dim = int(raw[0])
    if dim <= 0 or raw.size % (dim + 1) != 0:
        raise ValueError(f"{path}: not a valid .ivecs file (dim={dim}, ints={raw.size})")
    records = raw.reshape(-1, dim + 1)
    if not np.all(records[:, 0] == dim):
        raise ValueError(f"{path}: inconsistent dimension header")
    return records[:, 1:].copy()


def recall_at_k(result: Iterable[int], truth: Iterable[int], k: int) -> float:
    result_set = set(int(x) for x in list(result)[:k])
    truth_set = set(int(x) for x in list(truth)[:k])
    if k <= 0:
        return 0.0
    return len(result_set & truth_set) / k


def exact_topk(base: np.ndarray, queries: np.ndarray, k: int, metric: str = "l2",
               batch: int = 256) -> np.ndarray:
    """Exact top-k for small/medium subsets. Returns int32 ids, shape (nq, k)."""
    base = np.ascontiguousarray(base, dtype=np.float32)
    queries = np.ascontiguousarray(queries, dtype=np.float32)
    if metric == "cosine":
        base = base / np.maximum(np.linalg.norm(base, axis=1, keepdims=True), 1e-12)
        queries = queries / np.maximum(np.linalg.norm(queries, axis=1, keepdims=True), 1e-12)
    out = np.empty((len(queries), k), dtype=np.int32)
    for start in range(0, len(queries), batch):
        chunk = queries[start:start + batch]
        if metric == "ip":
            scores = chunk @ base.T
            idx = np.argpartition(-scores, kth=k - 1, axis=1)[:, :k]
        else:
            # ||q - x||^2 = ||q||^2 + ||x||^2 - 2 q·x; ranking by -2 q·x + ||x||^2
            scores = chunk @ base.T
            if metric == "l2":
                scores = -2.0 * scores + np.sum(base * base, axis=1)[None, :]
            idx = np.argpartition(scores, kth=k - 1, axis=1)[:, :k]
        out[start:start + len(chunk)] = idx
    return out


def percentile(values: list[float], q: float) -> float:
    if not values:
        return float("nan")
    return float(np.percentile(np.asarray(values, dtype=np.float64), q))


def host_info() -> dict[str, Any]:
    return {
        "hostname": socket.gethostname(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "python": platform.python_version(),
        "cpu_count": os.cpu_count(),
        "git_commit": _git_commit(),
    }


def _git_commit() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()
    except Exception:
        return "unknown"


def jsonl_write(handle, row: dict[str, Any]) -> None:
    handle.write(json.dumps(row, separators=(",", ":"), default=_json_default) + "\n")


def _json_default(value: Any) -> Any:
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    raise TypeError(f"not JSON serialisable: {type(value)!r}")


def ensure_dir(path: str | Path) -> Path:
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def index_size_bytes(path: str | Path) -> int:
    path = Path(path)
    if path.is_file():
        return path.stat().st_size
    if path.is_dir():
        return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())
    return 0

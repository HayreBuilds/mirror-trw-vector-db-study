#!/usr/bin/env python3
"""Download and verify the datasets. Data stays outside the repository.

Usage:
    python scripts/download_data.py --dataset sift1m
    python scripts/download_data.py --dataset sift1m --dest ~/trw-data

SIFT1M is downloaded from the official TEXMEX FTP location and extracted with a
path-traversal guard. MS MARCO is not auto-downloaded: its terms and the subset
definition must be recorded first (see data/README.md).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import struct
import sys
import tarfile
import urllib.request
from pathlib import Path

SIFT_URL = "ftp://ftp.irisa.fr/local/texmex/corpus/sift.tar.gz"
DEFAULT_DEST = Path(os.environ.get("TRW_DATA_DIR", Path.home() / "trw-data"))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while block := handle.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def safe_extract(archive: Path, target: Path) -> None:
    target = target.resolve()
    with tarfile.open(archive, "r:gz") as tar:
        for member in tar.getmembers():
            destination = (target / member.name).resolve()
            if not str(destination).startswith(str(target) + os.sep):
                raise SystemExit(f"refusing unsafe path in archive: {member.name}")
        tar.extractall(target)


def fvec_count(path: Path) -> tuple[int, int]:
    with path.open("rb") as handle:
        header = handle.read(4)
        if len(header) < 4:
            return 0, 0
        dim = struct.unpack("<i", header)[0]
    size = path.stat().st_size
    if dim <= 0:
        return 0, 0
    return size // (4 * (dim + 1)), dim


def download(url: str, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(target.suffix + ".part")
    print(f"Downloading {url}")
    print(f"        -> {target}")
    with urllib.request.urlopen(url, timeout=120) as response, partial.open("wb") as handle:
        shutil.copyfileobj(response, handle, length=1 << 20)
    partial.replace(target)


def sift(dest: Path, force: bool) -> int:
    root = dest / "sift1m"
    root.mkdir(parents=True, exist_ok=True)
    base = root / "sift_base.fvecs"
    if base.exists() and not force:
        print(f"SIFT1M already present at {root}")
    else:
        archive = root / "sift.tar.gz"
        if not archive.exists() or force:
            download(SIFT_URL, archive)
        safe_extract(archive, root)
        # The archive extracts into sift/; move the four files up one level.
        nested = root / "sift"
        if nested.is_dir():
            for item in nested.iterdir():
                target = root / item.name
                if target.exists():
                    target.unlink()
                item.replace(target)
            nested.rmdir()

    required = {
        "base": root / "sift_base.fvecs",
        "query": root / "sift_query.fvecs",
        "learn": root / "sift_learn.fvecs",
        "groundtruth": root / "sift_groundtruth.ivecs",
    }
    missing = [name for name, path in required.items() if not path.exists()]
    if missing:
        print(f"error: missing {missing} after extraction", file=sys.stderr)
        return 1

    n_base, dim = fvec_count(required["base"])
    n_query, qdim = fvec_count(required["query"])
    print(f"base: {n_base:,} × {dim}-d")
    print(f"query: {n_query:,} × {qdim}-d")
    if n_base != 1_000_000 or n_query != 10_000 or dim != 128:
        print("error: unexpected SIFT1M shape; do not benchmark this file", file=sys.stderr)
        return 1

    checksums = {}
    for name, path in required.items():
        checksums[name] = {"file": path.name, "bytes": path.stat().st_size, "sha256": sha256(path)}
    (root / "dataset.json").write_text(json.dumps(checksums, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {root / 'dataset.json'} — copy the hashes into data/README.md (T-006).")
    return 0


def msmarco(dest: Path) -> int:
    root = dest / "msmarco-50k"
    root.mkdir(parents=True, exist_ok=True)
    print("MS MARCO is conditional and is not auto-downloaded.")
    print("Record the terms, the passage ID list and the query sample first (T-033).")
    print(f"Expected artifacts under {root}:")
    print("  embeddings.npy  queries.npy  passage_ids.npy  groundtruth.npy")
    print("Then run: python scripts/make_ground_truth.py --dataset msmarco-50k")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Download and verify project datasets.")
    parser.add_argument("--dataset", choices=["sift1m", "msmarco-50k", "all"], default="sift1m")
    parser.add_argument("--dest", default=str(DEFAULT_DEST))
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    dest = Path(args.dest).expanduser().resolve()
    print(f"Data directory: {dest}")
    if args.dataset in {"sift1m", "all"}:
        code = sift(dest, args.force)
        if code:
            return code
    if args.dataset in {"msmarco-50k", "all"}:
        code = msmarco(dest)
        if code:
            return code
    print("Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

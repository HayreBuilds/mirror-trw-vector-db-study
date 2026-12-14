#!/usr/bin/env python3
"""Read immutable raw JSONL runs and produce processed tables.

Raw is never modified. If a processed table disagrees with a raw file, the raw
file wins. Missing/failed runs stay visible as failed rows.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        while block := handle.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def read_run(path: Path) -> dict:
    header = footer = None
    latencies: list[float] = []
    recalls: list[float] = []
    errors = 0
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            kind = row.get("type")
            if kind == "header":
                header = row
            elif kind == "footer":
                footer = row
            elif kind == "query":
                if row.get("error"):
                    errors += 1
                else:
                    latencies.append(float(row["latency_ms"]))
                    if row.get("recall_at_k") is not None:
                        recalls.append(float(row["recall_at_k"]))
    if not header:
        return {"run_id": path.stem, "status": "invalid", "reason": "missing header", "path": str(path)}
    status = "valid" if footer else "incomplete"
    return {
        "run_id": header.get("run_id", path.stem),
        "dataset": header.get("dataset", ""),
        "system": header.get("system", ""),
        "index": header.get("index", ""),
        "k": header.get("k", ""),
        "params": json.dumps(header.get("params", {}), sort_keys=True, separators=(",", ":")),
        "queries": header.get("queries", ""),
        "repetition": header.get("repetition", ""),
        "system_version": header.get("system_version", ""),
        "config_hash": header.get("config_hash", ""),
        "status": status,
        "failed_queries": errors,
        "recall_mean": round(float(np.mean(recalls)), 6) if recalls else "",
        "latency_p50_ms": round(float(np.percentile(latencies, 50)), 3) if latencies else "",
        "latency_p95_ms": round(float(np.percentile(latencies, 95)), 3) if latencies else "",
        "latency_p99_ms": round(float(np.percentile(latencies, 99)), 3) if latencies else "",
        "qps": footer.get("qps", "") if footer else "",
        "index_build_s": footer.get("index_build_s", "") if footer else "",
        "ingestion_s": footer.get("ingestion_s", "") if footer else "",
        "index_size_bytes": footer.get("index_size_bytes", "") if footer else "",
        "peak_rss_bytes": footer.get("peak_rss_bytes", "") if footer else "",
        "path": str(path.relative_to(ROOT)),
    }


def aggregate(runs: list[dict]) -> list[dict]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for run in runs:
        if run.get("status") != "valid":
            continue
        groups[(run["dataset"], run["system"], run["index"], run["k"], run["params"])].append(run)
    rows = []
    for (dataset, system, index, k, params), items in sorted(groups.items()):
        recalls = [float(x["recall_mean"]) for x in items if x["recall_mean"] != ""]
        p50 = [float(x["latency_p50_ms"]) for x in items if x["latency_p50_ms"] != ""]
        p95 = [float(x["latency_p95_ms"]) for x in items if x["latency_p95_ms"] != ""]
        qps = [float(x["qps"]) for x in items if x["qps"] != ""]
        rows.append(
            {
                "dataset": dataset,
                "system": system,
                "index": index,
                "k": k,
                "params": params,
                "runs": len(items),
                "recall_mean": round(statistics.mean(recalls), 6) if recalls else "",
                "recall_min": round(min(recalls), 6) if recalls else "",
                "recall_max": round(max(recalls), 6) if recalls else "",
                "latency_p50_ms": round(statistics.median(p50), 3) if p50 else "",
                "latency_p95_ms": round(statistics.median(p95), 3) if p95 else "",
                "qps_mean": round(statistics.mean(qps), 3) if qps else "",
                "index_build_s": round(statistics.median([float(x["index_build_s"]) for x in items
                                                          if x["index_build_s"] != ""]), 3)
                if any(x["index_build_s"] != "" for x in items) else "",
                "index_size_bytes": max([int(x["index_size_bytes"]) for x in items
                                         if x["index_size_bytes"] not in ("", None)], default=""),
                "peak_rss_bytes": max([int(x["peak_rss_bytes"]) for x in items
                                       if x["peak_rss_bytes"] not in ("", None)], default=""),
            }
        )
    return rows


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description="Process raw benchmark runs.")
    parser.add_argument("--raw", default=str(ROOT / "results/raw"))
    parser.add_argument("--out", default=str(ROOT / "results/processed"))
    args = parser.parse_args()
    raw = Path(args.raw)
    out = Path(args.out)
    files = sorted(raw.glob("*.jsonl"))
    if not files:
        print(f"No raw runs in {raw}. Nothing to process (this is not an error).")
        return 0
    runs = [read_run(path) for path in files]
    write_csv(out / "runs.csv", runs)
    main_rows = aggregate(runs)
    write_csv(out / "main.csv", main_rows)
    manifest = {
        "raw_files": len(files),
        "valid_runs": sum(1 for run in runs if run.get("status") == "valid"),
        "invalid_or_incomplete": sum(1 for run in runs if run.get("status") != "valid"),
        "inputs": {path.name: digest(path) for path in files},
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out / 'runs.csv'} ({len(runs)} runs)")
    print(f"Wrote {out / 'main.csv'} ({len(main_rows)} aggregates)")
    print(f"Wrote {out / 'manifest.json'}")
    if manifest["invalid_or_incomplete"]:
        print(f"WARNING: {manifest['invalid_or_incomplete']} run(s) are incomplete or invalid; see runs.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())

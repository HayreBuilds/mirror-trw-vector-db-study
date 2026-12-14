#!/usr/bin/env python3
"""Run one benchmark configuration and write immutable JSONL to results/raw/.

Example:
    python benchmark/run.py --config benchmark/configs/sift1m-faiss-hnsw.yaml

The adapter owns the system call; this file owns timing, warm-up, repetitions,
run IDs, recall and the raw log.
"""

from __future__ import annotations

import argparse
import json
import resource
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from adapters import build_adapter  # noqa: E402
from common import (  # noqa: E402
    DEFAULT_DATA_DIR,
    ROOT,
    config_hash,
    ensure_dir,
    host_info,
    jsonl_write,
    load_config,
    percentile,
    recall_at_k,
    run_id,
)
from datasets import load_dataset  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run one vector-search benchmark configuration.")
    parser.add_argument("--config", required=True, help="YAML/JSON config")
    parser.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR))
    parser.add_argument("--output-dir", default=str(ROOT / "results" / "raw"))
    parser.add_argument("--limit", type=int, default=None, help="limit base vectors")
    parser.add_argument("--queries", type=int, default=None, help="limit measured queries")
    parser.add_argument("--repetitions", type=int, default=None)
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config = load_config(args.config)
    system = str(config.get("system", "")).strip()
    dataset_name = str(config.get("dataset", "")).strip()
    index_name = str(config.get("index", "hnsw")).strip()
    if not system or not dataset_name:
        raise SystemExit("config needs `system` and `dataset`")

    k = int(config.get("k", 10))
    limit = args.limit if args.limit is not None else config.get("limit")
    query_limit = args.queries if args.queries is not None else config.get("queries")
    repetitions = args.repetitions if args.repetitions is not None else int(config.get("repetitions", 3))
    warmup = int(config.get("warmup", 100))
    seed = int(config.get("seed", 42))

    print(f"Loading {dataset_name} from {args.data_dir} …")
    dataset = load_dataset(dataset_name, args.data_dir, limit=limit, query_limit=query_limit, k=k)
    base = dataset["base"]
    queries = dataset["queries"]
    ground_truth = dataset["ground_truth"]
    dataset_label = dataset["name"]
    print(f"  base={base.shape}, queries={queries.shape}, gt={ground_truth.shape}, metric={dataset['metric']}")

    if query_limit is not None and query_limit < len(queries):
        queries = queries[:query_limit]
    n_measured = min(int(config.get("measured_queries", len(queries))), len(queries))
    rng = np.random.default_rng(seed)
    if n_measured < len(queries):
        chosen = np.sort(rng.choice(len(queries), size=n_measured, replace=False))
    else:
        chosen = np.arange(len(queries))

    if args.dry_run:
        print(f"Would run {system}/{index_name} on {dataset_label}, k={k}, "
              f"{n_measured} queries, {repetitions} repetitions, warmup={warmup}.")
        return 0

    adapter = build_adapter(system, config, dataset)
    print(f"Building {system} index {index_name} on {len(base):,} vectors …")
    adapter.build(base)
    meta = adapter.metadata()
    print(f"  build={meta.get('index_build_s')}s size={meta.get('index_size_bytes')}B version={meta.get('system_version')}")

    output_dir = ensure_dir(args.output_dir)
    corr = config_hash(config)

    # Warm-up is outside every timed repetition.
    if warmup:
        for query_index in chosen[: min(warmup, len(chosen))]:
            adapter.search(queries[query_index], k, config.get("params", {}))

    for rep in range(1, repetitions + 1):
        rid = run_id(system, dataset_label, index_name, rep)
        path = output_dir / f"{rid}.jsonl"
        if path.exists():
            raise SystemExit(f"refusing to overwrite immutable raw result: {path}")

        header = {
            "type": "header",
            "run_id": rid,
            "system": system,
            "system_version": meta.get("system_version", "unknown"),
            "dataset": dataset_label,
            "n_base": int(len(base)),
            "dim": int(dataset["dim"]),
            "metric": dataset["metric"],
            "index": index_name,
            "params": config.get("params", {}),
            "k": k,
            "queries": int(len(chosen)),
            "warmup": int(min(warmup, len(chosen))),
            "repetition": rep,
            "seed": seed,
            "config_hash": corr,
            "config_file": str(args.config),
            "host": host_info(),
            "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        latencies: list[float] = []
        recalls: list[float] = []
        failures = 0
        started = time.perf_counter()
        with path.open("w", encoding="utf-8") as handle:
            jsonl_write(handle, header)
            for query_index in chosen:
                try:
                    tick = time.perf_counter_ns()
                    result = adapter.search(queries[query_index], k, config.get("params", {}))
                    elapsed_ms = (time.perf_counter_ns() - tick) / 1_000_000
                    truth = ground_truth[query_index][:k]
                    score = recall_at_k(result, truth, k)
                    latencies.append(elapsed_ms)
                    recalls.append(score)
                    jsonl_write(
                        handle,
                        {
                            "type": "query",
                            "run_id": rid,
                            "query_id": int(query_index),
                            "latency_ms": round(elapsed_ms, 6),
                            "result_ids": result,
                            "recall_at_k": round(score, 6),
                            "error": None,
                        },
                    )
                except Exception as exc:  # a failure is data; keep it
                    failures += 1
                    jsonl_write(
                        handle,
                        {
                            "type": "query",
                            "run_id": rid,
                            "query_id": int(query_index),
                            "latency_ms": None,
                            "result_ids": [],
                            "error": f"{type(exc).__name__}: {exc}",
                        },
                    )
            elapsed_s = time.perf_counter() - started
            peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
            footer = {
                "type": "footer",
                "run_id": rid,
                "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "queries_ok": len(latencies),
                "failed_queries": failures,
                "wall_clock_s": round(elapsed_s, 3),
                "recall_at_k_mean": round(float(np.mean(recalls)), 6) if recalls else None,
                "latency_p50_ms": round(percentile(latencies, 50), 3) if latencies else None,
                "latency_p95_ms": round(percentile(latencies, 95), 3) if latencies else None,
                "latency_p99_ms": round(percentile(latencies, 99), 3) if latencies else None,
                "qps": round(len(latencies) / elapsed_s, 3) if elapsed_s else None,
                "index_build_s": meta.get("index_build_s"),
                "ingestion_s": meta.get("ingestion_s"),
                "index_size_bytes": meta.get("index_size_bytes"),
                "peak_rss_bytes": peak_rss,
                "rss_scope": "client-process",
            }
            jsonl_write(handle, footer)

        print(
            f"  rep {rep}: recall@{k}={footer['recall_at_k_mean']} "
            f"p50={footer['latency_p50_ms']}ms p95={footer['latency_p95_ms']}ms "
            f"failures={failures} -> {path.relative_to(ROOT)}"
        )

    adapter.close()
    print("Done. Raw files are immutable; process them with scripts/process_results.py.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

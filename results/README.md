# results/ — evidence, immutable

## Layout

```
results/
  raw/          one JSONL file per run; append-only; never edited
  processed/    tables and summaries generated from raw
  README.md     this file: run index, audit, deviations
```

## Run ID

```
<UTC date>T<UTC time>_<system>_<dataset>_<index>_r<rep>
2026-12-18T09-14_pgvector_sift1m-hnsw_r1
```

A run ID is permanent. If a run is invalid, write `status: invalid` in its first row and in this
file; do not delete the file and do not reuse the ID.

## Raw row (required fields)

```json
{"run_id":"2026-12-18T09-14_pgvector_sift1m-hnsw_r1","type":"header","system":"pgvector","system_version":"0.8.1","dataset":"sift1m","n_base":1000000,"dim":128,"metric":"l2","index":"hnsw","params":{"m":16,"ef_construction":64,"ef_search":160},"k":10,"queries":1000,"warmup":100,"config_hash":"…","host":"…","started_utc":"…"}
{"run_id":"…","type":"query","query_id":0,"latency_ms":1.23,"result_ids":[…],"error":null}
{"run_id":"…","type":"footer","index_build_s":123.4,"index_size_bytes":123456789,"peak_rss_bytes":123456789,"ingestion_s":50.1,"failed_queries":0,"finished_utc":"…"}
```

The exact schema is defined in `benchmark/common.py`. A raw file without a header or footer is
incomplete and is treated as failed.

## Run index

Every run gets a row **before** it is used in the report.

| Run ID | System | Dataset | Index | Params | Status | Notes |
|---|---|---|---|---|---|---|
| ⟦none yet⟧ | | | | | | pilot begins D3 |

Status: `valid` · `invalid` · `failed` · `superseded`.

## Audit (T-036)

- [ ] Every measured configuration in the protocol has three valid repetitions.
- [ ] Every raw file has a header and a footer.
- [ ] Every header has a pinned version and a config hash.
- [ ] Every report table cites existing run IDs.
- [ ] No raw file was edited after creation (`git log --follow`).
- [ ] Missing runs are listed with the reason.

## Deviations

| Date | Run IDs | What changed | Why | Effect on claims |
|---|---|---|---|---|
| | | | | |

Examples of a legitimate deviation: a system failed to install; 1M did not fit in RAM so 500K was
used for all systems; a cloud deployment replaced a local one (separate series); a repetition was
lost to a host restart. State it, do not hide it.

## Processing

`scripts/process_results.py` reads `raw/` and writes `processed/`:

- `runs.csv` — one row per run with summary statistics;
- `main.csv` — system × index × `k` aggregates with bootstrap intervals;
- `scaling.csv`, `filters.csv` — secondary tables;
- `manifest.json` — input hashes, script version, timestamp.

Processed files are regenerable. If a processed file disagrees with the raw file, the raw file wins.

## Rules

1. **Raw is immutable.** No hand edits, no "fixing" a latency value.
2. **No result in the report without a run ID.**
3. **No summary without `n` and the aggregation rule.**
4. **Pilot numbers are labelled pilot** and never enter Chapter 6 as study results.
5. **Backups.** Mirror `raw/` outside the repository after Day 5 and before submission (T-049).

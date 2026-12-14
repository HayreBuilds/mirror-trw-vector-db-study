# 6. Results and analysis

> **Status:** scaffold. Owner: Nahom. Reviewer: Bemnet. **No result exists yet.** Every number below
> is a placeholder with its run ID task. Do not type a plausible number; write `⟦TBD — T-0xx⟧` until
> the run exists. Results come from `results/processed/`, never from memory or a screenshot.

## 6.0 Reporting conventions

- One row per system × index × dataset × `k`; state `n` queries and repetitions.
- Latency in milliseconds, p50/p95/p99; throughput in QPS at a stated recall.
- Recall as a mean over queries with a 95 % bootstrap interval.
- Every table caption names the run IDs; every figure has a source script.
- "Not measured" is a valid entry. It is not zero and it is not a guess.

## 6.1 Query performance: latency, throughput and recall

**Table 7.** Main performance results on SIFT1M.

| System | Index | `k` | Recall@k [95 % CI] | p50 ms | p95 ms | p99 ms | QPS | Runs |
|---|---|---|---|---|---|---|---|---|
| pgvector | HNSW | 10 | ⟦TBD — T-029⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | |
| Qdrant | HNSW | 10 | ⟦TBD — T-030⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | |
| FAISS | HNSW | 10 | ⟦TBD — T-031⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | |
| MongoDB | vector | 10 | ⟦TBD — T-032⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | |
| FAISS | Flat (exact) | 100 | 1.000 by definition | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | |

Report iso-recall latency at recall ≥ 0.90 and ≥ 0.95. If a system never reaches a target, write
"not reached (max recall = …)" — do not interpolate a fiction.

**Fig. 5.** Recall@10 vs p95 latency. **Fig. 5b** (optional): recall vs QPS. Mark the Pareto frontier.

## 6.2 Scalability

Subsets 100K → 500K → 1M; `k` = 10 vs 100; concurrency 1 vs 8; filter selectivity 1/10/50 %.
Report the trend, the saturation point and the runs behind each point. If a subset was not run, say
so.

**Table 8a.** Scaling. **Table 8b.** `k` and concurrency. **Fig. 6.** QPS/latency vs concurrency.

## 6.3 Resource usage

Build time, index size, peak RSS, ingestion throughput, update/delete cost. Normalize per million
vectors where meaningful. Label vendor memory claims (E3) separately from measured RSS (E4).

**Table 8c.** Resources. **Fig. 7.** Memory, index size and build time.

## 6.4 Functional and operational comparison

**Table 9.** Supported / partial / no, with a one-line evidence note and citation. Rows: metadata
filtering, hybrid/sparse, ACID transactions, consistency, replication/sharding, updates/deletes,
backup/restore, observability, security, deployment, licence, ecosystem.

This table is documentation evidence, not measurement. A "supported" cell means the documented
version supports it; it does not mean it was benchmarked here.

## 6.5 Summary comparison and decision matrix

**Table 10.** Priorities (scale, latency at iso-recall, filtering, transactions, operational
simplicity, cost, ecosystem) → recommended category/option, with the evidence that supports it.
Explicitly state that no system wins on every criterion.

The matrix is guidance, not a universal ranking. Every recommendation must trace to a row in Tables
7–9 or to a cited documented capability.

## Writing notes

- Write the narrative around the figures: what pattern, how large, under what condition.
- Do not explain **why** here; that is Chapter 7.
- Report failures and exclusions in the text, not only in an appendix.
- Check every number twice: text → table → `results/processed/` → raw run file.

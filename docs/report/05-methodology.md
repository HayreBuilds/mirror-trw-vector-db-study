# 5. Comparative framework and methodology

> **Status:** scaffold. Owner: Bemnet. Reviewer: Yohannes. The full protocol is
> [`../methods/benchmark-protocol.md`](../methods/benchmark-protocol.md); this chapter explains and
> justifies it. Citations: [10], [16], [18]–[31].

## 5.1 Research design and evaluation criteria

Quasi-experiment plus structured functional comparison. Map each RQ to metrics:

| RQ | Independent variable | Dependent variables | Control |
|---|---|---|---|
| RQ1 | system + index | recall, p50/p95/p99, QPS | same data, queries, `k`, host |
| RQ2 | scale, `k`, concurrency, filter | recall, latency, RSS, index size | same grid, sequential runs |
| RQ3 | system | supported/partial/no | same documentation date |
| RQ4 | synthesis | decision matrix | bounded by RQ1–RQ3 |

State why a controlled benchmark is appropriate for a course study and what it cannot establish
(production behaviour, causal explanations).

## 5.2 Systems selected and justification

Table 3: system, version, deployment, category, why included, what it represents, licensing note.
Core: PostgreSQL + pgvector [17], [18]; Qdrant [19], [20]; FAISS [21], [22]. Conditional: MongoDB
[27], [28]. Documented-only if not measured: Redis [25], [26], Milvus [23], [24].

Explain the category coverage and the FAISS caveat (library, not database). State exclusions
(Pinecone, Weaviate, Chroma, Oracle, etc.) and why: time, access, or no local deployment.

## 5.3 Datasets and embedding models

Table 4: dataset, size, dimension, metric, queries, ground truth, licence, role. SIFT1M primary
[16]; MS MARCO conditional [14], [31]. Explain the 128-d choice (comparability) and the 384-d choice
(semantic realism). State that GloVe/GIST are stretch only.

Ground truth: exact top-100, cross-checked; filtered ground truth computed after the filter. Keep
ANN recall separate from semantic relevance.

## 5.4 Experimental setup

Hardware, OS, Docker, pinned versions, memory limits, single-node topology, loopback network. State
that GPU and multi-node are excluded. Table 5: parameter grid and tuning budget. Record the host
facts from `benchmark/env.lock`.

If MongoDB is cloud-only, it is a separate series with network latency; say so here, not in a
footnote.

## 5.5 Metrics and measurement procedure

Table 6: metric, definition, instrument, unit. Recall@k; p50/p95/p99; QPS at iso-recall; build time;
index size; peak RSS; ingestion; filter latency; update/delete; optional nDCG/MRR.

Procedure: 100 warm-up queries; 1,000 fixed queries; three repetitions; sequential systems; client
timing; RSS sampling; failure logging; immutable JSONL. State the exact timing point and the cache
policy.

## 5.6 Validity controls and reproducibility

Internal validity: same inputs, same host, pinned versions, equal tuning budget, warm-up, sequential
runs. External validity: one node, two datasets, small system set — bounded claims. Construct
validity: ANN recall is not semantic quality; client latency includes serialization. Statistical
validity: skewed latency, bootstrap intervals, paired comparisons, no p-value fishing.

Reproducibility: one command per stage, config files, checksums, run IDs, code map (Appendix D).
State the deviation policy: record, do not hide. Point to §7.4 for the full threat discussion.

## Writing notes

- The method must be reproducible by a reader who has only the repository.
- Do not report results in this chapter, not even a pilot number, unless it is clearly labelled as a
  pilot and the final number is in Chapter 6.
- Every choice needs a reason: why this `k`, why three repetitions, why 1,000 queries.

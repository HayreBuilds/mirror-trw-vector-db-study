# 2. Background and related work

> **Status:** scaffold. Owner: Hayredin. Reviewer: Yohannes. Draft from
> [`../research/datasets-and-metrics.md`](../research/datasets-and-metrics.md) and
> [`../research/algorithms.md`](../research/algorithms.md). Citations: [1]–[15], [30].

## 2.1 Semantic search and vector embeddings

Cover the pipeline: ingest → clean/chunk → embed → index → query → retrieve → optional rerank.
Define an embedding, its dimension and the distance/similarity used to compare two embeddings.
Explain that the model and the metric are a pair: a model trained for cosine similarity should be
queried with cosine (or normalized inner product), not arbitrary L2 [11], [31].

Examples, with one sentence each and a citation:

- Sentence-BERT for sentence-level text embeddings [11]; `all-MiniLM-L6-v2` is the 384-d model used
  for the conditional MS MARCO workload [31].
- CLIP for a shared image–text space [13].
- RAG as an application that depends on retrieval quality and latency [12].

Define **high-dimensional** for this report: 128-d (SIFT1M) and 384-d (MiniLM) measured; 960-d
(GIST) discussed only. Do not call 384-d "very high" without qualification.

## 2.2 The curse of dimensionality

Explain distance concentration: as `d` grows, the ratio of nearest to farthest distance approaches 1,
so a tree or space-partitioning index cannot prune effectively [1]. State the cost of exact search as
`Θ(N·d)` per query [3]. Conclude why ANN is necessary at 1M scale, and why ANN quality must be
measured as recall against exact search.

Avoid the common overstatement that "all indexes fail" in high dimension; the argument is about
contrast and pruning, not a universal impossibility.

## 2.3 Similarity metrics

| Metric | Definition | When equivalent |
|---|---|---|
| L2 | `||x − y||_2` | exact Euclidean ranking |
| Inner product | `x · y` | equals cosine when both vectors are unit norm |
| Cosine | `x·y / (||x|| ||y||)` | ranking identical to normalized inner product |

Explain normalization, the difference between distance (lower is better) and similarity (higher is
better), and why the adapter must record the metric. SIFT1M uses L2 [16]; the MiniLM workload uses
cosine [31]. Do not silently normalize SIFT vectors.

## 2.4 Prior studies, benchmarks and research gap

Search strategy: databases and keywords (vector database, ANN, benchmark, semantic search), date
range, source types. Inclusion: peer-reviewed or official documentation; exclusion: marketing pages
used as performance evidence.

Review:

- **ANN-Benchmarks** standardizes recall-vs-throughput across algorithms and shows rankings depend on
  dataset and recall target [10]. It does not compare database operations, filtering or transactions.
- **VectorDBBench** is an open harness for vector databases [30]; use it as a design reference, not as
  a source of our numbers.
- **Surveys** map the system landscape and name filtering, updates and cost as open problems [9].
- **Vendor benchmarks** exist but use vendor-chosen data, hardware and tuning; label them E3 and do
  not aggregate them into a ranking.

**Gap.** Independent, same-hardware, same-data comparison across *categories* (relational extension,
NoSQL, native vector, library) that reports recall at iso-latency, resources and functional fit, with
a reproducible harness. State clearly that this study is small and single-node; the gap it fills is
methodological transparency, not universal truth.

## Writing notes

- Every paragraph in §2.4 ends with what the prior work does **not** answer.
- Do not cite a benchmark's headline number without its dataset, recall target and hardware.
- The research gap must match what Chapter 5 actually does; do not promise a multi-node study.

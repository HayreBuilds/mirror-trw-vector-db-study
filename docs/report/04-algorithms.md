# 4. Indexing and search algorithms

> **Status:** scaffold. Owner: Bemnet. Reviewer: Hayredin. Draft from
> [`../research/algorithms.md`](../research/algorithms.md). Citations: [1]–[7], [10], [18], [20],
> [22], [24], [27], [29].

## 4.1 Exact search (brute-force k-NN)

Linear scan; `Θ(N·d)` per query; exact by definition. Its role as ground truth and as a production
choice for small or highly filtered sets. In this project `IndexFlatL2` and a NumPy implementation
cross-check each other [22].

**Fig. 3a** may show exact scan as the baseline in the trade-off diagram.

## 4.2 Hierarchical Navigable Small World (HNSW)

Multi-layer proximity graph; greedy descent; `M`, `efConstruction`, `efSearch` [3]. Explain why it is
fast and why it costs memory. Discuss insertion, deletion by tombstone, and the filtered-search
problem: a strict filter can disconnect the graph, motivating filter-aware traversal or iterative
scans [18], [20].

## 4.3 Inverted File (IVF) and product quantization (PQ)

IVF: k-means coarse lists, `nlist`, `nprobe` [4]. PQ: sub-vectors, codebooks, `m`, `nbits` [4].
IVF-PQ as the classic memory-efficient billion-scale design [4], [5]. Explain training requirements
and why SIFT1M's 100K learning vectors matter [16].

## 4.4 LSH, ScaNN and DiskANN

- **LSH:** hash families, collision probability, multiple tables [2]; why dimensionality hurts.
- **ScaNN:** anisotropic quantization for maximum inner product [7]; a Milvus index option [24].
- **DiskANN:** graph plus SSD-resident vectors, lower RAM at billion scale [29]; a Milvus index
  option [24].

For each: the workload it targets and why it is (or is not) measured here. DiskANN and ScaNN are
documented, not measured, unless Milvus enters the benchmark.

## 4.5 Index support in relational, NoSQL and vector systems

**Table 2.** Index support matrix. Rows: pgvector, MongoDB, Redis, Qdrant, Milvus, FAISS. Columns:
exact, HNSW, IVF, PQ, other, build parameters, query parameters, filtering, update/delete. Cite the
version-specific documentation. Mark "documented, not measured" where applicable.

This table is the bridge between Chapter 3 (what exists) and Chapter 6 (what we measured).

## 4.6 Accuracy–speed–memory trade-offs

Define the three axes and the Pareto view: a configuration is dominated if another has both higher
recall and lower latency (or memory). Explain that the "best" index depends on the target recall and
the resource budget, not on a single number. Introduce iso-recall comparison [10].

No measured numbers in this section; the frontier is Chapter 6.

## 4.7 Filtered and hybrid vector search

Pre-filter, post-filter, filter-aware/inline; selectivity; why post-filtering collapses at 1 %
selectivity. Cite pgvector iterative scans [18], Qdrant payload filtering [20], MongoDB pre-filtering
[27]. Then hybrid retrieval: dense + sparse/BM25, RRF and DBSF [20]; separate "hybrid storage" from
"hybrid retrieval" (as in §3.4).

**Why it matters:** real semantic search is rarely unfiltered. A latency-only benchmark on
unfiltered queries can overstate production performance.

## Writing notes

- Use one notation for parameters (`efSearch` in text; the adapter records the product's exact name).
- Distinguish "complexity" (asymptotic) from "measured latency" (Chapter 6).
- Every algorithm claim cites the primary paper, not a blog.

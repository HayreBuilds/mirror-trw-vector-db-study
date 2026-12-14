# Research dossier — algorithms and trade-offs

**Status:** draft, Day 1. Primary sources: [1]–[10], [22], [29]. This dossier feeds Chapter 4 and
the parameter choices in the benchmark protocol.

## 1. The problem

Given a query vector `q`, a set of `N` base vectors `x_i ∈ R^d`, and a metric `dist`, exact k-nearest
neighbour search returns the `k` vectors with the smallest distance. A linear scan costs `N·d`
operations per query [3]. At `N = 10^6` and `d = 128` that is 128 million distance components per
query before any overhead; at 10,000 queries it is not a viable interactive workload.

Approximate nearest-neighbour (ANN) search returns a set that overlaps the exact top-`k` with high
probability. The quality measure is **recall@k**: the fraction of the exact top-`k` that the
approximate answer contains [10]. ANN is a trade: recall against latency, memory, build time and
update cost.

## 2. Exact search and the ground truth

**Mechanism.** Compare the query with every base vector; keep the `k` smallest distances. A heap or
`argpartition` gives `O(N·d + N log k)` time and `O(N)` auxiliary space.

**Role.** Exact search is not obsolete: it is the ground truth. Without it, "recall" is undefined.
In this project, `IndexFlatL2` (FAISS) and an independent NumPy implementation both produce the
reference top-100 on SIFT1M, and the two are cross-checked on a sample [22].

**When it is the right production choice.** Small collections, strict correctness, low query volume,
or a filtering pattern that leaves very few candidates. It is also the fallback when an ANN index
cannot meet the recall requirement.

## 3. Locality-sensitive hashing (LSH)

**Mechanism.** Choose a hash family for which nearby points collide with higher probability than
distant points, concatenate several hash functions, and search only the bucket(s) the query hashes
to [2]. Multiple tables raise recall at the cost of memory.

**Properties.** Sub-linear query time in favourable regimes; simple to parallelize; no training on
the data distribution in the basic scheme. **Weaknesses.** Recall is sensitive to the hash
parameters and the data distribution; memory grows with the number of tables; performance degrades
as dimensionality rises, which is exactly the regime of interest [1], [2].

**Typical use.** Deduplication, near-duplicate detection, and settings where a simple,
probabilistic guarantee is enough. It is background here, not a measured system.

## 4. HNSW

**Mechanism.** Build a hierarchy of proximity graphs. The top layers are sparse and allow long
jumps; the bottom layer contains all points. A query enters at the top, greedily moves to the
closest neighbour, and descends, refining the candidate set at each layer [3].

**Parameters.**

| Parameter | Effect | Increase means |
|---|---|---|
| `M` | links per node | more memory, better recall, slower build |
| `efConstruction` | candidate list during build | better graph quality, slower build |
| `efSearch` / `hnsw_ef` | candidate list during query | higher recall, higher latency |
| distance metric | L2, cosine, inner product | must match the embedding model |

**Properties.** High recall at low latency in memory; logarithmic search behaviour reported by the
authors [3]; incremental insertion is supported but deletions are typically handled by tombstones
and periodic rebuilds. **Weaknesses.** Memory grows with `M·N`; build is expensive at millions of
points; filtered search is hard because a strict filter can disconnect the graph, which is why
systems add filter-aware traversal or iterative scans [18], [20].

**Use in this project.** Primary ANN index for pgvector and Qdrant; FAISS `IndexHNSWFlat` provides
the library baseline. The grid varies `M`/`efConstruction` at build time and `efSearch` at query
time.

## 5. IVF and product quantization

**IVF.** Run k-means on the base vectors to obtain `nlist` coarse centroids. Assign each vector to
its nearest centroid. At query time, compare the query with the centroids, pick the `nprobe` closest
lists, and scan only those [4]. Recall rises with `nprobe`; latency falls as `nprobe` shrinks.

**PQ.** Split a `d`-dimensional vector into `m` sub-vectors of dimension `d/m`. Learn a codebook of
`2^nbits` centroids per sub-vector. Encode each sub-vector by its centroid id. A vector of `d`
floats becomes `m` bytes (for `nbits = 8`), a large memory reduction [4].

**IVF-PQ.** Combine both: coarse lists plus compressed residuals. This is the classic billion-scale
configuration [4], [5]. The cost is approximation in both stages, and the codebooks must be trained
on representative data.

**Properties.** Much smaller index than HNSW; training is required; recall depends on `nlist`,
`nprobe`, `m` and `nbits`; updates are awkward because the coarse assignment and codes must be
maintained.

**Use in this project.** pgvector IVFFlat as the second relational index; FAISS IVF/PQ as a
secondary library configuration if time permits. SIFT1M includes 100,000 learning vectors, which is
enough to train a small IVF index [16].

## 6. ScaNN

**Mechanism.** ScaNN targets maximum inner-product search. It partitions the space and uses
anisotropic vector quantization: the quantizer is trained to preserve the ranking of inner products
rather than to minimize reconstruction error uniformly [7].

**Properties.** Strong inner-product performance at high compression; requires training; the
implementation is tied to specific index structures. **Role here.** Documented as a Milvus index
type [24]; not measured unless Milvus is measured.

## 7. DiskANN

**Mechanism.** A graph index designed so that the full vectors and much of the graph can live on
SSD, with a compact in-memory structure for traversal. This reduces the RAM required for
billion-point indexes [29].

**Properties.** High recall at large scale with lower RAM than an all-in-memory HNSW; latency
depends on SSD throughput; the design assumes a fast local disk. **Role here.** Documented as a
Milvus index type [24]; out of scope for the single-node, RAM-sized SIFT1M benchmark.

## 8. Filtered search

A metadata filter changes the problem: the exact answer is the top-`k` **among vectors that pass the
filter**. Three strategies exist:

| Strategy | How it works | Risk |
|---|---|---|
| post-filter | ANN search, then drop non-matching results | recall collapses at low selectivity: too few survivors |
| pre-filter | restrict the candidate set, then search | can be expensive if the filter is broad; may bypass the ANN index |
| filter-aware / inline | traverse the index but only accept matching points | needs index support; can disconnect the graph at very low selectivity |

The correct evaluation computes ground truth **after** applying the same filter; otherwise recall is
meaningless. pgvector 1.0's iterative scans and Qdrant's payload filtering are examples of
filter-aware behaviour [18], [20]; MongoDB documents pre-filtering in `$vectorSearch` [27]. The
protocol fixes selectivity at 1 %, 10 % and 50 % (T-025).

## 9. Hybrid retrieval

Dense vectors capture semantics; lexical methods such as BM25 capture exact terms, names and
numbers. Hybrid retrieval runs both and fuses the ranked lists. Reciprocal rank fusion (RRF) sums
`1/(c + rank)` across lists; distribution-based score fusion (DBSF) normalizes score distributions
before combining [20]. Hybrid search is a **functional** differentiator, not a latency-only one, and
is evaluated in Chapter 6 as a documented capability unless a measured configuration is ready.

## 10. Trade-off summary

| Index | Memory | Build | Query latency | Recall | Updates | Filtering |
|---|---|---|---|---|---|---|
| Flat / exact | high (raw vectors) | none | high at 1M | 1.0 by definition | trivial | application-side |
| LSH | medium–high (tables) | low | low | data-dependent | easy | application-side |
| HNSW | high (`M·N` links) | high | very low | high | insert easy; delete hard | filter-aware variants |
| IVF | medium | k-means training | low at small `nprobe` | tunable | assignment maintenance | list pruning |
| IVF-PQ | low | training + encode | very low | tunable, lower | hard | list pruning |
| DiskANN | low RAM, SSD | high | disk-bound | high | supported | limited |

The table is qualitative and synthesized from [2]–[5], [7], [22], [29]. The measured trade-offs for
our systems are produced in Chapter 6; nothing in this table is a result.

## 11. What the benchmark must control

- Same vectors, query IDs, metric and `k` for every system.
- Same ground truth, computed exactly and filtered when filters are used.
- Same tuning budget per system, recorded before the runs.
- `efSearch`/`nprobe` swept over a pre-registered range; everything else fixed.
- Build time separated from query time; warm-up excluded; three repetitions.
- Peak RSS and index size recorded, because the fastest index may not fit the machine.

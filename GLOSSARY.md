# GLOSSARY — one meaning per term

Use these meanings in the plan, the code and the report. If a term is missing, add a row; do not
use a second meaning. Definitions are project usage, not textbook definitions, unless cited.

| Term | Meaning in this project | First defined in |
|---|---|---|
| **ANN** | Approximate nearest-neighbour search: returns a set that overlaps the exact top-`k` with high probability, trading recall for speed or memory. | §2.2 |
| **ACID** | Atomicity, consistency, isolation, durability: the transaction guarantees of a relational DBMS. | §3.1 |
| **adapter** | The small module in `benchmark/adapters/` that translates the common run request into one system's client API. | §5.2 |
| **base vector** | A vector stored in the collection and searched against. SIFT1M has 1,000,000. | §5.3 |
| **brute force / FLAT** | Exact search by comparing the query with every base vector; the ground-truth reference. | §4.1 |
| **collection / table / index** | The container a system searches. Names differ by product; this report uses the product's term and says which. | §3.5 |
| **curse of dimensionality** | The loss of contrast between nearest and farthest distances as dimension grows, which makes exact indexing hard. | §2.2 |
| **dense vector** | A fixed-length array of floats (or half-floats) representing an item; the default vector type here. | §2.1 |
| **dimension (`d`)** | The number of components in a vector. SIFT1M is 128-d; the sentence-transformer set is 384-d. | §2.1 |
| **efSearch / `ef`** | HNSW query-time candidate-list size; larger means higher recall and higher latency. | §4.2 |
| **efConstruction / `M`** | HNSW build-time parameters: candidate list during construction and links per node. | §4.2 |
| **embedding** | The vector produced by a model for an item (text, image, audio). | §2.1 |
| **exact ground truth** | The true top-`k` by brute force for the same metric, vectors and filters. | §5.5 |
| **filter selectivity** | The fraction of the collection that passes a metadata filter, e.g. 1 %, 10 %, 50 %. | §4.7 |
| **HNSW** | Hierarchical Navigable Small World: a multi-layer proximity graph used for low-latency ANN. | §4.2 |
| **hybrid search** | Combining dense-vector retrieval with lexical/sparse retrieval (e.g. BM25) and a fusion rule such as RRF. | §4.7 |
| **iso-recall** | A comparison at the same measured recall target (e.g. ≥ 0.90), not at each system's default. | §6.1 |
| **IVF** | Inverted file: coarse k-means lists; a query probes `nprobe` lists. | §4.3 |
| **`k`** | Number of neighbours returned and the cut-off for recall. Primary `k` is 10. | §5.5 |
| **LSH** | Locality-sensitive hashing: hash families that collide nearby points with higher probability. | §4.4 |
| **metadata / payload** | Non-vector fields stored with the vector (e.g. source, date, category), used for filtering. | §3.5 |
| **metric** | The distance or similarity function: L2, inner product or cosine. | §2.3 |
| **nprobe / `nlist`** | IVF query/build parameters: lists probed and lists built. | §4.3 |
| **PQ** | Product quantization: split a vector into sub-vectors and encode each by a codebook centroid. | §4.3 |
| **QPS** | Queries per second at a stated concurrency and recall target. | §5.5 |
| **RAG** | Retrieval-augmented generation: retrieve passages, then condition a generator on them. | §2.1 |
| **recall@k** | `|A ∩ E| / k`, where `A` is the approximate and `E` the exact top-`k` for one query; reported as a mean over queries. | §5.5 |
| **run ID** | The immutable identifier `<UTC date>T<UTC time>_<system>_<dataset>_<index>_r<rep>`. | §5.5 |
| **RSS** | Resident set size: physical memory held by a process, sampled during the run. | §5.5 |
| **session log** | `sessions/<person>/YYYY-MM-DD-HHMM-<task>.md`: where a person stopped and what is next. | §7 |
| **takeover** | Continuing another member's task with a recorded reason; credit is shared. | §6 |
| **tier E1–E4** | Evidence classes: peer-reviewed, official documentation, vendor claim, own measurement. E5 (assumption) is forbidden. | §4.1 |
| **tracker** | `plan/TRACKER.md`: the only task/progress view. | §8 |
| **vector database** | A DBMS whose primary data type and index are vectors, with persistence, metadata and a query API. FAISS is not one. | §3.3 |

## Abbreviations used in the report

ACID · ANN · API · BM25 · CPU · DBMS · FAISS · GPU · HNSW · IVF · JSON · k-NN · LSH · NoSQL · PQ ·
QPS · RAG · RDBMS · RRF · RSS · ScaNN · SQL · SSD · TCO

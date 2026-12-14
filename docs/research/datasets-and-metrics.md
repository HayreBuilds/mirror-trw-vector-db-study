# Research dossier — datasets, embeddings and metrics

**Status:** draft, Day 1. This file defines the data and the measurements so that Chapters 5–6 use
one vocabulary. Sources: [10], [14]–[16], [31].

## 1. SIFT1M — primary dataset

| Property | Value | Source |
|---|---|---|
| Base vectors | 1,000,000 | [16] |
| Query vectors | 10,000 | [16] |
| Learning vectors | 100,000 | [16] |
| Dimension | 128 | [16] |
| Element type | unsigned 8-bit integer descriptor | [16] |
| Archive size | about 161 MB | [16] |
| Metric | Euclidean (L2) | [16] |
| Ground truth | exact 100 nearest neighbours per query | [16] |
| Origin | SIFT image descriptors [15] | [15] |

**Why it is the primary dataset.** It is the standard ANN benchmark set: 1M vectors is large enough
to make exact search visibly expensive and small enough for one CPU node; the official ground truth
removes an entire class of errors; and results are comparable with published ANN work [10], [16].

**Preprocessing.** Read the `.fvecs` files as little-endian `int32` dimension followed by `d`
`float32` values. Convert uint8 descriptors to float32 without rescaling (the standard format already
stores them as floats). Do **not** normalize: SIFT1M is evaluated with L2, and cosine normalization
would change the distance. Record the file checksum and the row count.

**Ground truth.** Use the supplied `sift_groundtruth.ivecs` (100 neighbours per query). Independently
recompute top-100 with `IndexFlatL2` on a sample and compare IDs and distances. Any mismatch means
the loader is wrong; stop and fix it (T-021).

**Subsets.** For the pilot, take the first 10,000 base vectors and the first 1,000 queries, and
recompute exact ground truth on that subset. Never reuse the 1M ground truth for a subset: the true
neighbours change. The subset is a plumbing test, not a result.

## 2. MS MARCO — semantic dataset (conditional)

| Property | Value for this project | Source |
|---|---|---|
| Corpus | MS MARCO passage collection | [14] |
| Subset | 50,000 passages, fixed by document ID | project decision |
| Queries | sampled from the official query set, fixed seed | project decision |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` | [31] |
| Dimensions | 384 | [31] |
| Parameters | 22.7 M | [31] |
| Input limit | 256 word pieces | [31] |
| Licence | Apache-2.0 (model) | [31] |
| Similarity | cosine (embeddings are compared by cosine) | [11], [31] |

**Why it is conditional.** It adds semantic realism and a 384-d point, but it costs embedding time
and introduces a model whose behaviour is another variable. It enters only if 50K passages are
embedded and exact ground truth exists by Day 4 (D-008). Otherwise it is a qualitative example with
five queries, clearly labelled, or it is dropped.

**Pipeline.** Paragraph-level passages → truncate to 256 word pieces → encode with the pinned model
revision → store `float32` vectors with the passage ID and metadata (`source`, `length bucket`,
`has_number`, `category`) → compute exact cosine top-100 for the fixed query set → run the systems.

**Metadata for filtering.** Use fields that exist for every passage and have a defensible
definition, e.g. `length_bucket` (short/medium/long by token count), `has_number` (a digit is
present), `source` (if available). Selectivity is measured, not assumed: count the fraction that
passes the filter before choosing the 1 %, 10 % and 50 % cases.

**Licence and provenance.** Record the MS MARCO terms, the download URL, the date, the subset ID
list and its hash. Do not commit the passages or the vectors.

## 3. Why not GloVe or GIST

They add dimensionality points (100/300-d, 960-d) but also download and preprocessing time. They are
stretch items only after the core runs are complete, and never at the cost of the report (D-008).
If used, they follow the same rules: fixed subset, exact ground truth, checksum, licence.

## 4. Metrics

### 4.1 Recall@k

For query `q`:

```
recall@k(q) = |A_k(q) ∩ E_k(q)| / k
```

where `A_k` is the approximate result and `E_k` the exact result. Report the mean over queries, the
distribution (box plot or percentiles), and the number of queries. Recall@k is **not** semantic
relevance; it measures agreement with exact vector search. A system can have recall@10 = 1.0 and
still return semantically poor results if the embedding is poor. Keep the two concepts separate.

**Filtered recall.** If a filter is applied, `E_k` is computed after the same filter. A filtered
recall computed against unfiltered ground truth is invalid.

### 4.2 Latency

Client-side wall-clock time per query, from just before the request to just after the response is
parsed. Report p50, p95 and p99, not the mean alone. State whether connection setup, serialization
and network are included. For FAISS, "latency" is an in-process function call and has no network or
server overhead; label it.

**Warm-up.** Run 100 queries and discard them. **Measured set.** 1,000 fixed queries per
repetition, or all 10,000 if time permits. **Repetitions.** Three, reported separately and as a
median of the run-level statistics. **Clock.** `time.perf_counter_ns()`; record the host and load.

### 4.3 Throughput

Queries per second at a stated concurrency and recall target. A QPS number without a recall target
is not comparable: a system can always be made faster by lowering recall. Report QPS at iso-recall
(≥ 0.90 and ≥ 0.95) and at the default setting, labelled.

### 4.4 Resource metrics

| Metric | Definition | How |
|---|---|---|
| Index build time | wall-clock from start of index creation to readiness | adapter timer, excludes data download |
| Index size | bytes on disk for the index/collection | `du` or system API, same vector count |
| Peak RSS | maximum resident set size during querying | `/proc/<pid>/status` `VmHWM`, sampled |
| Ingestion throughput | vectors inserted per second, including index maintenance | adapter timer, fixed batch size |
| CPU utilization | user+system time / wall time during the run | `getrusage` or cgroup counters |
| Filter latency | p50/p95 for filtered queries at 1/10/50 % selectivity | same query set, same filter |

### 4.5 Semantic quality (only with qrels)

If MS MARCO qrels are prepared: nDCG@10 and MRR against human relevance judgements. These are
**not** recall@k and must never be labelled as such. They answer a different question: is the
retriever returning relevant passages, not is it matching exact vector neighbours.

## 5. Statistics

- Report `n`, median, p95, p99, and the interquartile range; latency distributions are skewed.
- Use a bootstrap confidence interval (10,000 resamples) for the mean recall and for median latency.
- Paired comparisons by query ID are appropriate when the same queries are used; report the paired
  difference and its interval, not only a p-value.
- Do not fish for significance across many configurations. The grid is pre-registered; exploratory
  findings are labelled.
- A difference smaller than the run-to-run variation is not a finding. Report the variation.

## 6. Validity controls

| Threat | Control |
|---|---|
| Different vectors or query IDs | one canonical dataset artifact, checksums, ID mapping test |
| Different metric | protocol fixes L2 for SIFT1M and cosine for MS MARCO; adapter records the metric |
| Unfair tuning | pre-registered grid, equal time budget, default and tuned reported |
| Cache effects | same page-cache policy; state it; warm-up; sequential runs |
| Client overhead | one harness, one client process, timing at the same point |
| Network | local deployment; cloud results in a separate series |
| Missing data | failures logged; exclusions explained; no silent deletion |
| Overclaiming | Chapter 7 states the single-node, CPU, two-dataset scope |

## 7. Data hygiene

- Raw datasets live outside Git, under a path recorded in `data/README.md`.
- Every artifact has a SHA-256 checksum and a row count.
- Derived artifacts (embeddings, ground truth) have a recipe and a checksum, not just a file.
- No personal data. MS MARCO passages are public; do not add private documents.
- Delete temporary files after a run; keep the logs and the config.

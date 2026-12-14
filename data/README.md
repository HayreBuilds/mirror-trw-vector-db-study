# data/ — provenance, not payload

**No dataset, embedding, model weight or database volume is committed.** This folder records what the
data is, where it came from, how to obtain it, how to verify it and what the licence allows. The data
lives outside the repository in `TRW_DATA_DIR` (default `../trw-data`).

## Datasets

### SIFT1M — primary (E1)

| Field | Value |
|---|---|
| Source | TEXMEX / IRISA, <http://corpus-texmex.irisa.fr/> [16] |
| Files | `sift_base.fvecs`, `sift_query.fvecs`, `sift_learn.fvecs`, `sift_groundtruth.ivecs` |
| Base vectors | 1,000,000 |
| Queries | 10,000 |
| Learning vectors | 100,000 |
| Dimension | 128 |
| Metric | Euclidean (L2) |
| Ground truth | exact 100-NN per query (`k = 100`) |
| Archive size | about 161 MB (compressed), larger extracted |
| Licence | check the TEXMEX page before redistribution; cite [15], [16] |
| Checksum | `⟦TBD — record SHA-256 after download on D2 (T-006)⟧` |
| Local path | `$TRW_DATA_DIR/sift1m/` |

**Download.** Use the official archive from the TEXMEX page. Record the URL, date, byte size and
SHA-256 in this file. Do not use a random mirror without recording why.

**Read format.** `.fvecs`: for each vector, a little-endian `int32` dimension followed by `d`
little-endian `float32` values. `.ivecs`: same, with `int32` values (neighbour IDs). The SIFT
descriptors are stored as floats in the file; do not rescale.

**Subsets.** The pilot uses the first 10K base vectors and 1K queries, with **new** exact ground
truth. Scaling subsets (100K, 500K) likewise need their own exact top-100. Never reuse the 1M
ground truth for a subset.

### MS MARCO subset — conditional (E1/E2)

| Field | Value |
|---|---|
| Source | MS MARCO passage collection [14] |
| Subset | 50,000 passages, fixed ID list |
| Queries | fixed sample from the official query set; seed recorded |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` [31] |
| Dimensions | 384 |
| Metric | cosine |
| Licence | check MS MARCO terms; model Apache-2.0 [31] |
| ID list hash | `⟦TBD — T-033⟧` |
| Local path | `$TRW_DATA_DIR/msmarco-50k/` |

Conditional on D-008 and T-033. If it is not ready by Day 4, it is a qualitative example or it is
dropped, and §5.3 says so.

### Optional stretch sets

GloVe (100/300-d) and GIST (960-d) are **not** in the core. If used, they follow the same rules and
get their own rows, checksums and exact ground truth. They never delay the report.

## Download and verify

```bash
export TRW_DATA_DIR="${TRW_DATA_DIR:-$HOME/trw-data}"
python scripts/download_data.py --dataset sift1m --dest "$TRW_DATA_DIR"
sha256sum "$TRW_DATA_DIR/sift1m/"* | tee "$TRW_DATA_DIR/sift1m/SHA256SUMS"
python scripts/make_ground_truth.py --dataset sift1m --dest "$TRW_DATA_DIR"
```

Record the output of `sha256sum` here (not in Git as a data file). The script must be idempotent: if
the checksum matches, do not download again.

## What never goes here

- `.fvecs`, `.ivecs`, `.hdf5`, `.npy` datasets, embedding matrices, `.faiss` indexes.
- Database data directories, Docker volumes, model weights.
- Anything with personal data or a restrictive licence that forbids redistribution.

## Data statement for the report

> SIFT1M was obtained from the TEXMEX repository [16] and used under its stated terms. The MS MARCO
> subset was derived from the public MS MARCO collection [14] and embedded with
> `all-MiniLM-L6-v2` [31]. No private or personal data was used. Checksums and exact preprocessing are
> recorded in the repository; the data itself is not redistributed.

Adjust the sentence to the actual licence terms before submission.

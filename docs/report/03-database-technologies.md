# 3. Overview of database technologies

> **Status:** scaffold. Owner: Hayredin. Reviewer: Nahom. Draft from
> [`../research/systems.md`](../research/systems.md). Citations: [8], [9], [17]–[29].
> Every capability statement is documentation evidence (E2), not a performance claim.

## 3.1 Traditional relational databases and vector extensions

Relational model, SQL, ACID, B-tree indexes; then the extension pattern: a vector column plus an ANN
index inside the existing DBMS. Focus on PostgreSQL 19.0 + pgvector 1.0.0 [17], [18].

Cover: `vector`/`halfvec`/`bit`/`sparsevec`; HNSW and IVFFlat; iterative scans; PostgreSQL 15+
requirement [18]. Mention MySQL/Oracle alternatives only in one sentence, without claiming parity.

**Strengths:** transactions, joins, constraints, one backup, mature operations. **Limits:** ANN
feature depth, index build memory, single-primary scale. These are architectural observations; the
measured comparison is Chapter 6.

## 3.2 NoSQL databases and vector search

Define the category by data model, not by "not SQL": document (MongoDB), key-value/in-memory (Redis),
wide-column, graph. Not every NoSQL system supports vectors; say "the systems that do" and name them.

**MongoDB.** `$vectorSearch`, ANN/ENN, pre-filtering, 8192-dimension limit, in-memory index [27];
local Atlas deployment option [28]. **Redis.** vector sets, FLAT/HNSW/SVS-VAMANA, KNN/range, filters,
hybrid, SQ8 in 8.12 [25], [26]. State the licence position precisely: Redis 8 is tri-licensed
(RSALv2/SSPLv1/AGPLv3) [25]; MongoDB Atlas is a managed service and the Community server uses the
SSPL — check terms before redistribution [27].

**Strengths:** one operational store; low latency when in memory; document/key-value fit.
**Limits:** consistency and durability differ by product; vector features are younger; memory cost.

## 3.3 Native vector databases and ANN libraries

Native systems: collection/point/payload model, ANN index, filtering, replication/sharding, API.
Qdrant 1.20.3 (Apache-2.0; dense/sparse/multi-vector; payload filtering; quantization; hybrid RRF and
DBSF) [19], [20]. Milvus 3.0.7 (Apache-2.0; FLAT/IVF/HNSW/ScaNN/DiskANN; standalone and distributed)
[23], [24].

**FAISS is not a database.** It is an in-process library for similarity search: no server, no
persistence layer, no metadata filtering, no transactions [5], [6], [22]. Explain why it is still a
useful baseline: exact ground truth and a no-network latency floor.

**Strengths:** focused ANN performance and filtering; clear scaling path. **Limits:** not a general
transactional store; another system to operate; feature depth varies.

## 3.4 Hybrid approaches

Two meanings, keep them separate:

1. **Hybrid storage:** vectors live in the operational database (PostgreSQL + pgvector, MongoDB,
   Redis) instead of a separate vector service.
2. **Hybrid retrieval:** dense vectors plus lexical/sparse retrieval, fused by RRF or DBSF [20].

Discuss dual-write consistency when vectors live in a second system; the cost of two systems; when
the pragmatic choice is one store even at some ANN performance cost. Do not claim a measured
performance difference here.

## 3.5 Architectural and query-model comparison

**Table 1.** Architectural and query-model comparison. Rows: data model; query interface; vector
types; index families; metadata filtering; hybrid/sparse; transactions; consistency;
replication/sharding; updates/deletes; backup; observability; licence; deployment. Columns:
PostgreSQL + pgvector, MongoDB, Redis, Qdrant, Milvus, FAISS.

Rules for the table:

- A cell is `supported`, `partial` or `no`, with a citation in the notes.
- "Partial" needs a reason (e.g. "filtering exists, but not inside the ANN traversal").
- No latency, throughput or memory number in this table.
- Date-stamp the documentation in the caption: "Documented capabilities as of 14 December 2026 for
  the versions in Table 3."

**Figure 2.** Technology landscape: relational + extension, document/key-value + vector, native
vector, library. Place each measured system; mark documented-only systems.

## Writing notes

- Chapter 3 describes; Chapter 6 measures. Keep the verbs separate.
- Do not say "best" or "fastest" in this chapter.
- If a capability is version-specific, name the version in the sentence.

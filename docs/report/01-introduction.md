# 1. Introduction

> **Status:** scaffold. Owner: Yohannes. Reviewer: Hayredin. This chapter frames the study; it makes
> no measured claim. Citations: [1], [6], [9], [12].

## 1.1 Background and motivation

Draft direction: unstructured data (text, images, audio) is now embedded into vectors and searched by
similarity rather than exact keys. Retrieval-augmented generation makes retrieval part of an
application's latency and quality budget [12]. The database decision is therefore no longer only a
storage decision: it determines which index, filtering model, consistency guarantee and operational
burden the team inherits [6], [9].

The chapter should establish the contrast between lexical search (exact terms) and semantic search
(embedding similarity), then state why the choice among relational, NoSQL, native-vector and library
approaches is non-obvious. It should not preview results.

## 1.2 Problem statement

Draft direction: the market offers four categories with different promises; vendor benchmarks use
different datasets, hardware, recall targets and tuning budgets; practitioners lack independent,
same-hardware, same-data evidence. The problem is not "which database is fastest" but "which category
fits this workload, at this scale, with these operational constraints".

## 1.3 Aim, objectives and research questions

**Aim.** To compare relational, NoSQL, native-vector and ANN-library approaches to high-dimensional
semantic search under a transparent protocol, and to explain when each is appropriate.

**Objectives.**

1. Review semantic search, embeddings, similarity metrics and ANN indexing.
2. Characterize how representative systems in each category store and retrieve vectors.
3. Design and execute a reproducible benchmark on a single CPU node.
4. Measure recall, latency, throughput, memory, index size and build time, plus functional
   differences.
5. Produce evidence-based guidance and state the limits of that guidance.

**Research questions.**

- **RQ1 — Performance.** How do representative relational, NoSQL, native-vector and ANN-library
  approaches compare on recall, query latency and throughput for high-dimensional semantic search?
- **RQ2 — Scalability.** How do performance and resource use change with dataset size,
  dimensionality, `k`, concurrency and metadata filtering?
- **RQ3 — Functionality and operations.** What trade-offs exist in filtering, hybrid search,
  transactions/ACID, consistency, updates and deletes, ecosystem, deployment and cost?
- **RQ4 — Decision guidance.** Under what workload and application conditions should a team choose
  each category, and what evidence supports that recommendation?

Optional hypotheses H1–H4 from the brief may be stated as expectations, never as findings. If used,
revisit them explicitly in §8.2.

## 1.4 Scope and limitations

Summarize: measured systems and versions; SIFT1M primary, MS MARCO conditional; single node, CPU,
Docker; local deployment; `k` = 10 and 100; three repetitions; a small pre-registered grid. State
what is excluded: GPU, multi-node, production traffic, full cost of ownership, every commercial
product. Point to §7.4 for the full threat analysis.

The scope table in [`STATUS.md`](../../STATUS.md) is the current truth; if it changes, the change is
a decision row.

## 1.5 Report organization

One paragraph: Chapter 2 background; Chapter 3 technologies; Chapter 4 algorithms; Chapter 5 method;
Chapter 6 results; Chapter 7 discussion; Chapter 8 conclusion; appendices A–E.

## Writing notes

- No "in recent years" without a citation and a specific change.
- Define *high-dimensional* here or in §2.1: 128–384-d measured, 960-d discussed only.
- Keep the introduction under ~1,200 words.

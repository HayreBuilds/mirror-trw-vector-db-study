# 8. Conclusion and future work

> **Status:** scaffold. Owner: Yohannes. Reviewer: Nahom. No new evidence. Every sentence here
> restates a result from Chapter 6 or a documented fact from Chapter 3.

## 8.1 Summary of contributions and findings

Restate in four short paragraphs:

1. The problem: database choice for high-dimensional semantic search spans four categories with
   incomparable claims.
2. The method: same data, queries, metric and `k`; three measured systems plus exact ground truth;
   pre-registered grid; reproducible harness.
3. The findings: ⟦TBD — two or three measured patterns from T-037⟧.
4. The contribution: an independent, reproducible comparison and a conditional decision guide, with
   explicit limits.

Do not introduce a number that is not in Chapter 6.

## 8.2 Answers to the research questions

**Table 11.** Question → short answer → evidence.

| RQ | Short answer | Evidence |
|---|---|---|
| RQ1 Performance | ⟦TBD — T-037⟧ | Table 7, Fig. 5 |
| RQ2 Scalability | ⟦TBD — T-037⟧ | Table 8, Fig. 6 |
| RQ3 Functionality/operations | ⟦TBD — T-026⟧ | Table 9 |
| RQ4 Decision guidance | ⟦TBD — T-038⟧ | Table 10, Fig. 8 |

If hypotheses H1–H4 were stated, revisit each: supported, partially supported, or not supported, with
the evidence. It is acceptable — and honest — for a hypothesis to be unsupported.

## 8.3 Future directions

- Multi-node and distributed vector search; replication and failover.
- GPU acceleration and disk-based indexes (DiskANN) at larger scale.
- Filtered/hybrid retrieval under realistic selectivity and query mixes.
- Longer-running updates, deletes and embedding drift.
- Cost/TCO modelling and cloud-vs-local latency separation.
- More systems and a standardized, pre-registered benchmark across categories.
- Semantic quality with human qrels, beyond ANN recall.

Each direction should name the limitation it addresses.

## Writing notes

- The conclusion is not a second abstract; it answers the questions.
- Keep it under ~800 words.
- No "in conclusion" twice, no new citations unless restating a source already used.

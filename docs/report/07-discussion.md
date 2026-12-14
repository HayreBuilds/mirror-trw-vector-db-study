# 7. Discussion

> **Status:** scaffold. Owner: Nahom. Reviewer: Hayredin. This chapter interprets Chapter 6 and
> answers RQ4. It may use "consistent with" and "suggests"; it may not use "proves" or "in production".

## 7.1 Interpretation of findings

For each observed pattern, offer a mechanism and label it as a hypothesis:

- Index design (graph vs list vs scan) explains the shape of the recall–latency curve.
- Filtering strategy explains the low-selectivity difference: pre-filter, inline traversal or
  post-filter.
- Memory layout (in-memory graph, memory-mapped vectors, disk-resident graph) explains RSS and tail
  latency.
- Client/server overhead explains part of the FAISS vs database gap; quantify what the data supports,
  and do not attribute all of it to the index.
- Dataset properties (128-d SIFT vs 384-d text) limit generalisation.

Every explanation is tied to a measured table or explicitly marked as a hypothesis.

## 7.2 Strengths and weaknesses of each category

| Category | Strengths | Weaknesses | Evidence |
|---|---|---|---|
| Relational + extension | ACID, SQL, joins, one store, mature ops | ANN depth, memory, single-primary scale | [17], [18], Chapter 6 |
| Document NoSQL + vector | documents + vectors, rich queries, managed option | memory-resident index, licensing/deployment, separate search component | [27], [28], Chapter 6 |
| Key-value/in-memory NoSQL | very low latency, simple ops, hybrid | RAM cost, durability/consistency differences, younger vector features | [25], [26] |
| Native vector DB | ANN focus, filtering, quantization, scaling path | not a general transactional store, extra system | [19], [20], [23], [24] |
| ANN library | lowest overhead, exact baseline, MIT | no persistence, filtering, transactions or server | [5], [6], [22] |

Fill the evidence column with measured rows where available; otherwise cite documentation and say
"documented".

## 7.3 Use-case recommendations and decision guidance

**Fig. 8.** Decision tree. Start with the constraints that eliminate options:

1. Do you need multi-row transactions or joins? → relational extension is a strong default.
2. Is the working set RAM-sized and latency-critical, and is Redis already operated? → in-memory
   vector sets.
3. Is vector search the core workload at large scale, with filtering and quantization? → native
   vector DB.
4. Are you building a research pipeline or an offline index with no operational requirements? →
   library baseline.
5. Are documents and vectors naturally co-located in an existing MongoDB deployment? → MongoDB, if
   the memory and deployment constraints fit.

For each recommendation, state the condition and the evidence. Include RAG, recommendation, image
search and enterprise/transactional scenarios. Discuss the cost of running two systems (dual write,
consistency, backup, on-call) qualitatively; a full TCO is out of scope.

Do **not** write "X is best". Write "choose X when …, because … (evidence)".

## 7.4 Threats to validity and limitations

| Type | Threat | Mitigation | Residual limit |
|---|---|---|---|
| Internal | different tuning effort | pre-registered grid, equal time box | small grid; a better-tuned configuration may exist |
| Internal | caching and page cache | same policy, warm-up, sequential runs | OS behaviour is not fully controllable |
| Internal | client overhead | one harness, same timing point | in-process FAISS is not directly comparable |
| External | one CPU node | state the hardware; no multi-node claim | no conclusion about clusters |
| External | two datasets | two dimensions, two domains | not universal |
| External | small system set | category coverage | not a market survey |
| Construct | ANN recall ≠ relevance | separate nDCG/MRR if qrels exist | semantic quality only partially measured |
| Construct | client latency includes serialization | state timing point | server-side latency not isolated |
| Statistical | few repetitions, skewed latency | three reps, percentiles, bootstrap CI | run-to-run variance remains |
| Measurement | missing/failed runs | log and report | incomplete cells are visible |

Close with a bounded claim: what this study can and cannot support. This paragraph protects the
whole report.

## Writing notes

- No new evidence in this chapter; refer back to Chapter 6.
- Every "because" is a hypothesis unless it was manipulated and measured.
- The limitations must match Chapter 5; do not invent a control that was not run.

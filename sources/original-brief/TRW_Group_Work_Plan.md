# Group Work Plan and Report Blueprint

**Course:** Technical Report Writing in Computer Science  
**Project title:** Vector Databases vs. Traditional Relational and NoSQL Databases: A Comparative Study for High-Dimensional Semantic Search  
**Group members:** Yohannes, Hayredin, Bemnet, Nahom  
**Version:** 1.0  
**Date:** 13 December 2026  
**Planning horizon:** 3 weeks (21 days)

> **Planning assumptions.** This plan assumes a hands-on comparative benchmark, IEEE citation style, a local single-node Docker environment, and a three-week schedule. The instructor's rubric, template, length limit, and AI-use policy take precedence over anything stated here. Confirm the items in Section 10 before Day 1.

---

## 1. Purpose and planning assumptions

This document converts the suggested report outline into an actionable group plan. It:

1. fixes the report's scope, research questions, and section structure;
2. assigns one primary author and one independent reviewer to every section;
3. distributes the benchmark, analysis, writing, and administrative work across the four members;
4. sets daily gates, quality checks, risks, and fallback options so the report can be finished on time.

**Working assumptions**

- The report is an empirical comparative study, not only a literature review. It should include measured latency, throughput, recall, resource use, and a structured functional comparison.
- The core benchmark uses four entries: PostgreSQL + pgvector, MongoDB Atlas Vector Search, Qdrant, and FAISS as a library baseline. Milvus and Redis Stack are optional and should be added only if the core benchmark is on schedule by Day 5.
- The core datasets are SIFT1M (128-dimensional image descriptors) and a 50,000-passage MS MARCO subset embedded with a 384-dimensional sentence transformer. A 100,000-passage subset, GloVe, and GIST are optional extensions.
- The benchmark is single-node and CPU-based. Distributed deployments, GPU acceleration, and full cloud cost analysis are out of scope.
- IEEE style is the default; switch to ACM only if the instructor requires it.
- If the instructor does not specify a length, plan for roughly 6,000–8,000 words excluding references and appendices (about 20–30 pages). Confirm this before drafting.
- Three weeks is tight. The core benchmark and full report come first; optional systems, extra datasets, and extensive tuning are cut first.
- If the instructor specifies a different length, the section proportions in this plan should be adjusted rather than adding irrelevant material.

**Plan at a glance**

| Item | Summary |
|---|---|
| Timeline | Three weeks with day-level gates; submit by Day 20 to leave a one-day buffer. |
| Report type | Empirical comparison plus literature review, functional analysis, and decision guidance. |
| Core systems | PostgreSQL + pgvector; MongoDB Atlas Vector Search; Qdrant; FAISS baseline; optional Milvus/Redis. |
| Core data | SIFT1M (128-d) and 50K MS MARCO passages embedded at 384-d. |
| Writing leads | Yohannes: abstract, 1, 8; Hayredin: 2, 3; Bemnet: 4, 5; Nahom: 6, 7. |
| Key milestones | Day 5 methodology + pilot; Day 7 core runs begin; Day 10 complete data; Day 14 full draft; Day 20 submission. |
| Quality bar | Exact ground truth, same hardware/data, three repetitions, documented configs, reproducible repository. |

**Definition of success**

- Every research question is answered explicitly, with evidence from the literature or the benchmark.
- The benchmark is reproducible: scripts, configuration files, versions, and raw logs are retained.
- Comparisons are fair: the same data, query IDs, embeddings, hardware, and tuning budget are used across systems.
- Limitations are stated honestly, and conclusions do not claim more than the evidence supports.
- The final report is polished, correctly cited, formatted to the required template, and submitted on time.
- Work is distributed fairly and documented in a contribution log.

---

## 2. Project definition

### 2.1 Recommended title

**Recommended:** *Vector Databases vs. Traditional Relational and NoSQL Databases: A Comparative Study for High-Dimensional Semantic Search*

This is a small polish of the working title: it standardizes “vs.” and “NoSQL,” and replaces “Comparative for” with “A Comparative Study for.” Use one version consistently on the title page, in the abstract, and in the running header.

**Alternative if a shorter title is preferred:** *Vector vs. Relational vs. NoSQL Databases: A Comparative Study for High-Dimensional Semantic Search.*

### 2.2 Problem statement

Embeddings are now central to semantic search, retrieval-augmented generation (RAG), recommendation, and multimodal retrieval. Teams can store and search those embeddings in very different systems: traditional relational databases with vector extensions, NoSQL databases with vector search, native vector databases, or standalone ANN libraries. Each category makes different promises about speed, recall, scale, filtering, transactions, and operational effort, and vendor benchmarks use different datasets, hardware, recall targets, and tuning budgets. The result is a confusing choice for practitioners and a lack of independent, apples-to-apples evidence. This report will compare representative systems under a transparent protocol and translate the results into conditional decision guidance.

### 2.3 Aim and objectives

**Aim:** To compare relational, NoSQL, native vector, and ANN-library approaches to high-dimensional semantic search, and to explain when each is an appropriate choice.

**Objectives**

1. Review semantic search, vector embeddings, similarity metrics, and ANN indexing.
2. Characterize how relational, NoSQL, and native vector systems support vector storage and retrieval.
3. Design and execute a reproducible benchmark across representative systems and datasets.
4. Measure and analyze query performance, scalability, resource use, and functional/operational differences.
5. Produce evidence-based use-case recommendations and identify directions for future work.

### 2.4 Research questions

- **RQ1 — Performance:** How do representative relational, NoSQL, native vector, and ANN-library approaches compare on recall, query latency, and throughput for high-dimensional semantic search?
- **RQ2 — Scalability:** How do performance and resource use change with dataset size, dimensionality, `k`, concurrency, and metadata filtering?
- **RQ3 — Functionality and operations:** What trade-offs exist in metadata filtering, hybrid search, transactions/ACID, consistency, updates and deletes, ecosystem, deployment, and cost?
- **RQ4 — Decision guidance:** Under what workload and application conditions should a team choose each category, and what evidence supports that recommendation?

### 2.5 Optional hypotheses

These are optional but useful for structuring the analysis. State them as expectations, not findings, and revisit them in Section 8.2.

- **H1:** At the 1-million-vector scale, native vector databases will achieve higher throughput at a fixed recall target than relational or NoSQL extensions.
- **H2:** PostgreSQL + pgvector will be competitive at small-to-medium scale and will be preferable when transactions, joins, or an existing relational application matter.
- **H3:** Metadata filtering and transactional workloads will favor relational or NoSQL systems, while unfiltered ANN throughput will favor native vector systems.
- **H4:** No single system will dominate every criterion; the best choice will depend on workload, scale, operational capacity, and consistency requirements.

### 2.6 Scope and delimitations

| Dimension | In scope | Out of scope |
|---|---|---|
| Systems | PostgreSQL + pgvector; MongoDB Atlas Vector Search; Qdrant; Milvus; FAISS baseline; optional Redis Stack | Every commercial vector database; full enterprise feature audits; multi-node clusters |
| Data | SIFT1M; 50K MS MARCO passages embedded with a 384-d sentence transformer; optional 100K subset/GloVe/GIST | Full MS MARCO; petabyte-scale corpora; private production data; multimodal training |
| Workload | Top-`k` vector search; metadata filtering; concurrency; updates/deletes; basic transaction and consistency tests | Complex multi-tenant workloads; long-running production traces; exhaustive security testing |
| Environment | Single node; CPU; Docker; fixed RAM/SSD; local network | GPU acceleration; distributed/cloud-native deployments; network-failure injection |
| Metrics | Recall@`k`; p50/p95/p99 latency; QPS; build time; index size; memory; ingestion; qualitative cost/ops | Full total cost of ownership (TCO); energy consumption; vendor SLA analysis |
| Analysis | Quantitative benchmark plus structured functional comparison and decision matrix | Causal claims about production performance; universal rankings |

**Key limitations to acknowledge in the report:** a small number of systems, two primary datasets, one hardware profile, CPU-only execution, a finite tuning budget, and benchmark data that may not represent a specific production workload. These are acceptable for a course comparison if the claims are appropriately bounded.

### 2.7 Expected contributions

1. An independent, multi-category comparison rather than a single-vendor evaluation.
2. A reproducible benchmark harness and configuration set that another group could rerun.
3. A functional and operational comparison covering issues that latency-only benchmarks miss.
4. A decision matrix and use-case guidance for semantic search, RAG, recommendations, image search, and enterprise applications.

---

## 3. Report blueprint: sections, content, and ownership

**Ownership key:** each section has one primary author (PA) and one independent reviewer (RV). All members contribute to the experiments and to the final proofread.

**Total report structure:** 6 front-matter components; 8 main chapters with 39 subsections (47 numbered main-body components); 8 back-matter components (References, Appendices A–E, and optional Acknowledgments and Glossary). **Total: 61 listed components (59 required + 2 optional).** A complete checklist with owners and reviewers is provided in the companion file `TRW_Report_Section_List.docx`. All sections from the suggested structure are retained; recommended additions are marked `(added)`.

### 3.1 Front matter

- **Title page — Yohannes; all verify.** Exact title; group members and student IDs; course name/code; instructor; department/institution; submission date. Follow the instructor's template and omit the page number if required.
- **Abstract — Yohannes; reviewer: Hayredin.** 150–250 words (target 200–230). Cover the problem, gap, approach, systems and datasets, key quantitative findings, and conclusion. No citations, no undefined abbreviations, and no claims that are not supported by the results. Write it last.
- **Keywords — Yohannes; reviewer: Hayredin.** 5–7 terms, for example: vector databases, semantic search, approximate nearest neighbor, embeddings, relational databases, NoSQL, benchmarking.
- **Table of Contents — Yohannes.** Auto-generate from heading styles; update after the final edit.
- **List of Figures and Tables — Nahom; verify: Yohannes.** Auto-generate; captions must be descriptive enough to stand alone.
- **List of Abbreviations — Hayredin.** Include only abbreviations actually used: ANN, API, ACID, BM25, CPU, DBMS, FAISS, GPU, HNSW, IVF, k-NN, LSH, NoSQL, PQ, QPS, RAG, RDBMS, ScaNN, SSD, SQL, TCO. Define each at first use in the text as well.

### 3.2 Main body

#### 1. Introduction — Yohannes; reviewer: Bemnet

- **1.1 Background and motivation.** Growth of unstructured data, embeddings, LLMs, RAG, and semantic search; difference between keyword/lexical search and vector-based semantic retrieval; why database choice matters.
- **1.2 Problem statement.** Fragmented landscape, conflicting vendor claims, non-comparable benchmarks, and the practical need to balance performance, recall, filtering, transactions, cost, and operational effort.
- **1.3 Aim, objectives, and research questions.** State the aim, five objectives, RQ1–RQ4, and (optionally) H1–H4.
- **1.4 Scope and limitations.** Summarize the systems, datasets, single-node CPU environment, tuning budget, and what is deliberately excluded. Point to the full limitations discussion in 7.4.
- **1.5 Report organization.** One short paragraph mapping Sections 2–8 and the appendices.

#### 2. Background and Related Work — Hayredin; reviewer: Yohannes

- **2.1 Semantic search and vector embeddings.** The pipeline: ingest → clean/chunk → embed → index → query → retrieve → optional rerank. Text, image, and multimodal embeddings; examples such as Sentence-BERT, CLIP, and open-source embedding models; what “high-dimensional” means in this report (128–960 dimensions).
- **2.2 The curse of dimensionality.** Distance concentration, why exact nearest-neighbor search becomes expensive (roughly O(N·d) distance computations), and why approximate nearest-neighbor (ANN) search is necessary at scale.
- **2.3 Similarity metrics.** Cosine similarity, Euclidean/L2 distance, and dot product; normalization; when the choices are equivalent; why the metric should match how the embedding model was trained. Distinguish distance from similarity.
- **2.4 Prior studies, benchmarks, and research gap.** Describe the search strategy and inclusion criteria (databases, keywords, date range, source types). Review ANN-Benchmarks, VectorDBBench, vendor benchmarks, and recent surveys; common methodological weaknesses (different hardware, tuning budgets, datasets, recall targets, vendor involvement). End with the specific gap this report addresses and how it differs.

#### 3. Overview of Database Technologies — Hayredin; reviewer: Nahom

- **3.1 Traditional relational databases and vector extensions.** Relational model, SQL, ACID, B-tree indexes, and the addition of vector types and ANN indexes (focus: PostgreSQL + pgvector; mention MySQL/Oracle alternatives). Strengths: transactions, joins, mature tooling. Limits: vector scalability and specialized ANN features.
- **3.2 NoSQL databases and vector search.** Document, key-value, wide-column, and graph stores; examples including MongoDB, Redis, Cassandra, and Neo4j; how vector support differs by product; consistency and scaling trade-offs. Avoid claiming that every NoSQL system supports vectors natively.
- **3.3 Native vector databases and ANN libraries.** Architecture of native systems (collections, partitions, metadata, replication, sharding, APIs); examples: Pinecone, Milvus, Weaviate, Qdrant, Chroma. Explain that FAISS is an in-process library, not a database, and why it is still a useful baseline.
- **3.4 Hybrid approaches.** PostgreSQL + pgvector, MongoDB Atlas Vector Search, and Redis vector search; one system for operational data and vectors versus a separate specialized vector service; dual-write and consistency risks; when hybrid is the pragmatic choice.
- **3.5 Architectural and query-model comparison (added).** A table comparing data model, query interface, vector index types, metadata filtering, transactions, consistency, scaling, deployment, licensing, and ecosystem. This frames Sections 4–6 and prevents a latency-only comparison.

#### 4. Indexing and Search Algorithms — Bemnet; reviewer: Hayredin

- **4.1 Exact search (brute-force k-NN).** Linear scan, exact guarantees, O(N·d) cost, and its role as the ground-truth baseline.
- **4.2 Hierarchical Navigable Small World (HNSW).** Multi-layer proximity graph, greedy search, and the key parameters (`M`, `efConstruction`, `efSearch`). Strengths: high recall and low latency; costs: memory, build time, update behavior, and filtering challenges.
- **4.3 Inverted File (IVF) and Product Quantization (PQ).** Coarse clustering (`nlist`, `nprobe`), vector compression (`m`, `nbits`), IVF-PQ, training requirements, and the recall–memory trade-off.
- **4.4 LSH, ScaNN, and DiskANN.** Hashing-based LSH; ScaNN's anisotropic quantization; DiskANN's graph-plus-SSD design. Explain the workload each method targets.
- **4.5 Index support in relational, NoSQL, and vector systems.** A system-by-system matrix: exact, HNSW, IVF, PQ, available parameters, filtering support, and update/delete behavior. Date-stamp vendor documentation because capabilities change quickly.
- **4.6 Accuracy–speed–memory trade-offs.** Recall versus latency/QPS, build time, index size, update cost, and tuning complexity. Introduce the Pareto-frontier view used in Section 6.
- **4.7 Filtered and hybrid vector search (added).** Pre-filtering, post-filtering, and inline/filter-aware search; filter selectivity; dense + sparse/BM25 hybrid retrieval; why pure ANN benchmarks can overstate real-world performance.

#### 5. Comparative Framework and Methodology — Bemnet; reviewer: Yohannes

- **5.1 Research design and evaluation criteria.** Quasi-experimental benchmark plus structured functional comparison. Map each RQ to metrics. Criteria: query latency, throughput, recall, scalability, storage, memory, cost, ease of use, ecosystem, and functionality.
- **5.2 Systems selected and justification.** Core systems, versions, deployment mode, and why each represents its category. State exclusions and optional systems. Explain that FAISS is an in-process ANN/library baseline, not a like-for-like database.
- **5.3 Datasets and embedding models.** SIFT1M (1M base vectors, 128-d, standard ANN benchmark); 50K MS MARCO passages embedded with `all-MiniLM-L6-v2` (384-d) for semantic text search; optional 100K MS MARCO subset, GloVe (100/300-d), and GIST (960-d). Describe exact ground truth, optional MS MARCO qrels for nDCG/MRR, preprocessing, licenses, and data provenance.
- **5.4 Experimental setup.** Hardware (CPU, RAM, SSD), OS, Docker images, software versions, single-node topology, and memory limits. State that GPU and multi-node execution are excluded. Define the parameter grid and the equal tuning budget.
- **5.5 Metrics and measurement procedure.** Define recall@`k`, p50/p95/p99 latency, QPS, index build time, index size, RSS memory, ingestion throughput, filter latency, and update/delete behavior. Describe warm-up, query sampling, `k`, concurrency levels, cache policy, repetitions, and statistical treatment.
- **5.6 Validity controls and reproducibility (added).** Same data/query IDs/embeddings across systems; same hardware; sequential runs; pinned versions; exact ground truth; equal tuning budget; seeds where applicable; configuration capture; containerized setup; deviations log; threats to validity.

#### 6. Results and Analysis — Nahom; reviewer: Bemnet

- **6.1 Query performance.** Recall@10 versus p95 latency; QPS at iso-recall targets (for example, recall ≥ 0.90 and ≥ 0.95); results by system and dataset; confidence intervals; paired comparisons where appropriate.
- **6.2 Scalability.** SIFT subsets (100K → 500K → 1M), MS MARCO subsets (10K → 25K → 50K), dimensionality (128 → 384 → optional 960), `k` (10 vs 100), concurrency (1 and 8, optional 32), and filter selectivity. Show saturation and scaling curves.
- **6.3 Resource usage.** Index build time, index size on disk, resident memory, CPU utilization, ingestion throughput, and update/delete cost. Relate these to deployment cost and operational constraints.
- **6.4 Functional and operational comparison.** Metadata filtering, hybrid search, ACID/transactions, consistency, updates/deletes, replication/sharding, security, observability, backup/restore, and ease of setup. Use supported/partial/not-supported with evidence and notes.
- **6.5 Summary comparison table and decision matrix.** Category-level strengths and weaknesses; a table that maps priorities (scale, latency, transactions, filtering, cost, operational simplicity) to recommended options; explicitly state that no single system wins on every criterion.

#### 7. Discussion — Nahom; reviewer: Hayredin

- **7.1 Interpretation of findings.** Explain why the observed patterns occur: index design, memory layout, filtering strategy, transaction overhead, scale effects, and tuning sensitivity. Distinguish measured facts from plausible explanations.
- **7.2 Strengths and weaknesses of each category.** Relational, NoSQL, native vector, and library approaches; include operational and organizational factors, not just benchmark numbers.
- **7.3 Use-case recommendations and decision guidance.** RAG, recommendation systems, image search, and enterprise applications with transactions and access control. Provide a decision tree or decision table. Discuss prototype-to-production migration and the cost of running two systems.
- **7.4 Threats to validity and limitations.** Internal validity (tuning, caching, hardware, versions), external validity (systems, datasets, single node, CPU), construct validity (ANN recall vs semantic relevance; client-side latency), and statistical validity (limited runs, non-normal latency). State how each threat was mitigated and how it bounds the conclusions.

#### 8. Conclusion and Future Work — Yohannes; reviewer: Nahom

- **8.1 Summary of contributions and findings.** Restate the problem, approach, and the most important results without introducing new evidence.
- **8.2 Answers to the research questions.** Answer RQ1–RQ4 explicitly, preferably in a table with “question → short answer → evidence.” Revisit H1–H4 if used.
- **8.3 Future directions.** Multimodal search (CLIP-style embeddings), GPU acceleration, distributed vector search, disk-based indexes, filtered/hybrid search, long-term updates and drift, newer systems, standardized benchmarks, and cost/TCO studies.

### 3.3 Back matter

- **References — Hayredin (lead); all contribute and verify.** IEEE numeric style by default; 25–35 high-quality sources; peer-reviewed papers, independent benchmarks, and official documentation. Verify every entry; do not rely on vendor performance claims.
- **Appendix A — System configuration and benchmark commands — Bemnet.** Versions, Docker images, hardware, index parameters, commands, and run IDs.
- **Appendix B — Full results, additional figures, and statistical tests — Nahom.** Complete tables, extra plots, confidence intervals, and sensitivity checks.
- **Appendix C — Schema and query examples — Hayredin.** Data models, index definitions, and representative queries for each system.
- **Appendix D — Reproducibility package and code map — Bemnet.** Repository URL, commit hash, setup instructions, scripts, expected runtime, and data-download notes.
- **Appendix E — Author contributions and AI-use statement — Yohannes; all sign off.** Contribution table by section/experiment/review and any required disclosure.
- **Acknowledgments — optional, Yohannes.** Instructor, lab staff, or cloud-credit providers.
- **Glossary — optional, Hayredin.** Only if the list of abbreviations is insufficient.

### 3.4 Recommended additions to the suggested structure

| Added or expanded item | Why it is worth including |
|---|---|
| **3.5 Architectural and query-model comparison** | Prevents the report from becoming a latency-only shoot-out; shows fit, transactions, filtering, and operations. |
| **4.7 Filtered and hybrid vector search** | Real semantic search often combines vectors with metadata filters and lexical search; this is a key differentiator. |
| **5.6 Validity controls and reproducibility** | Benchmarks are easy to criticize; a pre-registered, documented protocol increases credibility. |
| **6.4 Functional and operational comparison (expanded)** | Transactions, consistency, updates/deletes, and filtering are often the real decision drivers. |
| **6.5 Decision matrix** | Converts results into practical guidance rather than an unordered list of numbers. |
| **8.2 Explicit RQ answers** | Makes it easy for the instructor to see that every research question was answered. |
| **Appendix D: reproducibility package** | Supports claims and demonstrates technical rigor. |
| **Appendix E: contributions and AI-use statement** | Improves accountability and aligns with current academic-integrity requirements. |

### 3.5 Planned figures and tables

| ID | Item | Section | Owner |
|---|---|---|---|
| Fig. 1 | Semantic search pipeline (ingest → embed → index → retrieve → rerank) | 2.1 | Hayredin |
| Fig. 2 | Database technology landscape and category map | 3.5 | Hayredin |
| Fig. 3 | HNSW / IVF / PQ conceptual diagrams | 4.2–4.3 | Bemnet |
| Fig. 4 | Benchmark workflow and measurement points | 5.4–5.5 | Bemnet |
| Fig. 5 | Recall–latency Pareto curves | 6.1 | Nahom |
| Fig. 6 | QPS and latency versus concurrency | 6.2 | Nahom |
| Fig. 7 | Memory, index size, and build time | 6.3 | Nahom |
| Fig. 8 | Decision tree for system selection | 7.3 | Nahom/Yohannes |
| Table 1 | Architectural and query-model comparison | 3.5 | Hayredin |
| Table 2 | Index support matrix | 4.5 | Bemnet |
| Table 3 | Systems, versions, and deployment | 5.2 | Bemnet |
| Table 4 | Datasets and embedding models | 5.3 | Bemnet |
| Table 5 | Parameter settings and tuning budget | 5.4 | Bemnet |
| Table 6 | Metric definitions and measurement procedure | 5.5 | Bemnet |
| Table 7 | Main performance results | 6.1 | Nahom |
| Table 8 | Scalability and resource results | 6.2–6.3 | Nahom |
| Table 9 | Functional and operational comparison | 6.4 | Nahom |
| Table 10 | Summary comparison and decision matrix | 6.5 | Nahom |

---

## 4. Team roles and responsibilities

### 4.1 Roles at a glance

| Member | Role | Primary writing | Benchmark / technical ownership | Cross-review |
|---|---|---|---|---|
| **Yohannes** | Project lead, editor, relational benchmark owner | Abstract, 1, 8; final integration | PostgreSQL + pgvector; repository and release management | Sections 2 and 5 |
| **Hayredin** | Literature and database-architecture lead | 2, 3; references | MongoDB Atlas Vector Search; optional Redis Stack; data documentation | Sections 4 and 7; abstract |
| **Bemnet** | Methods and infrastructure lead | 4, 5; Appendix A/D | Benchmark harness; exact ground truth; Qdrant; FAISS | Sections 1 and 6 |
| **Nahom** | Analysis and visualization lead | 6, 7; Appendix B | Milvus; metrics pipeline; statistical analysis; figures/tables | Sections 3 and 8 |

### 4.2 Yohannes — project lead, editor, relational benchmark owner

**Writing**
- Own the title page, abstract, Section 1, and Section 8.
- Integrate all drafts into one document, enforce consistent terminology, and ensure every RQ is answered in 8.2.
- Maintain the master outline, cross-references, page numbering, and final formatting.

**Benchmark and technical**
- Set up PostgreSQL with pgvector in Docker; create the schema, load vectors, build HNSW and IVFFlat indexes, and run the core query workloads.
- Own the transaction/update/delete tests for the relational system.
- Maintain the repository structure, branch protection, release tags, and backup schedule.
- Keep a decision log and a risk log.

**Review and administration**
- Chair daily stand-ups and the weekly review; publish notes; update the Kanban board.
- Review Sections 2 and 5.
- Own instructor communication and the final submission package.

**Deliverables:** project charter/plan, daily/weekly notes, PostgreSQL benchmark results, integrated draft v1/v2, final PDF, contribution statement.

**Indicative effort:** ~45 hours.

### 4.3 Hayredin — literature and database-architecture lead

**Writing**
- Own Sections 2 and 3, including the architecture comparison table and the research-gap argument.
- Maintain the List of Abbreviations and the reference library.
- Write the initial source synthesis and identify claims that need stronger evidence.

**Benchmark and technical**
- Set up MongoDB Atlas Vector Search (prefer a local Atlas Local/Docker deployment for latency fairness; if cloud Atlas is used, label network latency separately).
- Configure the vector index, metadata fields, and filter tests; run the MongoDB workload.
- Support the data/embedding pipeline and document dataset provenance, licenses, and preprocessing.
- Optionally set up Redis Stack if time permits.

**Review and administration**
- Manage the Zotero group library and IEEE export.
- Review Sections 4 and 7 and the abstract.
- Verify that every factual claim about a database feature is current and cited to the correct version of the documentation.

**Deliverables:** annotated bibliography, source matrix, Sections 2–3, reference library, MongoDB results, abbreviations list.

**Indicative effort:** ~45 hours.

### 4.4 Bemnet — methods and infrastructure lead

**Writing**
- Own Sections 4 and 5 and Appendices A and D.
- Define the benchmark protocol, parameter grid, metrics, and reproducibility rules.
- Document deviations from the protocol as they happen.

**Benchmark and technical**
- Build the benchmark harness: dataset loaders, embedding ingestion, query sampling, exact ground truth, recall calculation, timing, concurrency, and logging.
- Set up Qdrant and FAISS; run the core configs; tune within the agreed budget.
- Pin Docker images and software versions; capture configuration files and run IDs.
- Produce the reproducibility package and a one-command or clearly documented run procedure.

**Review and administration**
- Review Sections 1 and 6.
- Maintain the technical README and the results-to-config mapping.
- Act as backup for the PostgreSQL and analysis workstreams.

**Deliverables:** harness repository, exact ground truth, Qdrant/FAISS results, Sections 4–5, Appendix A/D, reproducibility package.

**Indicative effort:** ~50 hours.

### 4.5 Nahom — analysis and visualization lead

**Writing**
- Own Sections 6 and 7 and Appendix B.
- Write the results narrative around the figures, not as a list of numbers.
- Maintain the List of Figures and Tables.

**Benchmark and technical**
- Set up Milvus (standalone Docker) and run the core workload; optionally run Redis if assigned.
- Build the metrics-cleaning and analysis pipeline; compute confidence intervals and sensitivity checks.
- Generate publication-quality figures and tables from scripts, not screenshots.
- Build the summary comparison and decision matrix.

**Review and administration**
- Review Sections 3 and 8.
- Check that every number in the text matches the processed data and every figure/table is referenced.
- Act as backup for the MongoDB and harness workstreams.

**Deliverables:** cleaned results dataset, analysis notebook, figures/tables, Sections 6–7, Appendix B, decision matrix.

**Indicative effort:** ~48 hours.

### 4.6 Shared responsibilities and cover

- **All members:** contribute to RQ/method design, the pilot, data validation, cross-review, reference checking, and the final proofread.
- **All members:** must be able to run the full harness from the README by Day 12; this is a reproducibility check, not just a backup plan.
- **All members:** update the contribution log at least twice a week (date, task, hours, artifact).
- **Cover arrangements:** each critical workstream has a named backup so no single person is a point of failure.

| Workstream | Primary | Backup |
|---|---|---|
| PostgreSQL + pgvector | Yohannes | Bemnet |
| MongoDB Atlas Vector Search | Hayredin | Nahom |
| Qdrant + FAISS | Bemnet | Yohannes |
| Milvus | Nahom | Hayredin |
| Benchmark harness | Bemnet | Nahom |
| Analysis and figures | Nahom | Bemnet |
| Integration and formatting | Yohannes | Hayredin |
| References and citations | Hayredin | Yohannes |

### 4.7 Per-person focus by week

| Member | Week 1 (Days 1–7) | Week 2 (Days 8–14) | Week 3 (Days 15–21) |
|---|---|---|---|
| **Yohannes** | Scope, repo, plan; pgvector setup; pilot; draft Section 1 | pgvector runs; begin Sections 1/8; coordinate integration | Complete integration, abstract, final QA, submission |
| **Hayredin** | Literature search; draft Sections 2–3; MongoDB setup and pilot | MongoDB runs; reference cleanup; revise Sections 2–3 | Final citation check, consistency review, proofread |
| **Bemnet** | Harness, data pipeline, exact ground truth; Qdrant/FAISS setup and pilot | Qdrant/FAISS runs; draft Sections 4–5; reproducibility package | Rerun missing experiments; appendices; final checks |
| **Nahom** | Metrics/analysis plan; pipeline skeleton; optional Milvus only if core is stable | Analysis, figures/tables; draft Sections 6–7 | Final data verification, figures, proofread |

---

## 5. Benchmark and analysis plan

### 5.1 Recommended benchmark scope

The plan deliberately separates a **core benchmark** that must finish from **stretch items** that improve depth but can be dropped if time runs short.

| Element | Core (must finish) | Stretch (only if time permits) |
|---|---|---|
| Systems | PostgreSQL + pgvector; MongoDB Atlas Vector Search; Qdrant; FAISS baseline | Milvus; Redis Stack; Weaviate; Pinecone free tier/managed trial |
| Datasets | SIFT1M; 50K MS MARCO passages with 384-d embeddings | 100K MS MARCO; GloVe 100/300-d; GIST 960-d |
| Index settings | System default + one tuned setting | Three or more settings; ablation study |
| Repetitions | 3 runs per configuration, after warm-up | 5 runs; bootstrapped confidence intervals by query |
| `k` | 10 primary | 100 as a secondary check |
| Concurrency | 1 and 8 clients | 32 clients; saturation curve |
| Filtering | Low and high selectivity on MS MARCO metadata | Medium selectivity; compound filters; filter-aware tuning |
| Functional tests | Metadata filter, update/delete, basic transaction/consistency check | Hybrid search; replication/failover; backup/restore; security review |
| Cost | Qualitative comparison and list-price examples | Normalized cost per 1M vectors/queries; TCO model |

**Three-week priority rule:** start only the four core entries. Add Milvus or Redis only if all four are installed and the pilot runs by Day 5. No new system after Day 5.

**Minimum viable benchmark if the group falls behind:** three systems (PostgreSQL + pgvector, MongoDB, Qdrant), one dataset (SIFT1M), two index settings, three repetitions, `k=10`, and one client. Keep FAISS or brute force for exact ground truth. This still supports a credible but narrower comparison; state the reduced scope in Sections 5 and 7.4.

### 5.2 Systems and rationale

| System | Category | Why it is included | Deployment |
|---|---|---|---|
| **PostgreSQL + pgvector** | Relational + vector extension | Mature SQL/ACID system; represents “vector search inside the database you already run” | Docker, single node |
| **MongoDB Atlas Vector Search** | NoSQL document + vector search | Popular document store; represents hybrid operational + vector search | Atlas Local/Docker preferred; cloud Atlas only with network caveat |
| **Qdrant** | Native vector database | Open-source, focused ANN engine with filtering and payload support | Docker, single node |
| **FAISS** | ANN library, not a database | Strong in-process baseline for index quality and no-network latency; clarifies library vs DB trade-offs | In-process Python |
| **Milvus** (optional) | Native vector database | Adds a second native vector engine if the core is on schedule | Standalone Docker Compose |
| **Redis Stack** (optional) | Key-value NoSQL + vector search | Adds a second NoSQL category and a low-latency in-memory option | Docker, single node |

Pin exact versions during Day 2 and record them in Table 3. Do not compare a cloud-hosted system's raw latency with a local system's latency without labeling the network effect.

### 5.3 Datasets and embeddings

| Dataset | Type / size | Dimensions | Purpose | Notes |
|---|---|---|---|---|
| **SIFT1M** | 1M base vectors, 10K queries | 128 | Standard ANN benchmark; comparability with prior work | Use the official query set; exact L2 ground truth |
| **MS MARCO subset** | 50K passages; sampled queries | 384 | Semantic text search and metadata filtering | Embed with `all-MiniLM-L6-v2`; optional qrels for nDCG/MRR |
| **GloVe** (optional) | Word embeddings | 100 or 300 | Dimensionality comparison | Use a fixed subset; document vocabulary |
| **GIST** (optional) | Image descriptors | 960 | High-dimensional stress test | Larger download; check resource limits |

**Ground truth rules**

- Compute exact top-`k` results with a brute-force/FAISS flat index on the same vectors and metric.
- For filtered queries, compute the ground truth **after** applying the same filter; otherwise recall is misleading.
- Keep ANN recall (overlap with exact vector neighbors) separate from semantic retrieval quality (nDCG@10/MRR against human qrels). Do not call a qrels metric “recall@k.”
- Normalize vectors consistently if using cosine similarity; document whether the system uses cosine, inner product, or L2 internally.

### 5.4 Measurement plan

| Metric | Definition | Measurement notes |
|---|---|---|
| **Recall@k** | Overlap between approximate top-`k` and exact top-`k`, divided by `k` | Report mean and distribution across queries; use identical query IDs |
| **Latency** | Time per query, client-side | Report p50, p95, p99; exclude warm-up; state whether network is included |
| **QPS** | Queries per second at a fixed concurrency and recall target | Report at iso-recall, not at arbitrary parameter settings |
| **Index build time** | Wall-clock time to build/load the index | Separate data loading from index construction where possible |
| **Index size** | On-disk size of the index/collection | Use the same vector count and metadata where possible |
| **Memory** | Resident memory during querying | Record peak RSS; note OS cache effects |
| **Ingestion throughput** | Vectors (and metadata) inserted per second | Include indexing overhead; report batch size |
| **Filter latency** | Latency for filtered queries at low/medium/high selectivity | Define selectivity precisely (for example, 1%, 10%, 50%) |
| **Update/delete** | Time and visibility after modifying/deleting vectors | Check recall and read-after-write behavior |
| **Semantic quality** (optional) | nDCG@10 or MRR on MS MARCO qrels | Separate from ANN recall; only if qrels are prepared |

### 5.5 Fairness and reproducibility rules

1. **Same inputs:** identical vector files, IDs, metadata, query IDs, and `k` for every system.
2. **Same hardware:** one machine; run systems sequentially; do not benchmark while other workloads are running.
3. **Pinned versions:** Docker images and client libraries pinned; record versions and configuration in the repository.
4. **Equal tuning budget:** pre-register a small parameter grid and a time/attempt limit per system. Report both default and tuned results.
5. **Separate phases:** measure data loading, index build, and query serving separately. Do not hide indexing time inside query latency.
6. **Warm-up and repetitions:** warm up the index and client; run at least three measured repetitions; report median and p95/p99 rather than only the mean.
7. **Cache policy:** state whether the OS/page cache was cleared between runs; if not, keep it consistent and acknowledge the effect.
8. **Cloud vs local:** separate network latency from server latency; do not present a cloud system as directly comparable to an in-process library without a caveat.
9. **Exact ground truth:** verify recall against brute-force results; keep the ground-truth script under version control.
10. **Log everything:** command, config, version, host, start/end time, exit code, errors, and run ID.
11. **No silent exclusions:** if a system fails or a run is invalid, record it and explain the exclusion.
12. **FAISS caveat:** treat FAISS as an ANN/library baseline, not as a database with filtering, transactions, or operational features.

### 5.6 Analysis and visualization plan

- **Iso-recall comparisons:** compare latency and QPS at the same recall target (for example, recall@10 ≥ 0.90 and ≥ 0.95). This is fairer than comparing each system at its default settings.
- **Pareto frontier:** plot recall versus p95 latency and recall versus QPS; highlight dominated configurations.
- **Scaling curves:** latency/QPS versus dataset size, dimensionality, `k`, and concurrency; identify saturation points.
- **Filter sensitivity:** recall and latency at low/medium/high filter selectivity; explain pre- vs post-filtering effects.
- **Resource profiles:** build time, index size, and memory; normalize per million vectors where useful.
- **Functional matrix:** supported/partial/not supported, with a short evidence note and documentation citation.
- **Decision matrix:** priorities (scale, latency, transactions, filtering, cost, operational simplicity) mapped to recommended categories, not arbitrary numeric scores.
- **Statistics:** report medians and confidence intervals; use paired comparisons by query ID where appropriate; avoid p-value fishing.
- **Visual quality:** readable fonts, consistent colors, units, error bars, and captions that stand alone. Generate figures from scripts so they can be regenerated after a rerun.

---

## 6. Three-week schedule

This is a 21-day sprint. Day 1 is the first working day after the group confirms the plan; map the days to actual dates. **Submit by Day 20 and keep Day 21 as a buffer.** Daily gates replace the weekly gates of a longer project, and scope is frozen after Day 5.

| Day | Focus | Key tasks | Lead / support | Gate and deliverable |
|---|---|---|---|---|
| **1** | Kickoff and scope | Confirm rubric, length, citation style, template, and AI-use policy; finalize title, RQs, scope, and system list; create repository and Kanban board; assign sections; start literature search | Yohannes (lead); all | Scope/RQ freeze; repository live; section ownership confirmed |
| **2** | Sources and access | Literature search; annotated bibliography; dataset download and license check; check hardware, Docker, Atlas, and database access; install pgvector and MongoDB; start harness | Hayredin (literature); Bemnet (infra); all | 10+ candidate sources; data available; two systems reachable |
| **3** | Setup and drafting | Install Qdrant and FAISS; harness skeleton and data loader; begin embedding generation; draft Sections 2–3 | Bemnet (lead); Hayredin; all | All four core systems reachable; embeddings started; Sections 2–3 draft |
| **4** | Ground truth and pilot | Exact ground truth; load 10% of data; pilot latency/recall; finalize parameter grid; draft Section 4 | Bemnet and Nahom (lead); all | Pilot runs on at least two systems; Section 4 draft |
| **5** | Pilot gate | Complete pilot on all four systems; fix blocking issues; methodology v1; decide whether optional Milvus/Redis are feasible | Bemnet/Nahom (lead); all | Go/no-go on each system; methodology locked; optional systems only if core is stable |
| **6** | Pilot analysis and writing | Analyze pilot; finish Sections 2–3; start Section 5; verify exact ground truth | Nahom (analysis); Hayredin/Bemnet | Sections 2–3 draft; Section 5 outline; pilot report |
| **7** | Week 1 gate | Review pilot; start core runs; draft Section 4; review Sections 2–3 | Yohannes (gate); all | Reproducible pilot; core runs begin; Sections 2–3 revised |
| **8** | Core runs | Run SIFT1M and MS MARCO core configurations; three repetitions; save raw logs and configs | All system owners; Nahom | At least 50% of core runs complete; logs/configs saved |
| **9** | Core runs complete | Finish core runs; begin data cleaning; check missing configurations | All system owners; Nahom | 80–100% of core runs complete; no missing logs |
| **10** | Analysis and first figures | Clean/process data; confidence intervals; figures/tables v1; draft Sections 5–6 | Nahom (lead); Bemnet | Clean dataset; first figures; Sections 5–6 draft |
| **11** | Results and discussion | Finish Section 6; draft Section 7; review results against RQs | Nahom (lead); all | Section 6 full draft; Section 7 outline |
| **12** | Integration | Draft Sections 1, 8, and abstract; assemble full report; reproducibility check of harness | Yohannes (lead); all | Full draft v0; every section has text; harness runs from README |
| **13** | Full-draft review | Cross-review; RQ coverage; reference cleanup; identify missing experiments and weak claims | All; Yohannes/Hayredin | Reviewer comments assigned; gap list |
| **14** | Week 2 gate | Revise; finish full draft v1; decide what to cut; confirm data completeness | Yohannes (lead); all | Full draft v1; complete core data; cut list agreed |
| **15–16** | Revision and repair | Respond to reviews; rerun missing/invalid experiments; finalize figures, tables, and citations; draft appendices | All; Bemnet/Nahom | Near-final v2; no missing data; appendices started |
| **17** | Reproducibility and formatting | Complete Appendices A–D; code map; contribution/AI statement; formatting and cross-references | Bemnet/Yohannes | Reproducibility package; appendices complete; repository tagged |
| **18** | Proofread and PDF | Proofread; citation check; title page; TOC and lists; generate PDF; verify page numbers | Yohannes/Hayredin | Complete PDF draft; no orphan citations |
| **19** | Final QA | Numbers match tables; figures readable; plagiarism check; AI-use disclosure; final corrections | All; Yohannes | Submission-ready PDF; checklist complete |
| **20** | Submit | Submit; prepare slides/demo; archive files and confirmation | Yohannes (lead); all | Submission confirmation; presentation ready |
| **21** | Contingency only | Buffer for submission-system issues or a short extension; no new experiments | Yohannes | Final backup and confirmation |

### 6.1 Critical path

**Scope/RQs → system access → harness + data → pilot → core runs → analysis → full draft → revision → submission**

Practical consequences:

- Start system installation and dataset downloads on Day 1; they are the most common source of slippage.
- Write Sections 2–5 while the benchmark runs; do not wait for all results.
- Freeze systems and datasets after Day 5. No new system after Day 5.
- Stop experiments after Day 16 even if some stretch runs are unfinished; use Days 17–20 for writing and QA.
- If the full draft is not assembled by Day 14, freeze experiments and prioritize the report.

### 6.2 Fallback plan

**If the group is behind by Day 5**

- Use the minimum viable benchmark in Section 5.1: three systems (PostgreSQL + pgvector, MongoDB, Qdrant), SIFT1M, two index settings, three repetitions, `k=10`.
- Keep a small MS MARCO subset only if the embeddings and ground truth are already ready; otherwise use it for a qualitative semantic-search example rather than a full benchmark.
- Drop Milvus and Redis unless they are already installed and passing the pilot.

**If a system cannot be installed or run**

- Replace it only if a same-category alternative can be running within one day; otherwise document the exclusion and adjust the claims.
- Do not quietly remove a system from the results. State the exclusion in Section 5.2 and Section 7.4.
- If MongoDB Atlas cloud is the only option, keep it and label network latency separately; do not compare it directly with local systems without that caveat.

**If experiments are blocked entirely**

- Pivot to a systematic literature and secondary-benchmark comparison with a small illustrative experiment, if the instructor permits it.
- Revise the title and claims to match the evidence; do not present published vendor numbers as your own measurements.
- State the change in the contribution/limitations section.

---

## 7. Collaboration, version control, and quality management

### 7.1 Meetings and communication

- **Daily 15-minute stand-up:** each member states progress, the next task, and blockers; decisions are recorded immediately.
- **Weekly 45-minute review:** progress against the plan, data/results review, risks, and next-week priorities.
- **Agenda and minutes:** circulated at least 24 hours before the weekly review; decisions and action items recorded in a shared document.
- **Response expectation:** acknowledge messages within 12 hours on working days; escalate a blocker to the project lead the same day.
- **Decision rule:** routine decisions by the responsible owner; scope changes, system changes, and deadline changes require group agreement and a note in `decisions.md`.

### 7.2 Repository and data management

Suggested repository layout:

```text
trw-vector-db-study/
  README.md
  plan/
  literature/
  data/
    raw/            # gitignored; checksums and source notes
    processed/
  embeddings/
  systems/
    postgres/
    mongodb/
    qdrant/
    milvus/
    faiss/
  benchmark/
  results/
    raw/
    processed/
  figures/
  report/
  references/
  decisions.md
  contributions.md
```

Rules:

- Raw data and large embedding files stay out of Git; record download URLs, checksums, and licenses.
- Every run gets a run ID: system, dataset, index, parameter set, repetition, date, and host.
- Raw results are immutable; processing scripts generate cleaned tables and figures.
- Back up the repository and raw results at least twice a week to a second location.
- Tag the final reproducible version (`v1.0`) before submission.

### 7.3 Writing and citation workflow

- Use one shared document (Word/Google Docs/Overleaf) with heading styles, track changes, and comments. Do not exchange multiple conflicting files by chat.
- Each section author moves the draft to “Review” when complete; the reviewer returns comments within 48 hours; the author resolves them and marks the section “Done.”
- Use Zotero (group library) with the IEEE style; export the bibliography from Zotero at the end. Never hand-type a reference unless it has been checked.
- Cite primary sources for technical claims, official documentation for product features, and independent benchmarks for performance claims. Label vendor benchmarks as vendor claims.
- Date-stamp web documentation and record the access date; the vector database market changes quickly.
- Use a consistent voice, tense, abbreviation list, decimal precision, and unit format. The editor (Yohannes) performs the final consistency pass.
- Generate figures from scripts, export at high resolution, and caption them so they can be understood without the body text. Refer to every figure and table in the text.
- **AI-use policy:** if AI tools are used for brainstorming, editing, or code assistance, disclose according to the instructor's policy. Verify every fact, citation, and number; never fabricate references, results, or logs.

### 7.4 Quality gates and definition of done

**Section-level definition of done**

- The section fulfills the purpose assigned in Section 3.
- Every factual claim is supported by a citation or by the group's own data.
- Terms are defined at first use; abbreviations match the list.
- Figures/tables are numbered, captioned, referenced, and readable in grayscale.
- Numbers match the processed data and are reported with units and precision.
- The assigned reviewer has signed off and all comments are resolved.
- The section follows the template and IEEE citation style.

**Report-level definition of done**

- Title page, abstract, keywords, TOC, lists of figures/tables, and abbreviations are complete and up to date.
- RQ1–RQ4 are answered explicitly in 8.2 and supported by evidence in Sections 6–7.
- All figures/tables are referenced; all references are cited; all citations appear in the reference list.
- Limitations and threats to validity are stated; conclusions do not exceed the evidence.
- Appendices contain the configuration, full results, query examples, and reproducibility information.
- Contribution statement and AI-use disclosure (if required) are included.
- Plagiarism check is complete; the PDF opens correctly and meets the submission naming rule.

### 7.5 Contribution accountability

- Maintain `contributions.md` with date, task, hours, artifact, and reviewer sign-off.
- Update it at least twice a week, not at the end of the project.
- The final Appendix E summarizes contributions by section, experiment, analysis, and review.
- If the workload becomes unbalanced, reassign tasks at the daily stand-up and record the change; do not wait until the final week.

### 7.6 Rubric alignment

| Typical rubric area | Where it is addressed | Lead |
|---|---|---|
| Problem definition and research questions | 1, 2.2–2.4, 8.2 | Yohannes |
| Literature review and research gap | 2, 3, references | Hayredin |
| Methodology and rigor | 5, Appendix A/D | Bemnet |
| Results and analysis | 6, Appendix B | Nahom |
| Discussion, recommendations, limitations | 7 | Nahom |
| Writing, structure, citations, formatting | Whole document | Yohannes/Hayredin |
| Teamwork and contribution | Contribution log, Appendix E | All |

---

## 8. Risk register

| Risk | Likelihood / impact | Mitigation | Owner |
|---|---|---|---|
| System installation or version incompatibility (Atlas Vector Search, Milvus resources) | High / High | Start on Day 1; use Docker and pinned versions; keep a same-category fallback; document deviations | Bemnet/Hayredin |
| Hardware limits (RAM/CPU/disk) | Medium / High | Target 16 GB RAM and SSD; run systems sequentially; use 50K/1M subsets; drop optional datasets | Bemnet |
| Unfair or invalid benchmark | Medium / High | Pre-register protocol; same data/hardware/query IDs; equal tuning budget; exact ground truth; pilot | Bemnet/Nahom |
| Scope creep | High / Medium | Freeze systems/datasets after Day 5; optional list; no new systems after Day 5 | Yohannes |
| Schedule slippage | Medium / High | Daily gates; minimum viable benchmark; write in parallel; drop stretch items first; submit Day 20 | Yohannes |
| Data loss or corrupted results | Low / High | Git, checksums, immutable raw data, twice-weekly backups, run IDs | Bemnet |
| Citation or factual errors | Medium / Medium | Zotero, second-reviewer check, DOI/URL verification, date-stamped docs | Hayredin |
| Unequal contribution | Medium / Medium | Kanban, twice-weekly contribution log, reassignment, final contribution statement | Yohannes |
| Cloud cost or access limits | Medium / Medium | Local-first; free tiers; budget cap; avoid paid embedding APIs | Hayredin/Yohannes |
| AI-generated inaccuracies or undisclosed use | Medium / High | Verify all output; never fabricate data/citations; follow disclosure policy | All |

---

## 9. Deliverables and final submission checklist

### 9.1 Deliverables

1. This work plan and a one-page project charter.
2. Annotated bibliography and source matrix (20+ sources by Day 5; 25–35 by submission).
3. Benchmark repository: harness, configs, Docker files, raw/processed results, analysis notebook.
4. Full report in the required format (PDF plus source).
5. Presentation slides and, if useful, a short demo of the same query across two systems.
6. Contribution statement and AI-use disclosure (if required).
7. Optional: reproducibility archive with a README, commit hash, and expected runtime.

### 9.2 Final submission checklist

- [ ] Title page complete and consistent with the approved title.
- [ ] Abstract is 150–250 words, has no citations, and states the key findings.
- [ ] 5–7 keywords are listed.
- [ ] TOC, list of figures/tables, and abbreviations are updated.
- [ ] All required sections and subsections are present and numbered.
- [ ] RQ1–RQ4 are answered explicitly in 8.2.
- [ ] Every figure/table is numbered, captioned, referenced, and readable.
- [ ] Every citation appears in the reference list and vice versa.
- [ ] IEEE (or instructor-required) style is applied consistently.
- [ ] Appendices A–E are complete.
- [ ] Contribution statement and AI-use disclosure are included.
- [ ] Plagiarism check is complete.
- [ ] PDF opens, fonts are embedded, page numbers are correct, and the file name follows the course rule.
- [ ] Submission confirmation and a backup copy are saved.

---

## 10. Items to confirm with the instructor

1. Exact submission deadline and whether a 21-day plan is realistic.
2. Word/page limit and required template.
3. Citation style: IEEE or ACM.
4. Whether a hands-on benchmark is required, or a literature-based comparison is acceptable.
5. Hardware/software access and any cloud budget or restrictions.
6. AI-use and disclosure policy.
7. Whether individual contribution assessment or peer evaluation is required.
8. Whether the report should include a glossary, acknowledgments, or an ethics statement.

---

## Appendix A. Suggested literature starting points

Locate and verify the full bibliographic details before citing; this is a starting list, not a final reference list.

- **Semantic search and embeddings:** Sentence-BERT (Reimers & Gurevych), CLIP (Radford et al.), RAG (Lewis et al.), MS MARCO (Nguyen et al.), SIFT (Lowe), GloVe (Pennington et al.).
- **ANN and indexing:** HNSW (Malkov & Yashunin), FAISS (Johnson, Douze, & Jégou), product quantization (Jégou, Douze, & Schmid), LSH (Indyk & Motwani), DiskANN (Subramanya et al.), ScaNN (Guo et al.).
- **Benchmarks and surveys:** ANN-Benchmarks (Aumüller, Bernhardsson, & Faithfull), VectorDBBench, recent surveys of vector database management systems, and independent benchmark papers.
- **Official documentation:** PostgreSQL/pgvector, MongoDB Atlas Vector Search, Qdrant, Milvus, FAISS, and Redis. Record the version and access date.
- **Evaluation and methodology:** sources on benchmark methodology, recall@k, confidence intervals, and threats to validity in empirical computer science.

**Search strategy:** IEEE Xplore, ACM Digital Library, Google Scholar, Scopus, and arXiv; use snowballing from highly cited papers; prioritize peer-reviewed work and independent benchmarks; treat vendor blogs and benchmark pages as claims to verify, not as neutral evidence.

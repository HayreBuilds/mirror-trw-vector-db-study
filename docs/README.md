# docs/ — research, method and report text

This folder holds written work. Sources are in `sources/`; datasets in `data/`; code in `benchmark/`
and `scripts/`.

| Path | What it is | Canonical for |
|---|---|---|
| `research/systems.md` | fact sheets for the six systems | system capabilities |
| `research/algorithms.md` | exact, LSH, HNSW, IVF/PQ, ScaNN, DiskANN, filtering | algorithm explanations |
| `research/datasets-and-metrics.md` | SIFT1M, MS MARCO, MiniLM, metric definitions | data and metrics |
| `methods/benchmark-protocol.md` | the pre-registered protocol | how the benchmark is run |
| `report/README.md` | the 61 components, owners, reviewers, status | report structure |
| `report/*.md` | the chapters | report text |
| `report/full-draft.md` | assembled draft for review/export | assembly only, never a second source |

## Rules

1. **Research is raw material.** A dossier may be rough; the report chapter must be polished and must
   not contain a claim that is absent from `sources/evidence-map.md`.
2. **One chapter, one file.** Do not create `chapter-6-v2.md`. Edit the chapter.
3. **No results before the run.** `⟦TBD — T-0xx⟧` is correct; a plausible number is misconduct.
4. **The protocol is frozen on Day 4.** Changes are deviations, not edits.
5. **`full-draft.md` is generated or assembled.** It is not edited independently; the chapters are.
6. **No `.docx` copy of a `.md` chapter.** Export the PDF from one source of truth at the end.

# figures/ — generated, never screenshots

Every figure is produced by `scripts/make_figures.py` from `results/processed/`. The script is the
source of truth; the PDF/PNG is an export. If a number changes, rerun the script; do not edit the
image.

## Planned figures

| ID | File | Content | Script | Source table |
|---|---|---|---|---|
| Fig. 1 | `fig-01-pipeline.pdf` | ingest → embed → index → retrieve → rerank | `make_figures.py` | — (diagram) |
| Fig. 2 | `fig-02-landscape.pdf` | technology landscape | `make_figures.py` | — (diagram) |
| Fig. 3 | `fig-03-indexes.pdf` | HNSW / IVF / PQ concepts | `make_figures.py` | — (diagram) |
| Fig. 4 | `fig-04-workflow.pdf` | benchmark workflow and timing points | `make_figures.py` | protocol §7 |
| Fig. 5 | `fig-05-recall-latency.pdf` | recall vs p95, Pareto frontier | `make_figures.py` | `processed/main.csv` |
| Fig. 6 | `fig-06-concurrency.pdf` | QPS/latency vs concurrency | `make_figures.py` | `processed/scaling.csv` |
| Fig. 7 | `fig-07-resources.pdf` | memory, index size, build time | `make_figures.py` | `processed/runs.csv` |
| Fig. 8 | `fig-08-decision.pdf` | decision tree | `make_figures.py` | Table 10 |

## Rules

- Vector PDF for plots; PNG only if the template requires it. 300 dpi if raster.
- Font size ≥ 8 pt at final print size; line width ≥ 1 pt; colour-blind-safe palette.
- Axes labelled with quantity and unit (`p95 latency (ms)`), not `time`.
- Caption stands alone: what, on what data, with what `n`.
- Readable in grayscale: use markers and line styles, not colour alone.
- No title inside the image; the caption is the title.
- Every figure is referenced in the text before it appears.

## Regenerate

```bash
python scripts/process_results.py
python scripts/make_figures.py --input results/processed --output figures
```

If the script cannot reproduce a figure from the committed inputs, the figure is not evidence.

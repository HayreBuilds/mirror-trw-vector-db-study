#!/usr/bin/env python3
"""Generate figures from processed results. No screenshots, no hand-edited plots.

If results/processed/main.csv is empty, this prints a message and exits 0: a
figure without data is worse than no figure.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists() or path.stat().st_size == 0:
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def number(value: str) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def setup_matplotlib():
    try:
        import matplotlib
    except ImportError:
        print("matplotlib is not installed; install benchmark/requirements.txt", file=sys.stderr)
        return None
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.labelsize": 9,
            "axes.titlesize": 10,
            "legend.fontsize": 8,
            "figure.dpi": 150,
            "savefig.bbox": "tight",
        }
    )
    return plt


def fig_recall_latency(rows: list[dict[str, str]], out: Path, plt) -> None:
    fig, ax = plt.subplots(figsize=(6, 4))
    markers = ["o", "s", "^", "D", "v", "P"]
    for index, row in enumerate(rows):
        recall = number(row.get("recall_mean", ""))
        p95 = number(row.get("latency_p95_ms", ""))
        if recall is None or p95 is None:
            continue
        label = f"{row['system']} {row['index']} k={row['k']}"
        ax.scatter(p95, recall, marker=markers[index % len(markers)], label=label)
    ax.set_xlabel("p95 query latency (ms)")
    ax.set_ylabel("Recall@k")
    ax.set_ylim(0, 1.02)
    ax.grid(True, alpha=0.3)
    if ax.get_legend_handles_labels()[0]:
        ax.legend(loc="lower right", frameon=False)
    fig.savefig(out / "fig-05-recall-latency.pdf")
    plt.close(fig)


def fig_resources(rows: list[dict[str, str]], out: Path, plt) -> None:
    usable = [r for r in rows if number(r.get("index_size_bytes", "")) is not None]
    if not usable:
        return
    labels = [f"{r['system']}\n{r['index']}" for r in usable]
    sizes = [float(r["index_size_bytes"]) / (1024 ** 3) for r in usable]
    fig, ax = plt.subplots(figsize=(6, 3.6))
    ax.bar(range(len(labels)), sizes)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=20, ha="right")
    ax.set_ylabel("Index size (GiB)")
    ax.grid(True, axis="y", alpha=0.3)
    fig.savefig(out / "fig-07-resources.pdf")
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate figures from processed results.")
    parser.add_argument("--input", default=str(ROOT / "results/processed"))
    parser.add_argument("--output", default=str(ROOT / "figures"))
    args = parser.parse_args()
    rows = read_csv(Path(args.input) / "main.csv")
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    if not rows:
        print("No processed results yet; no figures generated. This is expected before Day 5.")
        return 0
    plt = setup_matplotlib()
    if plt is None:
        return 1
    fig_recall_latency(rows, out, plt)
    fig_resources(rows, out, plt)
    print(f"Generated figures in {out} from {len(rows)} processed rows.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

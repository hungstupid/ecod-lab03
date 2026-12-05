"""Rebuild the vector figures in the Vietnamese report from tracked scores."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from statistics import fmean

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter
from sklearn.metrics import average_precision_score, precision_recall_curve

ROOT = Path(__file__).resolve().parents[2]
PAPER = "ecod-paper"
BACKGROUND = "ecod-background-train"
ENTRY_NAMES = {
    "ai4i": "AI4I",
    "breastw": "Breastw",
    "cardio": "Cardio",
    "ionosphere": "Ionosphere",
    "mammography": "Mammography",
    "satimage-2": "Satimage-2",
}
INK = "#243946"
ORANGE = "#9a3e24"
FIGURE_META = {"Creator": "ECOD Lab03 · generate_figures.py", "CreationDate": None}


def records(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def paired_main6_deltas(path):
    values = {}
    for row in records(path):
        if row["model"] not in (PAPER, BACKGROUND):
            continue
        key = (row["dataset"], int(row["seed"]), row["model"])
        if row["status"] != "complete" or key in values:
            raise ValueError(f"Incomplete or duplicate paired run in {path}: {key}")
        values[key] = float(row["ap"])
    expected = {
        (dataset, seed, model)
        for dataset in ENTRY_NAMES
        for seed in range(5)
        for model in (PAPER, BACKGROUND)
    }
    if values.keys() != expected:
        raise ValueError(f"Unexpected Main6 run matrix in {path}")
    return {
        dataset: fmean(
            values[dataset, seed, BACKGROUND] - values[dataset, seed, PAPER]
            for seed in range(5)
        )
        for dataset in ENTRY_NAMES
    }


def decimal_comma(value, position):
    return f"{value:g}".replace(".", ",").replace("-", "−")


def plot_main6(output):
    report = ROOT / "reports/week2"
    validation = paired_main6_deltas(report / "main6-per-run.csv")
    test = paired_main6_deltas(report / "heldout-main6-per-run.csv")
    entries = sorted(ENTRY_NAMES, key=test.__getitem__)
    positions = np.arange(len(entries))

    fig, ax = plt.subplots(figsize=(3.45, 2.22))
    fig.subplots_adjust(left=0.30, right=0.96, bottom=0.22, top=0.83)
    ax.axvline(0, color="0.4", linewidth=0.85)
    ax.scatter([validation[e] for e in entries], positions + 0.12,
               s=27, facecolors="white", edgecolors=INK, linewidth=1.1,
               marker="o", label="Xác thực", zorder=3)
    ax.scatter([test[e] for e in entries], positions - 0.12,
               s=24, color=ORANGE, marker="s", label="Kiểm tra giữ riêng", zorder=3)
    ax.set_yticks(positions, [ENTRY_NAMES[entry] for entry in entries])
    ax.set_ylim(-0.5, len(entries) - 0.5)
    ax.set_xlim(-0.035, 0.84)
    ax.set_xticks(np.arange(5) / 5)
    ax.xaxis.set_major_formatter(FuncFormatter(decimal_comma))
    ax.set_xlabel("ΔAP (Background − Paper)")
    ax.grid(axis="y", color="0.87", linewidth=0.6)
    ax.legend(loc="lower left", bbox_to_anchor=(-0.26, 1.025), ncol=2,
              frameon=False, borderaxespad=0)
    fig.savefig(output, metadata=FIGURE_META)
    plt.close(fig)


def plot_external(output):
    week4 = ROOT / "reports/week4"
    summary = {
        (row["dataset"], row["method"]): float(row["ap"])
        for row in records(week4 / "summary.csv")
    }
    styles = (
        ("paper", "Paper", "#606060", (0, (4, 2))),
        ("background", "Background", INK, "-"),
        ("pca", "PCA 50/50", ORANGE, (0, (5, 1.6, 1.2, 1.6))),
        ("pca_only", "PCA-only", "#565069", (0, (1, 2))),
    )

    fig, axes = plt.subplots(ncols=2, figsize=(7.12, 2.55), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.10, right=0.98, bottom=0.23, top=0.77, wspace=0.18)
    for ax, (key, name) in zip(axes, (("htru2", "HTRU2"), ("page-blocks", "PageBlocks"))):
        scores = records(week4 / f"{key}-scores.csv")
        labels = np.array([int(row["y_true"]) for row in scores])
        if len({int(row["row_id"]) for row in scores}) != len(scores):
            raise ValueError(f"Duplicate evaluation row IDs for {key}")
        ax.axhline(float(labels.mean()), color="0.70", linewidth=0.7, zorder=1)
        for method, legend, color, line in styles:
            values = np.array([float(row[method]) for row in scores])
            ap = average_precision_score(labels, values)
            np.testing.assert_allclose(ap, summary[key, method], atol=1e-12, rtol=0)
            precision, recall, _ = precision_recall_curve(labels, values)
            ax.step(recall[::-1], precision[::-1], where="pre", linewidth=1.2,
                    color=color, linestyle=line, label=legend)
        ax.set_title(name, pad=6, fontweight="bold")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1.02)
        ax.set_xticks(np.linspace(0, 1, 6))
        ax.set_yticks(np.linspace(0, 1, 5))
        ax.xaxis.set_major_formatter(FuncFormatter(decimal_comma))
        ax.yaxis.set_major_formatter(FuncFormatter(decimal_comma))
        ax.grid(color="0.90", linewidth=0.5)
    axes[0].set_ylabel("Precision")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, frameon=False)
    fig.supxlabel("Recall", x=0.54, y=0.045, fontsize=9)
    fig.savefig(output, metadata=FIGURE_META)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    paths = args.output_dir / "main6-deltas.pdf", args.output_dir / "external-pr.pdf"
    if any(path.exists() for path in paths):
        parser.error("Choose an output directory without existing report figures.")
    with matplotlib.rc_context({
        "font.family": "DejaVu Serif",
        "font.size": 9,
        "legend.fontsize": 8.4,
        "axes.labelcolor": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "0.40",
        "xtick.color": INK,
        "ytick.color": INK,
        "pdf.fonttype": 42,
    }):
        plot_main6(paths[0])
        plot_external(paths[1])


if __name__ == "__main__":
    main()

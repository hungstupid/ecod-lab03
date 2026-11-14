"""Generate auditable CSV, Markdown, LaTeX and plots from validation scores."""

import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from .artifacts import load_runs


def aggregate(runs):
    groups = defaultdict(list)
    for run in runs:
        m = run["meta"]
        groups[(m["dataset"], m["model"], m["protocol"], m["backend"])].append(run)
    summaries = []
    for key, members in sorted(groups.items()):
        row = dict(zip(("dataset", "model", "protocol", "backend"), key))
        row.update(n_runs=len(members), seeds=",".join(str(r["meta"]["seed"]) for r in members),
                   is_demo=members[0]["meta"]["is_demo"])
        values = {
            "ap": [r["metrics"]["ap"] for r in members],
            "roc_auc": [r["metrics"]["roc_auc"] for r in members],
            "fit_seconds": [r["meta"]["fit_seconds"] for r in members],
            "score_seconds": [r["meta"]["score_seconds"] for r in members],
            "total_seconds": [r["meta"]["fit_seconds"] + r["meta"]["score_seconds"] for r in members],
            "prevalence": [float(np.mean(r["y"])) for r in members],
        }
        for name, values_for_metric in values.items():
            row[name + "_mean"] = float(np.mean(values_for_metric))
            row[name + "_std"] = float(np.std(values_for_metric, ddof=1)) if len(members) > 1 else None
        summaries.append(row)
    return summaries


def select_examples(run):
    """Select 2 strongest true positives and 2 mistakes, preferring FP and FN.

    This is descriptive error analysis, not threshold tuning. Preserve row IDs
    and feature values to allow checking against the original run.
    """
    meta, y, scores = run["meta"], run["y"], run["scores"]
    if "threshold" not in meta:
        return [], "No train-derived threshold; cannot classify TP/FP/FN."
    threshold = float(meta["threshold"]) * (1 if meta["score_direction"] == "higher" else -1)
    predicted = scores >= threshold
    tp = sorted(np.flatnonzero((y == 1) & predicted), key=lambda i: (-scores[i], run["rows"][i]["row_id"]))
    fp = sorted(np.flatnonzero((y == 0) & predicted), key=lambda i: (-scores[i], run["rows"][i]["row_id"]))
    fn = sorted(np.flatnonzero((y == 1) & ~predicted), key=lambda i: (scores[i], run["rows"][i]["row_id"]))
    mistakes = []
    if fp:
        mistakes.append(("FP", fp[0]))
    if fn:
        mistakes.append(("FN", fn[0]))
    remaining = [("FP", i) for i in fp[1:]] + [("FN", i) for i in fn[1:]]
    mistakes.extend(remaining[:max(0, 2 - len(mistakes))])
    selected = [("TP", i) for i in tp[:2]] + mistakes
    result = []
    for category, index in selected:
        result.append({"dataset": meta["dataset"], "seed": meta["seed"],
                       "protocol": meta["protocol"], "category": category,
                       "row_id": run["rows"][index]["row_id"], "y_true": int(y[index]),
                       "anomaly_score": float(scores[index]), "threshold": threshold,
                       "features": {k[3:]: v for k, v in run["rows"][index].items() if k.startswith("x__")}})
    message = f"TP={len(tp)}, FP={len(fp)}, FN={len(fn)}; selected {min(2, len(tp))} correct detections and {len(mistakes)} mistakes."
    return result, message


def write_csv(path, rows):
    if not rows:
        return
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def tex_escape(value):
    mapping = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
               "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(mapping.get(char, char) for char in str(value))


def format_metric(row, name, *, latex=False):
    std = row[name + "_std"]
    mean = row[name + "_mean"]
    return f"{mean:.4f}" + ((r" $\pm$ " if latex else " ± ") + f"{std:.4f}" if std is not None else " (n=1)")


def plots(runs, summaries, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.metrics import precision_recall_curve, roc_curve

    datasets = sorted({r["dataset"] for r in summaries})
    for index, dataset in enumerate(datasets):
        rows = [r for r in summaries if r["dataset"] == dataset]
        fig, axes = plt.subplots(1, 3, figsize=(13, 4), constrained_layout=True)
        labels = [f"{r['model']}\n{r['protocol']}\n{r['backend']}" for r in rows]
        for ax, metric, label in zip(axes, ("ap", "roc_auc", "total_seconds"), ("AP", "ROC-AUC", "Fit + scoring (s)")):
            ax.bar(range(len(rows)), [r[metric + "_mean"] for r in rows],
                   yerr=[r[metric + "_std"] or 0 for r in rows], capsize=4)
            ax.set_xticks(range(len(rows)), labels, fontsize=7)
            ax.set_ylabel(label)
            if metric != "total_seconds":
                ax.set_ylim(0, 1.08)
        title = ("DEMO — " if rows[0]["is_demo"] else "") + dataset + " | validation | mean ± sample SD"
        fig.suptitle(title)
        fig.savefig(output / f"dataset-{index:02d}.png", dpi=160)
        plt.close(fig)
    # Curves are separate per seed, never concatenate overlapping splits.
    ecod = sorted((r for r in runs if r["meta"]["model"] == "ecod"),
                  key=lambda r: (r["meta"]["dataset"], r["meta"]["protocol"], r["meta"]["seed"]))
    for index, run in enumerate(ecod):
        fig, axes = plt.subplots(1, 2, figsize=(8, 3.5), constrained_layout=True)
        precision, recall, _ = precision_recall_curve(run["y"], run["scores"])
        fpr, tpr, _ = roc_curve(run["y"], run["scores"])
        axes[0].step(recall, precision, where="post", label=f"AP={run['metrics']['ap']:.4f}")
        axes[0].axhline(np.mean(run["y"]), color="gray", linestyle="--", label="Prevalence reference")
        axes[0].set(xlabel="Recall", ylabel="Precision", xlim=(0, 1), ylim=(0, 1.05))
        axes[1].plot(fpr, tpr, label=f"AUC={run['metrics']['roc_auc']:.4f}")
        axes[1].plot([0, 1], [0, 1], "--", color="gray")
        axes[1].set(xlabel="False positive rate", ylabel="True positive rate", xlim=(0, 1), ylim=(0, 1.05))
        for ax in axes:
            ax.legend(fontsize=8)
        m = run["meta"]
        fig.suptitle(f"{'DEMO — ' if m['is_demo'] else ''}{m['dataset']} | {m['protocol']} | seed={m['seed']}")
        fig.savefig(output / f"curves-{index:02d}.png", dpi=160)
        plt.close(fig)


def generate_report(root, output, *, require_complete=False, make_plots=True):
    runs = load_runs(root, require_complete=require_complete)
    summaries = aggregate(runs)
    output = Path(output)
    # A fresh directory prevents stale figures surviving a changed input set.
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"Choose an empty output directory: {output}")
    output.mkdir(parents=True, exist_ok=True)
    demo = runs[0]["meta"]["is_demo"]
    title = "DEMO / SYNTHETIC — NOT BENCHMARK RESULTS" if demo else "VALIDATION RESULTS — NOT FINAL TEST"
    lines = [f"# {title}", "", "Mean ± sample standard deviation (ddof=1). Ranking scores: higher = more anomalous.",
             "Fit and scoring exclude loading, preprocessing, plotting and metric computation.",
             "Splits may overlap; SD is descriptive variability, not a confidence interval.", "",
             "| Dataset | Model | Protocol | Backend | Runs | AP | ROC-AUC | Fit (s) | Score (s) | Total (s) |",
             "|---|---|---|---|---:|---:|---:|---:|---:|---:|"]
    latex = ["% " + title, r"\begin{tabular}{llllrrr}", r"\hline",
             r"Dataset & Model & Protocol & Backend & AP & AUC & Time (s) \\", r"\hline"]
    for row in summaries:
        values = [row[k] for k in ("dataset", "model", "protocol", "backend", "n_runs")]
        values += [format_metric(row, k) for k in ("ap", "roc_auc", "fit_seconds", "score_seconds", "total_seconds")]
        lines.append("| " + " | ".join(str(v).replace("|", "\\|").replace("\n", " ") for v in values) + " |")
        latex.append(" & ".join([tex_escape(row[k]) for k in ("dataset", "model", "protocol", "backend")] +
                                [format_metric(row, k, latex=True) for k in ("ap", "roc_auc", "total_seconds")]) + r" \\")
    latex.extend([r"\hline", r"\end{tabular}"])
    per_run, examples, hashes = [], [], {}
    lines += ["", "## Coverage", ""]
    for row in summaries:
        lines.append(f"- {row['dataset']} / {row['model']} / {row['protocol']}: seeds {row['seeds']} ({row['n_runs']}/5).")
    unavailable = []
    for path in sorted(Path(root).rglob("run.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        if record.get("status") in ("blocked", "error"):
            unavailable.append({"artifact": str(path), "status": record["status"],
                                "reason": record.get("blocked_reason", record.get("error", ""))})
    if unavailable:
        lines += ["", "Unavailable runs (excluded from averages, never replaced with zero):", ""]
        for record in unavailable:
            lines.append(f"- {record['artifact']}: {record['status']} — {record['reason']}")
    lines += ["", "## ECOD examples", "", "Selection: first two highest-scoring TP; highest-scoring FP and lowest-scoring FN when present.",
              "Threshold is fixed from training scores, using score >= threshold. AP/AUC do not use it.", ""]
    for run in runs:
        m = run["meta"]
        hashes.update(run["input_hashes"])
        per_run.append({**{k: m[k] for k in ("dataset", "model", "protocol", "backend", "seed", "split_id", "fit_seconds", "score_seconds")},
                        "split_content_sha256": m.get("split_content_sha256", ""),
                        "saved_metrics_verified": m.get("saved_metrics_verified", "not supplied"),
                        **run["metrics"], "n_validation": len(run["y"]), "n_anomalies": int(run["y"].sum()),
                        "prevalence": float(np.mean(run["y"])), "artifact": str(run["path"])})
        if m["model"] != "ecod":
            continue
        chosen, status = select_examples(run)
        examples.extend(chosen)
        lines += [f"### {m['dataset']} / {m['protocol']} / seed {m['seed']}", "", status, "",
                  "| Case | Row ID | Label | Anomaly score | Train threshold | Features |",
                  "|---|---|---:|---:|---:|---|"]
        for e in chosen:
            features = json.dumps(e["features"], ensure_ascii=False).replace("|", "\\|")
            lines.append(f"| {e['category']} | {e['row_id']} | {e['y_true']} | {e['anomaly_score']:.6f} | {e['threshold']:.6f} | {features} |")
        lines.append("")
    if make_plots:
        plots(runs, summaries, output)
        lines += ["## Figures", ""]
        for path in sorted(output.glob("*.png")):
            lines += [f"![{path.stem}]({path.name})", ""]
    write_csv(output / "summary.csv", summaries)
    write_csv(output / "per_run.csv", per_run)
    (output / "examples.json").write_text(json.dumps(examples, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (output / "summary.tex").write_text("\n".join(latex) + "\n", encoding="utf-8", newline="\n")
    (output / "summary.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8", newline="\n")
    provenance = {"generated_at_utc": datetime.now(timezone.utc).isoformat(), "is_demo": demo,
                  "complete_week1_required": require_complete, "n_runs": len(runs),
                  "unavailable_runs": unavailable,
                  "input_sha256": hashes, "runs": [r["meta"] for r in runs]}
    (output / "provenance.json").write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return summaries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--require-complete", action="store_true", help="Require 120 real week-1 runs.")
    parser.add_argument("--no-plots", action="store_true")
    args = parser.parse_args()
    try:
        summary = generate_report(args.input, args.output, require_complete=args.require_complete, make_plots=not args.no_plots)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(2, f"Evaluation failed: {exc}\n")
    print(f"Generated {len(summary)} dataset/model/protocol groups in {args.output}")


if __name__ == "__main__":
    main()

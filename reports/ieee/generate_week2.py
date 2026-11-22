"""Generate the IEEE inputs from locked validation summaries and checked raw scores."""
import argparse
import csv
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from ecod_lab.data.benchmark import load_entry
from ecod_lab.data.datasets import sha256_file
from ecod_lab.data.preprocessing import make_preprocessor
from ecod_lab.models import ECODBackground
from experiments.week2 import digest, fold, sources

REPORT = ROOT / "reports/ieee"
LABELS = {
    "ecod-paper": "Paper", "ecod-background-train": "Background",
    "isolation-forest": "IF", "lof": "LOF", "hbos-numpy": "HBOS",
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def tex_escape(text):
    return text.replace("_", r"\_").replace("&", r"\&").replace("%", r"\%")


def write_rows(name, rows):
    (REPORT / name).write_text("".join(row + r" \\" + "\n" for row in rows), encoding="utf-8")


def inputs(lock, data_dir):
    stored_digest = lock["lock_sha256"]
    if digest({k: v for k, v in lock.items() if k != "lock_sha256"}) != stored_digest:
        raise ValueError("Lock digest differs")
    if lock["code_hashes"] != sources():
        raise ValueError("Source differs from locked experiment")
    suites = {}
    for suite in lock["suites"]:
        output = Path(suite["output"])
        for file_name, checksum in {
            "run_manifest.json": suite["manifest_sha256"],
            "expected_matrix.json": suite["expected_matrix_sha256"],
            "verification.json": suite["verification_sha256"],
            **suite["summary_hashes"],
        }.items():
            if sha256_file(output / file_name) != checksum:
                raise ValueError(f"Changed report input: {output / file_name}")
        config = read_json(output / "run_manifest.json")["config"]
        proof = read_json(output / "verification.json")
        if proof["test_scored"] is not False or proof["expected"] != proof["completed"]:
            raise ValueError("Report needs complete validation only")
        with (output / "summary.csv").open(encoding="utf-8", newline="") as stream:
            rows = {(r["dataset"], r["model"]): r for r in csv.DictReader(stream)}
        suites[config["suite"]] = (output, config, rows)

    output, config, _ = suites["main6"]
    entry = next(e for e in config["datasets"] if e["id"] == "ai4i")
    seed = config["seeds"][0]
    path = output / entry["id"] / f"seed_{seed}" / "ecod-background-train"
    proof_record = next(r for r in read_json(output / "verification.json")["records"]
                        if r["path"] == (path / "run.json").relative_to(output).as_posix())
    if sha256_file(path / "run.json") != proof_record["sha256"]:
        raise ValueError("Changed example metadata")
    return suites, explain_cases(path, entry, seed, data_dir)


def explain_cases(path, entry, seed, data_dir):
    metadata = read_json(path / "run.json")
    scores_path = path / "validation_scores.npz"
    if sha256_file(scores_path) != metadata["scores_sha256"]:
        raise ValueError("Changed example scores")
    data, ids = load_entry(entry, data_dir)
    partition = fold(entry, data, ids, seed, data_dir)
    prep = make_preprocessor()
    train = prep.fit_transform(data.X[partition["train"]])
    model = ECODBackground(reference_mode="train").fit(train)
    query = prep.transform(data.X[partition["validation"]])
    state = model.explain(query)
    with np.load(scores_path, allow_pickle=False) as raw:
        np.testing.assert_array_equal(raw["row_indices"], ids[partition["validation"]])
        np.testing.assert_array_equal(raw["y_true"], data.y[partition["validation"]])
        np.testing.assert_allclose(state["scores"], raw["scores"], atol=1e-12, rtol=1e-12)
        np.testing.assert_allclose(state["contributions"].sum(axis=1), raw["scores"], atol=1e-12)
        scores, truth, row_ids = raw["scores"], raw["y_true"], raw["row_indices"]
    if metadata["threshold_source"] != "train":
        raise ValueError("Examples require a train-only threshold")
    threshold = metadata["threshold"]
    np.testing.assert_allclose(threshold, np.quantile(model.decision_function(train), .95), atol=1e-12)
    detected = scores >= threshold
    abbreviations = {
        "Air temperature [K]": "Air temp.", "Process temperature [K]": "Process temp.",
        "Rotational speed [rpm]": "Speed", "Torque [Nm]": "Torque",
        "Tool wear [min]": "Tool wear",
    }
    examples = []
    for kind, positive, raised in [("TP", 1, True), ("FP", 0, True),
                                    ("FN", 1, False), ("TN", 0, False)]:
        matching = np.flatnonzero((truth == positive) & (detected == raised))
        if len(matching) == 0:
            continue
        index = matching[0]
        contributions = state["contributions"][index]
        top = int(np.argmax(contributions))
        feature = metadata["retained_feature_names"][top]
        examples.append(f"{kind} & {row_ids[index]} & {scores[index]:.3f} & "
                        f"{abbreviations.get(feature, tex_escape(feature))} ({contributions[top]:.3f})")
    (REPORT / "week2-case-threshold.tex").write_text(f"{threshold:.3f}", encoding="utf-8")
    return examples


def render(suites, cases):
    _, main, rows = suites["main6"]
    groups = []
    for name in [entry["id"] for entry in main["datasets"]]:
        for metric, label in [("ap", "AP"), ("roc_auc", "AUC")]:
            cells = [f"{tex_escape(name)} {label}"]
            for model in LABELS:
                row = rows[name, model]
                cells.append(f"${float(row[metric+'_mean']):.3f}\\pm"
                             f"{float(row[metric+'_sample_sd']):.3f}$")
            groups.append(" & ".join(cells))
    write_rows("week2-main6.tex", groups)
    write_rows("week2-cases.tex", cases)

    macro = []
    extremes = {}
    paragraphs = []
    fig, axes = plt.subplots(1, 2, figsize=(7, 3.2), layout="constrained")
    for ax, (suite, (output, config, rows)) in zip(axes, suites.items()):
        summary = read_json(output / "summary.json")
        for model in config["models"]:
            name = model["name"]
            m = summary["macro_average_of_dataset_means"][name]
            members = [row for (_, method), row in rows.items() if method == name]
            fit = np.mean([float(row["fit_seconds_mean"]) for row in members]) * 1000
            score = np.mean([float(row["score_seconds_mean"]) for row in members]) * 1000
            macro.append(f"{suite} & {LABELS[name]} & {m['ap']:.3f} & {m['roc_auc']:.3f} & {fit:.2f} & {score:.2f}")
        outcomes = summary["background_minus_paper_dataset_counts"]
        datasets = [entry["id"] for entry in config["datasets"]]
        deltas = {
            metric: {d: float(rows[d, "ecod-background-train"][metric + "_mean"]) -
                        float(rows[d, "ecod-paper"][metric + "_mean"]) for d in datasets}
            for metric in ("ap", "roc_auc")
        }
        order = sorted(datasets, key=deltas["ap"].get)
        for metric, color, marker, label in [("ap", "#174f7d", "o", "AP"),
                                             ("roc_auc", "#a85016", "x", "ROC-AUC")]:
            ax.scatter(range(len(order)), [deltas[metric][d] for d in order],
                       s=14, c=color, marker=marker, label=label)
        ax.axhline(0, color="#333333", linewidth=.7)
        ax.set_title(f"{suite} ({len(order)} entries)")
        ax.set_xlabel("Entry rank by AP difference")
        ax.set_ylabel("Background minus Paper")
        ax.legend(fontsize=8)
        ax.grid(axis="y", alpha=.25)
        extremes[suite] = {"outcomes": outcomes, "deltas": deltas}
        paper = summary["macro_average_of_dataset_means"]["ecod-paper"]
        bg = summary["macro_average_of_dataset_means"]["ecod-background-train"]
        counts = ["/".join(str(outcomes[m].get(k, 0)) for k in ("gain", "tie", "loss"))
                  for m in ("ap", "roc_auc")]
        auc_deltas = deltas["roc_auc"]
        worst_auc = min(auc_deltas, key=auc_deltas.get)
        best_ap = order[-1]
        paragraphs.append(
            f"{suite}: background macro AP {bg['ap']:.3f} versus {paper['ap']:.3f} "
            f"and AUC {bg['roc_auc']:.3f} versus {paper['roc_auc']:.3f}. "
            f"Gain/tie/loss counts are {counts[0]} for AP and {counts[1]} for AUC. "
            f"The largest mean AP gain is {tex_escape(best_ap)} "
            f"({deltas['ap'][best_ap]:+.3f}); the largest mean AUC loss is "
            f"{tex_escape(worst_auc)} ({auc_deltas[worst_auc]:+.3f})."
        )
    write_rows("week2-macro.tex", macro)
    (REPORT / "week2-discussion.tex").write_text("\n\n".join(paragraphs) + "\n", encoding="utf-8")
    fig.savefig(REPORT / "week2-deltas.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
    (ROOT / "reports/week2/deltas.json").write_text(json.dumps(extremes, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", type=Path, default=Path("experiments/week2-lock.json"))
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    args = parser.parse_args()
    render(*inputs(read_json(args.lock), args.data_dir))


if __name__ == "__main__":
    main()

"""Recompute Week 3 tables from the restored Issue #20 validation artifacts."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from statistics import mean, stdev

import numpy as np
from scipy.stats import rankdata

from ecod_lab.data.datasets import sha256_file
from ecod_lab.evaluation import ranking_metrics

ROOT = Path(__file__).resolve().parents[2]
PCA = "ecod-background-pca"
BACKGROUND = "ecod-background-train"
LABELS = {PCA: "Background + PCA", BACKGROUND: "Background", "ecod-paper": "ECODPaper",
          "isolation-forest": "IForest", "lof": "LOF", "hbos-numpy": "HBOS"}
METRICS = ("ap", "roc_auc")
TOL = 1e-12
RUNNER_REVISION = "e494c8629b699bb37d027b5288ad9a300bb997c4"
PCA_REVISION = "f0cb6f2f465fcffabd7ef2cd82d06eab6abddf05"
MANIFESTS = {
    "main6": "093b9896922abe486eb5a4da2bbee814ef86777c1e8b4de9f533ff084f52190f",
    "extended30": "dbfdf798f2c20d418b05a314b197727dcd1ca306b523aef1bd7d449c9a302349",
}
VERIFICATIONS = {
    "main6": "fdf5c75d1fe9a2a02991280c4ba527172c18b50eed34acc86d0e968ee246e28d",
    "extended30": "37d6676bdb16d8a2fb23edc84d8724dd313ad81e5cb9e0318a081b274b050c91",
}
RELEASE = "https://github.com/hungstupid/ecod-lab03/releases/tag/untagged-71c26c9957bae6735a2e"
CASES = {"ai4i": 1123, "mammography": 2229}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def require(condition, context):
    if not condition:
        raise ValueError(context)


def index(rows, key):
    result = {key(row): row for row in rows}
    require(len(result) == len(rows), "Duplicate artifact records")
    return result


def close(actual, expected, context):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=TOL, err_msg=str(context))


def outcome(delta):
    return "tie" if abs(delta) <= TOL else ("gain" if delta > 0 else "loss")


def case_row(dataset, folder, ids, labels, bg, proj, combined, d, r):
    i = np.flatnonzero(ids == CASES[dataset]).item()
    require(labels[i] == 1, f"{dataset}: pilot case label changed")
    ranks = [rankdata(-s, method="average")[i] for s in (bg, proj, combined)]
    return {
        "dataset": dataset, "seed": 0, "row_id": int(ids[i]), "label": 1,
        "n_validation": len(ids), "d": d, "r": r, "original_score_per_column": float(bg[i] / d),
        "pca_score_per_axis": float(proj[i] / r), "combined_score": float(combined[i]),
        "background_rank": float(ranks[0]), "pca_rank": float(ranks[1]), "combined_rank": float(ranks[2]),
        "background_file": f"{folder}/{BACKGROUND}/validation_scores.npz",
        "pca_file": f"{folder}/{PCA}/validation_scores.npz",
    }


def audit(directory, suite, pilot_dir):
    cfg = read_json(ROOT / f"experiments/week2-background-{suite}.json")
    datasets = cfg["datasets"] if suite == "main6" else read_json(ROOT / cfg["manifest"])["datasets"]
    models, seeds = list(LABELS) if suite == "main6" else list(LABELS)[:3], cfg["seeds"]
    entries = sorted(row["id"] for row in datasets)
    expected = {(d, s, m): f"{d}/seed_{s}/{m}" for d in entries for s in seeds for m in models}
    manifest_path = directory / "run_manifest.json"
    manifest = read_json(manifest_path)
    require(sha256_file(manifest_path) == MANIFESTS[suite]
            and manifest["runner_revision"] == RUNNER_REVISION and manifest["test_scored"] is False
            and manifest["model_sources"][PCA]["git_revision"] == PCA_REVISION
            and manifest["protocol"] == "fixed_train_validation_only", f"Invalid {suite} manifest")
    proof_path = directory / "verification.json"
    proof_object = read_json(proof_path)
    require(sha256_file(proof_path) == VERIFICATIONS[suite]
            and proof_object["manifest_sha256"] == MANIFESTS[suite] and not proof_object["failed"]
            and proof_object["test_scored"] is False, f"Invalid {suite} verification")
    proof = index(proof_object["records"], lambda row: row["path"])
    matrix = index(read_json(directory / "expected_matrix.json"),
                   lambda row: (row["dataset"], row["seed"], row["model"]))
    rows = index(read_csv(directory / "per_run.csv"),
                 lambda row: (row["dataset"], int(row["seed"]), row["model"]))
    require(expected == {key: row["path"] for key, row in matrix.items()} and expected.keys() == rows.keys()
            and set(proof) == {path + "/run.json" for path in expected.values()}, f"Incomplete {suite} matrix")

    metrics, cases = {}, []
    origins = Counter()
    pilot_max, pilot_count = 0.0, 0
    for dataset in entries:
        for seed in seeds:
            folder = f"{dataset}/seed_{seed}"
            split_path = directory / "splits" / dataset / f"seed_{seed}.npz"
            split_hash = sha256_file(split_path)
            with np.load(split_path, allow_pickle=False) as split:
                ids, train = split["validation_row_ids"], split["train_row_ids"]
                require(len(np.unique(ids)) == len(ids) and not np.intersect1d(ids, train).size, folder)
            reference = None
            for model in models:
                key = dataset, seed, model
                path = directory / expected[key]
                run_path, raw_path = path / "run.json", path / "validation_scores.npz"
                run, pinned = read_json(run_path), proof[expected[key] + "/run.json"]
                origin = "week3-run" if model == PCA else "week2-locked-baseline"
                require(sha256_file(run_path) == pinned["run_sha256"]
                        and sha256_file(raw_path) == pinned["scores_sha256"] == run["scores_sha256"]
                        and run["origin"] == pinned["origin"] == origin
                        and run["status"] == rows[key]["status"] == "complete" and run["test_scored"] is False
                        and run["reference_mode"] == "train" and run["split"] == "validation"
                        and run["score_direction"] == "higher_is_more_anomalous"
                        and run["model"]["name"] == model and run["model"]["score_direction"] == "higher"
                        and run["split_file_sha256"] == split_hash, f"Run metadata differs: {key}")
                context = (run["source_sha256"], run["data_content_sha256"], run["split_content_sha256"],
                           run["train_array_sha256"], run["validation_array_sha256"], run["preprocessing"])
                with np.load(raw_path, allow_pickle=False) as raw:
                    np.testing.assert_array_equal(raw["row_indices"], ids)
                    labels, values = raw["y_true"], raw["scores"]
                    np.testing.assert_array_equal(raw["raw_scores"], values)
                    if reference is None:
                        reference = context, labels, raw["X_validation"]
                    else:
                        require(context == reference[0], f"Fold context differs: {key}")
                        np.testing.assert_array_equal(labels, reference[1])
                        np.testing.assert_array_equal(raw["X_validation"], reference[2])
                    if model == PCA:
                        d, r = int(raw["d"].item()), int(raw["r"].item())
                        original, proj, combined = raw["original_scores"], raw["pca_scores"], values
                        close(original / d, raw["original_normalized_scores"], key)
                        close(proj / r, raw["pca_normalized_scores"], key)
                        close(combined, .5 * (original / d + proj / r), key)
                        state_path = path / "pca_state.npz"
                        require(sha256_file(state_path) == pinned["pca_state_sha256"] == run["pca_state_sha256"], key)
                        with np.load(state_path, allow_pickle=False) as state:
                            np.testing.assert_array_equal(state["train_row_ids"], train)
                    if model == BACKGROUND:
                        bg = values
                scores = ranking_metrics(labels, values)
                stored_metrics = read_json(path / "metrics.json")
                for metric, value in scores.items():
                    close(value, stored_metrics[metric], key)
                    close(value, float(rows[key][metric]), key)
                metrics[key] = scores
                origins[origin] += 1
            close(bg, original, folder)
            if suite == "main6" and dataset in CASES and seed == 0:
                cases.append(case_row(dataset, folder, ids, labels, bg, proj, combined, d, r))
            if suite == "main6" and pilot_dir is not None:
                with np.load(pilot_dir / dataset / f"seed_{seed}.npz", allow_pickle=False) as pilot:
                    np.testing.assert_array_equal(ids, pilot["row_ids"])
                    np.testing.assert_array_equal(labels, pilot["labels"])
                    for old, new in [("background", BACKGROUND), ("background_pca", PCA)]:
                        for metric, value in ranking_metrics(labels, pilot[old]).items():
                            close(value, metrics[dataset, seed, new][metric], (folder, old))
                    pilot_max = max(pilot_max, float(np.max(np.abs(combined - pilot["background_pca"]))))
                    pilot_count += 1

    published = index(read_csv(directory / "summary.csv"), lambda row: (row["dataset"], row["model"]))
    require(set(published) == {(d, m) for d in entries for m in models}, f"Incomplete {suite} summary")
    summary, paired, entry_deltas = [], [], {}
    for dataset in entries:
        for model in models:
            row = {"dataset": dataset, "model": model, "n_seeds": len(seeds)}
            for metric in METRICS:
                values = [metrics[dataset, seed, model][metric] for seed in seeds]
                for name, value in [("mean", mean(values)), ("sample_sd", stdev(values))]:
                    field = f"{metric}_{name}"
                    close(value, float(published[dataset, model][field]), (dataset, model, field))
                    row[field] = value
            summary.append(row)
        deltas = []
        for seed in seeds:
            row = {"dataset": dataset, "seed": seed}
            for metric in METRICS:
                bg, pca = (metrics[dataset, seed, model][metric] for model in (BACKGROUND, PCA))
                row.update({f"background_{metric}": bg, f"pca_{metric}": pca, f"delta_{metric}": pca - bg})
            row["ap_outcome"] = outcome(row["delta_ap"])
            deltas.append(row["delta_ap"])
            paired.append(row)
        entry_deltas[dataset] = mean(deltas)
    macro = {model: {metric: mean(row[metric + "_mean"] for row in summary if row["model"] == model)
                     for metric in METRICS} for model in models}
    proof_summary = {
        "runs": len(metrics), "origins": dict(origins), "test_scored": False,
        "run_manifest_sha256": MANIFESTS[suite], "verification_sha256": sha256_file(proof_path),
        "macro": macro, "macro_pca_minus_background": {k: macro[PCA][k] - macro[BACKGROUND][k] for k in METRICS},
        "entry_delta_ap": entry_deltas, "entry_outcomes": dict(Counter(map(outcome, entry_deltas.values()))),
        "pair_outcomes": dict(Counter(row["ap_outcome"] for row in paired)),
    }
    if pilot_count:
        proof_summary["pilot_comparison"] = {"folds": pilot_count, "metrics_match_atol": TOL,
                                            "max_abs_combined_score_delta": pilot_max}
    return summary, paired, cases, proof_summary


def math(value):
    return "$" + value + "$"


def latex_table(suite, summary, evidence):
    name, seed_count = ("Main6", 5) if suite == "main6" else ("Extended30", 10)
    models = list(evidence["macro"])
    records = index(summary, lambda row: (row["dataset"], row["model"]))
    end = r" \\"
    lines = [
        "% Generated by reports/week3/build_results.py from the pinned Week 3 raw scores.",
        r"\begin{table*}[!t]\centering",
        rf"\caption{{{name} Week 3 validation ({seed_count} seeds per entry). Cells are AP and ROC-AUC mean $\pm$ sample SD. $\Delta$AP compares PCA to Background on the same splits.}}",
        rf"\label{{tab:week3-{suite}}}\scriptsize",
        r"\setlength{\tabcolsep}{2.3pt}",
        *([r"\resizebox{\textwidth}{!}{%"] if suite == "main6" else []),
        r"\begin{tabular}{l" + "rr" * len(models) + "r}", r"\hline",
        "Entry & " + " & ".join(rf"\multicolumn{{2}}{{c}}{{{LABELS[m]}}}" for m in models) + r" & $\Delta$AP" + end,
        " & " + " & ".join(["AP & AUC"] * len(models)) + " & " + end, r"\hline",
    ]
    for entry, delta in evidence["entry_delta_ap"].items():
        cells = []
        for model in models:
            group = records[entry, model]
            for metric in METRICS:
                center, sd = [f"{group[metric + '_' + stat]:.3f}".lstrip("0") for stat in ("mean", "sample_sd")]
                cells.append(math(center + r"\pm" + sd))
        lines.append(" & ".join([entry, *cells, math(f"{delta:+.3f}")]) + end)
    macro = [f"{evidence['macro'][m][k]:.3f}" for m in models for k in METRICS]
    lines.extend([r"\hline", " & ".join(["Macro", *macro, math(f"{evidence['macro_pca_minus_background']['ap']:+.3f}")])
                  + end, r"\hline", r"\end{tabular}"])
    if suite == "main6":
        lines.append("}")
    lines.append(r"\end{table*}")
    return "\n".join(lines) + "\n"


def latex_cases(cases):
    lines = [
        "% Generated from the two archived seed-0 validation vectors.",
        r"\begin{table}[!t]\centering",
        r"\caption{Positive validation rows at seed 0. Scores are divided by branch width. Ties share the average rank.}",
        r"\label{tab:week3-cases}\scriptsize",
        r"\begin{tabular}{lrrr}\hline",
        r"Entry and row ID & Original & PCA & Combined \\ \hline",
    ]
    for row in cases:
        label = "AI4I" if row["dataset"] == "ai4i" else "Mammography"
        parts = [f"{row[key]:.4f}" for key in ("original_score_per_column", "pca_score_per_axis", "combined_score")]
        ranks = [f"{row[key]:g}" for key in ("background_rank", "pca_rank", "combined_rank")]
        lines.extend([" & ".join([f"{label} {row['row_id']}", *parts]) + r" \\",
                      " & ".join(["Rank", *ranks]) + r" \\"])
    return "\n".join([*lines, r"\hline\end{tabular}\end{table}", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main6", required=True, type=Path)
    parser.add_argument("--extended30", required=True, type=Path)
    parser.add_argument("--pilot-scores", type=Path)
    parser.add_argument("--output", default=Path(__file__).parent, type=Path)
    parser.add_argument("--latex", default=ROOT / "reports/ieee", type=Path)
    args = parser.parse_args()
    results = {suite: audit(getattr(args, suite), suite, args.pilot_scores) for suite in MANIFESTS}
    args.output.mkdir(parents=True, exist_ok=True)
    args.latex.mkdir(parents=True, exist_ok=True)
    evidence = {"source": RELEASE, "runner_revision": RUNNER_REVISION, "pca_revision": PCA_REVISION,
                "metric_tolerance": TOL, "suites": {}}
    for suite, (summary, paired, cases, proof) in results.items():
        evidence["suites"][suite] = proof
        write_csv(args.output / f"{suite}-by-entry.csv", summary)
        write_csv(args.output / f"{suite}-paired.csv", paired)
        (args.latex / f"week3-{suite}.tex").write_text(latex_table(suite, summary, proof), encoding="utf-8", newline="\n")
        if suite == "main6":
            write_csv(args.output / "rank-cases.csv", cases)
            (args.latex / "week3-cases.tex").write_text(latex_cases(cases), encoding="utf-8", newline="\n")
        print(suite, proof["runs"], proof["macro_pca_minus_background"], proof["entry_outcomes"])
    (args.output / "provenance.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

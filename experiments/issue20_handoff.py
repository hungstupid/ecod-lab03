"""Generate Week 3 validation tables and rank-change examples from verified artifacts."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from math import isfinite
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.stats import rankdata

from ecod_lab.data.datasets import sha256_file
from experiments.issue20_benchmark import configuration, selected_matrix

BACKGROUND = "ecod-background-train"
PCA = "ecod-background-pca"
METRICS = ("ap", "roc_auc")
TIE_TOLERANCE = 1e-12
PILOT_ROWS = {"ai4i": 1123, "mammography": 2229}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_csv(path, rows):
    if not rows:
        return
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def read_runs(directory, suite):
    """Read completed metrics with exactly one row per cell in the official matrix."""
    manifest = read_json(directory / "run_manifest.json")
    if (
        manifest["suite"] != suite
        or manifest["protocol"] != "fixed_train_validation_only"
        or manifest["test_scored"] is not False
    ):
        raise ValueError(f"{directory}: expected {suite} validation-only artifacts")

    matrix = selected_matrix(configuration(suite), None, None)
    if read_json(directory / "expected_matrix.json") != matrix:
        raise ValueError(f"{directory}: invalid or incomplete {suite} matrix")
    proof = read_json(directory / "verification.json")
    if (proof["manifest_sha256"] != sha256_file(directory / "run_manifest.json")
            or proof["completed"] != len(matrix) or proof["failed"] or proof["test_scored"]):
        raise ValueError(f"{directory}: invalid verification proof")
    paths = {(row["dataset"], row["seed"], row["model"]): row["path"] for row in matrix}

    scores = {}
    with (directory / "per_run.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            key = row["dataset"], int(row["seed"]), row["model"]
            metrics = {metric: float(row[metric]) for metric in METRICS}
            if row["status"] != "complete" or key in scores or not all(map(isfinite, metrics.values())):
                raise ValueError(f"{directory}: invalid or duplicate run {key}")
            scores[key] = metrics
    if scores.keys() != paths.keys():
        raise ValueError(f"{directory}: per-run CSV differs from expected matrix")
    return scores, paths


def outcome(delta):
    if abs(delta) <= TIE_TOLERANCE:
        return "tie"
    return "gain" if delta > 0 else "loss"


def counts(rows, metric):
    found = Counter(outcome(row[f"delta_{metric}"]) for row in rows)
    return {name: found[name] for name in ("gain", "tie", "loss")}


def summarize(scores):
    by_dataset = defaultdict(list)
    by_model = defaultdict(list)
    pairs = []
    for dataset, seed, model in sorted(scores):
        if model == BACKGROUND:
            paired = {"dataset": dataset, "seed": seed}
            for metric in METRICS:
                bg = scores[dataset, seed, BACKGROUND][metric]
                pca = scores[dataset, seed, PCA][metric]
                delta = pca - bg
                paired.update({
                    f"background_{metric}": bg,
                    f"pca_{metric}": pca,
                    f"delta_{metric}": delta,
                    f"{metric}_outcome": outcome(delta),
                })
            pairs.append(paired)
            by_dataset[dataset].append(paired)
        by_model[model, dataset].append(scores[dataset, seed, model])

    entries = []
    for dataset, rows in by_dataset.items():
        entry = {"dataset": dataset, "pairs": len(rows)}
        for metric in METRICS:
            delta = mean(row[f"delta_{metric}"] for row in rows)
            entry.update({
                f"background_{metric}_mean": mean(row[f"background_{metric}"] for row in rows),
                f"pca_{metric}_mean": mean(row[f"pca_{metric}"] for row in rows),
                f"delta_{metric}": delta,
                f"{metric}_outcome": outcome(delta),
            })
        entries.append(entry)

    macro = defaultdict(lambda: defaultdict(list))
    for (model, _dataset), rows in by_model.items():
        for metric in METRICS:
            macro[model][metric].append(mean(row[metric] for row in rows))
    overview = {
        "runs": len(scores),
        "entries": len(entries),
        "pairs": len(pairs),
        "macro": {
            model: {metric: mean(values) for metric, values in metrics.items()}
            for model, metrics in sorted(macro.items())
        },
        "macro_delta_pca_minus_background": {
            metric: mean(row[f"delta_{metric}"] for row in entries)
            for metric in METRICS
        },
        "entry_counts": {metric: counts(entries, metric) for metric in METRICS},
        "paired_seed_counts": {metric: counts(pairs, metric) for metric in METRICS},
    }
    return pairs, entries, overview


def rank_cases(directory, paths):
    """Choose largest positive-row rank gain and loss per dataset across seeds."""
    candidates = defaultdict(list)
    pilot_cases = []
    branch_fields = (
        "original_scores", "pca_scores",
        "original_normalized_scores", "pca_normalized_scores",
    )
    for dataset, seed, model in sorted(paths):
        if dataset not in PILOT_ROWS or model != PCA:
            continue
        pca_path = Path(paths[dataset, seed, PCA]) / "validation_scores.npz"
        bg_path = Path(paths[dataset, seed, BACKGROUND]) / "validation_scores.npz"
        with (
            np.load(directory / pca_path, allow_pickle=False) as pca,
            np.load(directory / bg_path, allow_pickle=False) as bg,
        ):
            ids, labels = pca["row_indices"], pca["y_true"]
            np.testing.assert_array_equal(ids, bg["row_indices"])
            np.testing.assert_array_equal(labels, bg["y_true"])
            bg_scores, combined_scores = bg["scores"], pca["scores"]
            branches = {name: pca[name] for name in branch_fields}
            d, r = int(pca["d"].item()), int(pca["r"].item())
        background_ranks = rankdata(-bg_scores, method="average")
        pca_ranks = rankdata(-branches["pca_scores"], method="average")
        combined_ranks = rankdata(-combined_scores, method="average")
        changes = background_ranks - combined_ranks

        positions = []
        for sign in (1, -1):
            eligible = np.flatnonzero((labels == 1) & (sign * changes > 0))
            if eligible.size:
                row = min(eligible, key=lambda i: (-sign * changes[i], ids[i]))
                positions.append((row, "largest_positive_movement"))
        if seed == 0:
            positions.extend((row, "research_plan_pilot_row") for row in np.flatnonzero(ids == PILOT_ROWS[dataset]))

        for row, selection in positions:
            direction = {"gain": "raised", "tie": "unchanged", "loss": "lowered"}[outcome(changes[row])]
            record = {
                "dataset": dataset,
                "seed": seed,
                "row_id": int(ids[row]),
                "label": int(labels[row]),
                "selection": selection,
                "direction": direction,
                "d": d,
                "r": r,
                "ecod_background_score": float(bg_scores[row]),
                **{name.removesuffix("s"): float(scores[row]) for name, scores in branches.items()},
                "combined_score": float(combined_scores[row]),
                "n_validation": len(changes),
                "background_rank": float(background_ranks[row]),
                "pca_rank": float(pca_ranks[row]),
                "combined_rank": float(combined_ranks[row]),
                "rank_gain": float(changes[row]),
                "background_scores_file": bg_path.as_posix(),
                "pca_scores_file": pca_path.as_posix(),
            }
            if selection == "research_plan_pilot_row":
                pilot_cases.append(record)
            else:
                candidates[dataset, direction].append(record)

    return pilot_cases + [
        min(rows, key=lambda row: (-abs(row["rank_gain"]), row["seed"], row["row_id"]))
        for rows in candidates.values()
    ]


def generate(main6, extended30, output):
    """Write both suites separately. Run the benchmark verifier before this command."""
    output.mkdir(parents=True, exist_ok=False)
    overview = {
        "phase": "validation",
        "status": "integration-on-pinned-pca-input",
        "test_scored": False,
        "primary_metric": "ap",
        "delta": "PCA minus ECODBackground on matched entry and seed",
        "tie_absolute_tolerance": TIE_TOLERANCE,
        "macro_aggregation": "mean of dataset/entry means",
        "rank_cases_method": (
            "Seed-0 pilot rows AI4I 1123 and Mammography 2229 are reevaluated on the "
            "Week 3 integration validation scores. Additional examples are the largest movement "
            "for a positive row in each direction per dataset. Rank 1 is highest score. "
            "Tied scores share their average rank. Tied rank changes are ordered by seed and row ID."
        ),
        "suites": {},
    }
    for suite, directory in (("main6", main6), ("extended30", extended30)):
        scores, paths = read_runs(directory, suite)
        pairs, entries, results = summarize(scores)
        write_csv(output / f"{suite}-paired.csv", pairs)
        write_csv(output / f"{suite}-entry-deltas.csv", entries)
        # The existing runner summary supplies per-model, per-entry metrics and sample SD.
        results["input_files_sha256"] = {
            name: sha256_file(directory / name)
            for name in ("run_manifest.json", "expected_matrix.json", "per_run.csv",
                         "summary.csv", "verification.json")
        }
        overview["suites"][suite] = results
        if suite == "main6":
            cases = rank_cases(directory, paths)
            write_csv(output / "rank-cases.csv", cases)
            overview["rank_case_count"] = len(cases)

    (output / "overview.json").write_text(
        json.dumps(overview, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main6", type=Path, required=True)
    parser.add_argument("--extended30", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    generate(args.main6, args.extended30, args.output)


if __name__ == "__main__":
    main()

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
from experiments.issue20_benchmark import (
    PCA_REVISION, PCA_SHA256, configuration, require, selected_matrix,
)

BACKGROUND = "ecod-background-train"
PCA = "ecod-background-pca"
METRICS = ("ap", "roc_auc")
TIE_TOLERANCE = 1e-12
PILOT_ROWS = {"ai4i": 1123, "mammography": 2229}
HISTORICAL_PCA = {
    "git_revision": "1a641e424ba25a2a1af8571ea8aa68b689912e36",
    "sha256": "a60e0d5b333ddccb8b04cb7e21d27adb38cc68dbbaee8a18f4ebc70d311917f6",
}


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


def compare_scores(previous, current):
    for field in ("row_indices", "y_true", "X_validation", "original_scores", "d", "r"):
        np.testing.assert_array_equal(previous[field], current[field])
    old_scores, new_scores = previous["scores"], current["scores"]
    difference = np.abs(new_scores - old_scores)
    old_rank = rankdata(-old_scores, method="average")
    new_rank = rankdata(-new_scores, method="average")
    rank_shift = np.abs(new_rank - old_rank)
    positives = current["y_true"] == 1

    def tie_sizes(scores):
        _, inverse, size = np.unique(scores, return_inverse=True, return_counts=True)
        return size[inverse]

    return {
        "validation_rows": len(difference),
        "score_changed_rows": int(np.count_nonzero(difference)),
        "score_changed_rows_above_1e_12": int(np.count_nonzero(difference > TIE_TOLERANCE)),
        "max_abs_score_delta": float(difference.max()),
        "any_rank_changed_rows": int(np.count_nonzero(rank_shift)),
        "anomaly_rank_changed_rows": int(np.count_nonzero(rank_shift[positives])),
        "max_abs_rank_shift": float(rank_shift.max()),
        "max_abs_anomaly_rank_shift": float(rank_shift[positives].max(initial=0)),
        "tie_size_changed_rows": int(np.count_nonzero(tie_sizes(old_scores) != tie_sizes(new_scores))),
        "max_abs_pca_branch_delta": float(np.max(np.abs(current["pca_scores"] - previous["pca_scores"]))),
    }


def compare_revisions(suite, previous, current, scores, paths, entries, overview):
    old_scores, old_paths = read_runs(previous, suite)
    require(old_paths == paths, f"{suite}: old and new matrices differ")
    old_manifest, new_manifest = (read_json(folder / "run_manifest.json") for folder in (previous, current))
    for manifest, expected in ((old_manifest, HISTORICAL_PCA),
                               (new_manifest, {"git_revision": PCA_REVISION, "sha256": PCA_SHA256})):
        pin = manifest["model_sources"][PCA]
        require(all(pin[field] == value for field, value in expected.items()), "Wrong PCA provenance")
    for field in ("environment", "score_batch", "week2_lock_sha256", "week2_config_sha256",
                  "extended_manifest_sha256", "week2_verification_sha256"):
        require(old_manifest[field] == new_manifest[field], f"{suite}: incomparable manifests for {field}")
    require(all(old_scores[key] == scores[key] for key in scores if key[2] != PCA),
            f"{suite}: baseline metrics differ")

    rows = []
    for key, path in paths.items():
        dataset, seed, model = key
        if model != PCA:
            continue
        rel = Path(path)
        old_meta, new_meta = (read_json(root / rel / "run.json") for root in (previous, current))
        for field in ("source_sha256", "data_content_sha256", "split_content_sha256", "preprocessing",
                      "train_row_ids_sha256", "validation_row_ids_sha256", "train_array_sha256",
                      "validation_array_sha256", "effective_parameters"):
            require(old_meta[field] == new_meta[field], f"{rel}: incomparable {field}")
        with (np.load(previous / rel / "validation_scores.npz", allow_pickle=False) as old_raw,
              np.load(current / rel / "validation_scores.npz", allow_pickle=False) as new_raw):
            changes = compare_scores(old_raw, new_raw)

        row = {"suite": suite, "dataset": dataset, "seed": seed, "path": path, **changes}
        for metric in METRICS:
            row[f"old_{metric}"] = old_scores[key][metric]
            row[f"new_{metric}"] = scores[key][metric]
            row[f"delta_{metric}"] = row[f"new_{metric}"] - row[f"old_{metric}"]
        rows.append(row)

    _, old_entries, old_overview = summarize(old_scores)
    old_by_id = {entry["dataset"]: entry for entry in old_entries}
    entry_changes = []
    for entry in entries:
        old_entry = old_by_id[entry["dataset"]]
        item = {"suite": suite, "dataset": entry["dataset"]}
        for metric in METRICS:
            field = f"delta_{metric}"
            outcome_field = f"{metric}_outcome"
            for version, values in (("old", old_entry), ("new", entry)):
                item[f"{version}_{field}"] = values[field]
                item[f"{version}_{outcome_field}"] = values[outcome_field]
        entry_changes.append(item)

    counts = {
        name: sum(row[name] for row in rows)
        for name in ("validation_rows", "score_changed_rows", "score_changed_rows_above_1e_12",
                     "any_rank_changed_rows", "anomaly_rank_changed_rows", "tie_size_changed_rows")
    }
    counts.update({name: max(row[name] for row in rows)
                   for name in ("max_abs_score_delta", "max_abs_rank_shift", "max_abs_anomaly_rank_shift",
                                "max_abs_pca_branch_delta")})
    counts.update(pca_runs=len(rows), runs_with_changed_scores=sum(row["score_changed_rows"] > 0 for row in rows),
                  runs_with_changed_ranks=sum(row["any_rank_changed_rows"] > 0 for row in rows))
    counts["metrics"] = {
        metric: {
            "old_pca_macro": old_overview["macro"][PCA][metric],
            "new_pca_macro": overview["macro"][PCA][metric],
            "macro_change": overview["macro"][PCA][metric] - old_overview["macro"][PCA][metric],
            "runs_changed": sum(row[f"delta_{metric}"] != 0 for row in rows),
            "max_abs_run_change": max(abs(row[f"delta_{metric}"]) for row in rows),
            "entry_outcome_changes": [
                {key: item[key] for key in ("dataset", f"old_{metric}_outcome", f"new_{metric}_outcome")}
                for item in entry_changes if item[f"old_{metric}_outcome"] != item[f"new_{metric}_outcome"]
            ],
        } for metric in METRICS
    }
    counts["old_manifest_sha256"] = sha256_file(previous / "run_manifest.json")
    counts["new_manifest_sha256"] = sha256_file(current / "run_manifest.json")
    return rows, entry_changes, counts


def generate(main6, extended30, output, *, old_main6=None, old_extended30=None):
    """Write both suites separately. Run the benchmark verifier before this command."""
    require((old_main6 is None) == (old_extended30 is None), "Supply both historical suites together")
    output.mkdir(parents=True, exist_ok=False)
    revision_comparison = {
        "old_pca": HISTORICAL_PCA, "new_pca": {"git_revision": PCA_REVISION, "sha256": PCA_SHA256},
        "rank_rule": "Descending score with average rank for exact ties",
        "score_changes": "Exact float inequality, with a separate absolute threshold of 1e-12",
        "row_counts": "Validation observations across folds, including repeated IDs in different folds",
        "suites": {},
    }
    comparison_runs, comparison_entries = [], []
    overview = {
        "phase": "validation",
        "status": "verified-restored-pca-validation",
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
    for suite, directory, previous in (("main6", main6, old_main6),
                                       ("extended30", extended30, old_extended30)):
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
        if previous is not None:
            rows, changes, totals = compare_revisions(suite, previous, directory, scores, paths, entries, results)
            comparison_runs.extend(rows)
            comparison_entries.extend(changes)
            revision_comparison["suites"][suite] = totals
        if suite == "main6":
            cases = rank_cases(directory, paths)
            write_csv(output / "rank-cases.csv", cases)
            overview["rank_case_count"] = len(cases)

    if comparison_runs:
        write_csv(output / "pca-revision-runs.csv", comparison_runs)
        write_csv(output / "pca-revision-entries.csv", comparison_entries)
        (output / "pca-revision-comparison.json").write_text(
            json.dumps(revision_comparison, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (output / "overview.json").write_text(
        json.dumps(overview, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main6", type=Path, required=True)
    parser.add_argument("--extended30", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--old-main6", type=Path)
    parser.add_argument("--old-extended30", type=Path)
    args = parser.parse_args()
    generate(args.main6, args.extended30, args.output,
             old_main6=args.old_main6, old_extended30=args.old_extended30)


if __name__ == "__main__":
    main()

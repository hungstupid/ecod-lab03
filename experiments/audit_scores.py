"""Independently verify raw ranking metrics and paired benchmark comparisons."""

import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
from statistics import mean, stdev

import numpy as np
from scipy.stats import rankdata

from ecod_lab.data.datasets import load_dataset, sha256_file
from ecod_lab.data.splits import load_split
from ecod_lab.evaluation.reproduction_handoff import parse_reported_table, verify_trial_csv
from experiments import week2
from experiments.issue20_benchmark import PCA_MODEL, BACKGROUND, configuration
from experiments.reproduce_table4 import DATASETS, MODELS, split_trial
from experiments.week4_pca import METHODS, PLAN, load_split as load_week4_split


PAPER = "ecod-paper"
METRICS = ("ap", "roc_auc")
TIMINGS = ("fit_seconds", "score_seconds", "total_seconds")
SATIMAGE = {"satimage-2", "odds-satimage-2"}


def ranked_metrics(y, scores):
    """Accumulate whole tie groups, with half credit for a tied ROC pair."""
    if (y.ndim != 1 or scores.shape != y.shape or not np.isfinite(scores).all()
            or not np.array_equal(np.unique(y), [0, 1])):
        raise ValueError("Expected finite scores and both binary classes")
    order = np.argsort(scores)[::-1]
    sorted_scores = scores[order]
    end = np.r_[np.flatnonzero(sorted_scores[1:] != sorted_scores[:-1]), len(y) - 1]
    positives = np.cumsum(y[order], dtype=np.int64)[end]
    negatives = end + 1 - positives
    pos_step = np.diff(positives, prepend=0)
    neg_step = np.diff(negatives, prepend=0)
    ap = np.sum(pos_step * (positives / (end + 1))) / positives[-1]
    auc = np.sum(pos_step * (negatives[-1] - negatives + 0.5 * neg_step)) / (positives[-1] * negatives[-1])
    return {"ap": float(ap), "roc_auc": float(auc)}


def read_rows(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def index_rows(rows, key, expected):
    index = {key(row): row for row in rows}
    require(len(index) == len(rows) and index.keys() == expected,
            "Missing, unexpected or duplicate run/summary cells")
    return index


def close(actual, expected):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-12)


def verify_suite(path, cfg, phase, previous=None):
    matrix = {(cell["dataset"], cell["seed"], cell["model"]): cell["path"]
              for cell in week2.expected(cfg)}
    rows = index_rows(read_rows(path / "per_run.csv"),
                      lambda row: (row["dataset"], int(row["seed"]), row["model"]), matrix.keys())
    require({item.relative_to(path).as_posix() for item in path.rglob("run.json")}
            == {f"{directory}/run.json" for directory in matrix.values()}
            and not list(path.rglob("error.txt")), f"Incomplete suite at {path}")
    split = "test" if phase == "heldout" else "validation"
    scores, groups = {}, defaultdict(list)
    for key, directory in matrix.items():
        row = rows[key]
        meta = read_json(path / directory / "run.json")
        raw_path = path / directory / f"{split}_scores.npz"
        require(row["status"] == meta["status"] == "complete" and not row["error"]
                and meta["split"] == split and meta["test_scored"] == (split == "test")
                and sha256_file(raw_path) == meta["scores_sha256"], f"Invalid run {directory}")
        if previous is not None and key[2] != PCA_MODEL:
            original_meta = previous / directory / "run.json"
            require(sha256_file(original_meta) == meta["week2_run_sha256"]
                    and read_json(original_meta)["scores_sha256"] == meta["scores_sha256"],
                    f"Prior validation score mismatch {directory}")
        with np.load(raw_path, allow_pickle=False) as raw:
            require(len(np.unique(raw["row_indices"])) == len(raw["scores"]), f"Duplicate rows {directory}")
            metrics = ranked_metrics(raw["y_true"], raw["scores"])
        time = meta["timings_seconds"]
        measured = (time["fit"], time[f"score_{split}"], time["fit_plus_score"])
        require(np.isfinite(measured).all() and min(measured) >= 0.0, f"Invalid timing {directory}")
        close(measured[0] + measured[1], measured[2])
        values = {**metrics, **dict(zip(TIMINGS, measured))}
        close(list(values.values()), [float(row[name]) for name in values])
        scores[key] = metrics
        groups[key[0], key[2]].append(values)
    summary = index_rows(read_rows(path / "summary.csv"),
                         lambda row: (row["dataset"], row["model"]), groups.keys())
    macro = defaultdict(list)
    for key, group in groups.items():
        row = summary[key]
        require(int(row["completed"]) == int(row["observed"]) == len(group), f"Summary count {key}")
        means = {}
        for field in (*METRICS, *TIMINGS):
            values = [item[field] for item in group]
            means[field] = mean(values)
            close((means[field], stdev(values)),
                  (float(row[f"{field}_mean"]), float(row[f"{field}_sample_sd"])))
        macro[key[1]].append(means)
    macro = {model: {"n_datasets": len(entries), **{
        key: mean(row[key] for row in entries) for key in (*METRICS, *TIMINGS)
    }} for model, entries in macro.items()}
    saved = read_json(path / "summary.json")
    require(saved["expected"] == saved["observed"] == len(matrix)
            and saved["counts"] == {"complete": len(matrix)}, f"Incorrect count at {path}")
    for model, scores_by_model in macro.items():
        detail = saved["macro_average_of_dataset_means"][model]
        close([scores_by_model[key] for key in (*METRICS, "n_datasets")],
              [detail[key] for key in (*METRICS, "n_datasets")])
    return scores, macro


def paired(scores, trial_rows, phase, suite):
    result = {}
    for a, b in ((BACKGROUND, PAPER), (PCA_MODEL, BACKGROUND), (PCA_MODEL, PAPER)):
        groups = defaultdict(list)
        for (entry, seed, model), values in scores.items():
            if model == a:
                delta = {key: values[key] - scores[entry, seed, b][key] for key in METRICS}
                groups[entry].append(delta)
                trial_rows.append({"phase": phase, "suite": suite, "dataset": entry, "seed": seed,
                                   "candidate": a, "comparison": b, **delta})
        if not groups:
            continue
        by_entry = {entry: {metric: {"mean": mean(item[metric] for item in group),
                                    "sample_sd": stdev(item[metric] for item in group)}
                            for metric in METRICS} for entry, group in groups.items()}
        detail = {"entries": by_entry}
        for metric in METRICS:
            vals = [values[metric]["mean"] for values in by_entry.values()]
            detail[metric] = {"macro": mean(vals), "without_satimage_2": mean(
                val[metric]["mean"] for entry, val in by_entry.items() if entry not in SATIMAGE),
                "gain": sum(value > 1e-12 for value in vals), "loss": sum(value < -1e-12 for value in vals),
                "tie": sum(abs(value) <= 1e-12 for value in vals)}
        result[f"{a} - {b}"] = detail
    return result


def verify_rank_cases(path):
    verified = []
    for row in read_rows(week2.ROOT / "reports/week3/rank-cases.csv"):
        with (np.load(path / row["background_file"], allow_pickle=False) as bkg,
              np.load(path / row["pca_file"], allow_pickle=False) as pca):
            np.testing.assert_array_equal(bkg["row_indices"], pca["row_indices"])
            position, = np.flatnonzero(pca["row_indices"] == int(row["row_id"]))
            require(int(row["label"]) == bkg["y_true"][position] == pca["y_true"][position], "Wrong case label")
            close([rankdata(-bkg["scores"])[position], rankdata(-pca["pca_normalized_scores"])[position],
                   rankdata(-pca["scores"])[position]],
                  [float(row[key]) for key in ("background_rank", "pca_rank", "combined_rank")])
            close([pca[key][position] for key in ("original_normalized_scores", "pca_normalized_scores", "scores")],
                  [float(row[key]) for key in ("original_score_per_column", "pca_score_per_axis", "combined_score")])
        verified.append({"dataset": row["dataset"], "seed": int(row["seed"]), "row_id": int(row["row_id"])})
    return verified


def verify_week3_tables(suite, scores):
    folder = week2.ROOT / "reports/week3"
    groups = defaultdict(list)
    for (entry, _, model), values in scores.items():
        groups[entry, model].append(values)
    entries = index_rows(read_rows(folder / f"{suite}-by-entry.csv"),
                         lambda row: (row["dataset"], row["model"]), groups.keys())
    for key, rows in groups.items():
        row = entries[key]
        require(len(rows) == int(row["n_seeds"]), f"Week 3 summary count {key}")
        for metric in METRICS:
            values = [value[metric] for value in rows]
            close([mean(values), stdev(values)], [float(row[f"{metric}_mean"]), float(row[f"{metric}_sample_sd"])])
    pairs = index_rows(read_rows(folder / f"{suite}-paired.csv"), lambda row: (row["dataset"], int(row["seed"])),
                      {(entry, seed) for entry, seed, model in scores if model == PCA_MODEL})
    for (entry, seed), row in pairs.items():
        base, candidate = scores[entry, seed, BACKGROUND], scores[entry, seed, PCA_MODEL]
        for metric in METRICS:
            close([base[metric], candidate[metric], candidate[metric] - base[metric]],
                  [float(row[f"{name}_{metric}"]) for name in ("background", "pca", "delta")])
        delta_ap = candidate["ap"] - base["ap"]
        expected = "gain" if delta_ap > 1e-12 else "loss" if delta_ap < -1e-12 else "tie"
        require(row["ap_outcome"] == expected, f"Week 3 AP outcome {entry}/{seed}")


def verify_reproduction(path, data_dir):
    trials = week2.ROOT / "artifacts/reproduction-table4/trials.csv"
    source = week2.ROOT / "docs/reproduction-table4.md"
    checksum = trials.with_name("SHA256SUMS").read_text(encoding="utf-8").split()[0]
    require(sha256_file(trials) == checksum, "Published trial checksum differs")
    groups = verify_trial_csv(trials.read_text(encoding="utf-8"), parse_reported_table(source.read_text(encoding="utf-8")))
    methods = {model["name"]: model for model in MODELS}
    expected = {(dataset, trial, model) for dataset in DATASETS for trial in range(10) for model in methods}
    def key(row):
        return row["dataset"], int(row["trial"]), row["model"]

    locked = index_rows(read_rows(trials), key, expected)
    replay = index_rows(read_rows(path / "trials.csv"), key, expected)
    require(len(list((path / "scores").rglob("*.npz"))) == len(expected), "Unexpected replay files")
    require(read_json(path / "run.json")["environment"]["pyod"] == "3.6.7", "Wrong PyOD replay version")
    diffs = defaultdict(list)
    for name in DATASETS:
        dataset = load_dataset(name, data_dir / "raw")
        split, _ = load_split(dataset, data_dir / "splits", 0)
        pool = np.sort(np.r_[split["train"], split["validation"]])
        for trial in range(10):
            t, v = split_trial(dataset.y[pool], trial, 0.6)
            labels = dataset.y[pool[v]]
            for model, spec in methods.items():
                old, new = locked[name, trial, model], replay[name, trial, model]
                params = dict(spec["parameters"])
                if spec["seed_parameter"]:
                    params[spec["seed_parameter"]] = trial
                for row in (old, new):
                    require(row["status"] == "ok" and not row["error"]
                            and json.loads(row["effective_parameters"]) == params
                            and (model != "hbos" or row["backend"] == "pyod")
                            and [int(row[field]) for field in ("n_train", "n_eval", "n_anomaly_eval")]
                            == [len(t), len(v), int(labels.sum())], f"Reproduction trial differs: {name}/{trial}/{model}")
                with np.load(path / "scores" / name / f"trial_{trial}" / f"{model}.npz", allow_pickle=False) as raw:
                    np.testing.assert_array_equal(raw["y_true"], labels)
                    np.testing.assert_array_equal(raw["row_indices"], pool[v])
                    auc = ranked_metrics(labels, raw["scores"])["roc_auc"]
                close(auc, float(new["roc_auc"]))
                diffs[f"{name}/{model}"].append(abs(auc - float(old["roc_auc"])))
    return {"original_csv_trials": len(locked), "csv_groups": len(groups), "replay_raw_trials": len(replay),
            "matching_within_1e-12": sum(abs_diff <= 1e-12 for vals in diffs.values() for abs_diff in vals),
            "differences": {key: {"n": sum(v > 1e-12 for v in vals), "max_abs_auc": max(vals)}
                            for key, vals in diffs.items() if max(vals) > 1e-12}}


def verify_week4(path, sources):
    plan = read_json(PLAN)
    metadata = read_json(path / "provenance.json")
    checksums = [line.split() for line in (path / "SHA256SUMS").read_text(encoding="utf-8").splitlines()]
    expected = {f"{entry['id']}-scores.csv" for entry in plan["datasets"]} | {"summary.csv", "provenance.json"}
    require(len(checksums) == len(expected) and {name for _, name in checksums} == expected,
            "Wrong Week 4 checksum manifest")
    for digest, name in checksums:
        require(sha256_file(path / name) == digest, f"Week 4 checksum differs: {name}")
    summary = index_rows(read_rows(path / "summary.csv"), lambda row: (row["dataset"], row["method"]),
                         {(entry["id"], key) for entry in plan["datasets"] for key in METHODS})
    deltas = {}
    for entry in plan["datasets"]:
        name = entry["id"]
        _, y, _, evaluation = load_week4_split(entry, plan["partition"], sources, False)
        values = np.loadtxt(path / f"{name}-scores.csv", delimiter=",", skiprows=1)
        np.testing.assert_array_equal(values[:, 0], evaluation)
        np.testing.assert_array_equal(values[:, 1], y[evaluation])
        d = metadata["datasets"][name]["n_features"]
        close(values[:, 4], 0.5 * (values[:, 3] / d + values[:, 5]))
        metrics = {}
        for index, key in enumerate(METHODS, 2):
            metrics[key] = ranked_metrics(y[evaluation], values[:, index])
            close(list(metrics[key].values()), [float(summary[name, key][metric]) for metric in METRICS])
        deltas[name] = {f"{a} - {b}": {metric: metrics[a][metric] - metrics[b][metric] for metric in METRICS}
                        for a, b in (("background", "paper"), ("pca", "background"), ("pca", "paper"))}
    gains = {name: comparisons["pca - background"]["ap"] for name, comparisons in deltas.items()}
    passes = all(gain > 0 for gain in gains.values()) and mean(gains.values()) >= plan["min_mean_ap_gain"]
    for name, gain in gains.items():
        close(gain, metadata["confirmation"]["delta_ap"][name])
    close(mean(gains.values()), metadata["confirmation"]["mean_delta_ap"])
    require(passes == metadata["confirmation"]["passes"], "Week 4 decision differs")
    return {"deltas": deltas, "mean_pca_minus_background_ap": mean(gains.values()), "passes": passes}


def audit(historical, reproduction, week4, week4_sources, data_dir, output):
    comparisons, trial_rows = {}, []
    if historical is not None:
        for suite in ("main6", "extended30"):
            validation = historical / f"week2-background-{suite}-20261122"
            test = historical / "week2-background-test-20261122" / suite
            pca = historical / f"week3-pca-fixed-{suite}"
            for phase, folder in (("validation", validation), ("heldout", test), ("pca_validation", pca)):
                historical_report = week2.ROOT / "reports/week2"
                if phase != "pca_validation":
                    prefix = f"heldout-{suite}" if phase == "heldout" else suite
                    for name in ("per_run.csv", "summary.csv", "summary.json"):
                        published = historical_report / f"{prefix}-{name.replace('_', '-')}"
                        require(sha256_file(folder / name) == sha256_file(published),
                                f"Tracked Week 2 report differs: {published}")
                config = configuration(suite)
                if phase != "pca_validation":
                    config["models"] = [model for model in config["models"] if model["name"] != PCA_MODEL]
                scores, macro = verify_suite(folder, config, phase, validation if phase == "pca_validation" else None)
                if phase == "pca_validation":
                    verify_week3_tables(suite, scores)
                comparisons[f"{phase}_{suite}"] = {"runs": len(scores), "macro": macro,
                    "paired": paired(scores, trial_rows, phase, suite)}
        comparisons["rank_cases"] = verify_rank_cases(historical / "week3-pca-fixed-main6")
    if reproduction is not None:
        comparisons["reproduction"] = verify_reproduction(reproduction, data_dir)
    comparisons["week4"] = verify_week4(week4, week4_sources)
    output.mkdir(parents=True, exist_ok=False)
    (output / "score-audit.json").write_text(json.dumps(comparisons, indent=2) + "\n", encoding="utf-8")
    if trial_rows:
        with (output / "paired.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, list(trial_rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(trial_rows)
    print(f"Verified {sum(value['runs'] for value in comparisons.values() if 'runs' in value)} historical rows" if trial_rows
          else "Verified Week 4 checksums, scores and decision")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--historical", type=Path, help="Unpacked Week 2 and Week 3 release assets")
    parser.add_argument("--reproduction", type=Path, help="Completed Table IV replay with raw scores")
    parser.add_argument("--week4", type=Path, default=week2.ROOT / "reports/week4")
    parser.add_argument("--week4-sources", type=Path, default=Path("data/week4"))
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    audit(args.historical, args.reproduction, args.week4, args.week4_sources, args.data_dir, args.output)

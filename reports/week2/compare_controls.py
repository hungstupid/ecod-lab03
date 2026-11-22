"""Audit the frozen Week 2 validation and compare the historical weight controls."""

import argparse
import csv
import json
import math
from pathlib import Path
import statistics
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from ecod_lab.data.datasets import sha256_file
from ecod_lab.data.splits import split_content_sha256, validate_split
from ecod_lab.evaluation import ranking_metrics
from experiments.week2 import config, digest, expected, sources

PAPER = "ecod-paper"
BACKGROUND = "ecod-background-train"
RATIO = "ecod-ratio-A"
NEUTRAL = "ecod-neutral"
METRICS = ("ap", "roc_auc")
STATISTICS = (*METRICS, "fit_seconds", "score_seconds", "total_seconds")
SUITES = {"main6": (6, 5), "extended30": (30, 10)}
RATIO_SOURCE = "47a7825fa92cdd1f22efb034950a4d19d892d80257cad11e2035ed4e07f63895"
HISTORICAL_ARCHIVES = {
    "main6": "a683b5b9dfbd2cc58f82089a7065b25e7253ddcbb4696405edf18232e4906e4c",
    "extended30": "2f4abe96bd023ad59f1fabf89c5826b0ea63d523f785db024a928f2f28f768c0",
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_hash(path, expected_hash):
    require(sha256_file(path) == expected_hash, f"Checksum differs: {path}")


def check_numbers(actual, expected_values, where):
    np.testing.assert_allclose(actual, expected_values, rtol=1e-12, atol=1e-12,
                               equal_nan=False, err_msg=str(where))


def open_suite(path, cfg):
    manifest = read_json(path / "run_manifest.json")
    require(manifest["config"] == cfg, f"Config differs: {path}")
    matrix = expected(cfg)
    require(read_json(path / "expected_matrix.json") == matrix, f"Matrix differs: {path}")
    proof = read_json(path / "verification.json")
    proof_hashes = {row["path"]: row["sha256"] for row in proof["records"]}
    required = {cell["path"] + "/run.json" for cell in matrix}
    require(proof["completed"] == proof["expected"] == len(required) == len(proof["records"])
            and proof_hashes.keys() == required and proof["failed_or_missing"] == 0
            and proof["test_scored"] is False
            and proof["code_fingerprint"] == digest(manifest["code_hashes"]),
            f"Invalid validation proof: {path}")
    table = read_csv(path / "per_run.csv")
    rows = {(row["dataset"], int(row["seed"]), row["model"]): row for row in table}
    require(len(table) == len(rows) == len(required), f"Incomplete or duplicate CSV: {path}")
    return manifest, proof_hashes, rows


def read_run(root, suite, dataset, seed, model, split, split_file_hash,
             manifest, proof_hashes, rows):
    name = model["name"]
    relative = f"{dataset}/seed_{seed}/{name}/run.json"
    path = root / relative
    check_hash(path, proof_hashes[relative])
    meta = read_json(path)
    cfg = manifest["config"]
    require(meta["status"] == "complete" and meta["split"] == "validation"
            and meta["test_scored"] is False and meta["reference_mode"] == "train"
            and meta["score_convention"] == "higher_is_more_anomalous"
            and meta["protocol"] == cfg["protocol"] and meta["suite"] == suite
            and meta["dataset"] == dataset and meta["seed"] == seed and meta["model"] == model
            and meta["environment"] == manifest["environment"]
            and meta["config_sha256"] == cfg["config_sha256"]
            and meta["factory_source_sha256"] == manifest["factories"][name]["sha256"]
            and meta["metrics_source_sha256"] == manifest["code_hashes"]["src/ecod_lab/evaluation/metrics.py"]
            and meta["split_sha256"] == split_file_hash
            and meta["split_content_sha256"] == split_content_sha256(
                {key: split[key] for key in ("train", "validation", "test")}),
            f"Invalid run metadata: {path}")
    scores_path = path.with_name("validation_scores.npz")
    check_hash(scores_path, meta["scores_sha256"])
    with np.load(scores_path, allow_pickle=False) as raw:
        np.testing.assert_array_equal(raw["row_indices"], split["validation_row_ids"])
        np.testing.assert_array_equal(raw["scores"], raw["raw_scores"])
        scores, labels, features = raw["scores"], raw["y_true"], raw["X_validation"]
    computed = ranking_metrics(labels, scores)
    saved = read_json(path.with_name("metrics.json"))
    timing = meta["timings_seconds"]
    values = {**saved, "fit_seconds": timing["fit"], "score_seconds": timing["score_validation"],
              "total_seconds": timing["fit_plus_score"]}
    require(all(math.isfinite(value) and value >= 0 for value in timing.values()),
            f"Invalid timings: {path}")
    check_numbers([computed[key] for key in METRICS], [saved[key] for key in METRICS], path)
    check_numbers(timing["fit"] + timing["score_validation"], timing["fit_plus_score"], path)
    row = rows[dataset, seed, name]
    require(row["status"] == "complete", f"Non-complete CSV row: {path}")
    check_numbers([values[key] for key in STATISTICS], [float(row[key]) for key in STATISTICS], path)
    state = None
    if name in (BACKGROUND, RATIO, NEUTRAL):
        state_path = path.with_name("model_state.npz")
        check_hash(state_path, meta["model_state_sha256"])
        with np.load(state_path, allow_pickle=False) as raw:
            state = {key: raw[key] for key in raw.files}
        np.testing.assert_array_equal(state["train_row_ids"], split["train_row_ids"])
    return values, meta, (scores, labels, features), state


def load_split(root, dataset, seed):
    path = root / "splits" / dataset / f"seed_{seed}.npz"
    with np.load(path, allow_pickle=False) as raw:
        split = {name: raw[name] for name in raw.files}
    partitions = ("train", "validation", "test")
    validate_split({key: split[key] for key in partitions}, sum(len(split[key]) for key in partitions))
    all_ids = np.concatenate([split[key + "_row_ids"] for key in partitions])
    require(len(np.unique(all_ids)) == len(all_ids), f"Overlapping source IDs: {path}")
    return split, sha256_file(path)


def check_weights(control, background, name):
    _, meta, _, state = control
    _, bg_meta, _, bg_state = background
    require(state.keys() == bg_state.keys() and meta["group_counts"] == bg_meta["group_counts"]
            and meta["weight_fallback"] == bg_meta["weight_fallback"], "Weight learning groups differ")
    for key in state.keys() - {"weights_left", "weights_right"}:
        np.testing.assert_array_equal(state[key], bg_state[key])
    if name == NEUTRAL or meta["weight_fallback"]:
        left = 0.5
    else:
        a_left, a_right = state["mean_left_A"] + 1e-12, state["mean_right_A"] + 1e-12
        left = a_left / (a_left + a_right)
    check_numbers(state["weights_left"], left, name)
    check_numbers(state["weights_right"], 1 - left, name)


def aggregate(by_model, expected_seeds, path):
    rows = {row["model"]: row for row in path}
    for model, values in by_model.items():
        require(int(rows[model]["completed"]) == int(rows[model]["observed"]) == expected_seeds,
                f"Missing seed for {model}")
        for metric in STATISTICS:
            runs = [row[metric] for row in values]
            for suffix, result in [("mean", statistics.mean(runs)), ("sample_sd", statistics.stdev(runs))]:
                check_numbers(result, float(rows[model][f"{metric}_{suffix}"]), model)
    return rows


def compare_suite(suite, official_path, historical_path, lock_item, assets):
    for name, checksum in {"run_manifest.json": lock_item["manifest_sha256"],
                           "expected_matrix.json": lock_item["expected_matrix_sha256"],
                           "verification.json": lock_item["verification_sha256"],
                           **lock_item["summary_hashes"]}.items():
        check_hash(official_path / name, checksum)
    official_cfg = config(ROOT / "experiments" / f"week2-background-{suite}.json")
    old_cfg = read_json(historical_path / "run_manifest.json")["config"]
    dataset_count, seed_count = SUITES[suite]
    require(len(official_cfg["datasets"]) == dataset_count and len(official_cfg["seeds"]) == seed_count
            and all(old_cfg[key] == official_cfg[key] for key in ("suite", "datasets", "seeds", "metrics", "protocol")),
            f"Datasets, seeds or protocol differ: {suite}")
    official = open_suite(official_path, official_cfg)
    historical = open_suite(historical_path, old_cfg)
    require(official[0]["environment"] == historical[0]["environment"], f"Different run environments: {suite}")
    require(official[0]["code_hashes"] == sources(), f"Official run sources differ: {suite}")
    require(historical[0]["factories"][RATIO]["sha256"] == RATIO_SOURCE, "Historical ratio source differs")
    old_archive = assets / "historical" / f"week2-{suite}-v2.tar.gz"
    check_hash(old_archive, HISTORICAL_ARCHIVES[suite])
    official_summary = read_csv(official_path / "summary.csv")
    historical_summary = read_csv(historical_path / "summary.csv")
    selected_rows = []
    for entry in official_cfg["datasets"]:
        dataset = entry["id"]
        official_values = {model["name"]: [] for model in official_cfg["models"]}
        old_values = {model["name"]: [] for model in old_cfg["models"]}
        test_ids = None
        for seed in official_cfg["seeds"]:
            split, split_hash = load_split(official_path, dataset, seed)
            older, old_hash = load_split(historical_path, dataset, seed)
            require(split.keys() == older.keys(), f"Different split schema: {dataset}/{seed}")
            for key in split:
                np.testing.assert_array_equal(split[key], older[key])
            if test_ids is None:
                test_ids = split["test_row_ids"]
            np.testing.assert_array_equal(split["test_row_ids"], test_ids)
            current_runs = {model["name"]: read_run(official_path, suite, dataset, seed, model,
                            split, split_hash, *official) for model in official_cfg["models"]}
            old_runs = {model["name"]: read_run(historical_path, suite, dataset, seed, model,
                        older, old_hash, *historical) for model in old_cfg["models"]}
            anchor = current_runs[BACKGROUND]
            paired_metadata = ("source_sha256", "data_content_sha256", "row_id_mapping_sha256",
                               "split_content_sha256", "preprocessing", "retained_feature_names")
            for runs, accumulated in [(current_runs, official_values), (old_runs, old_values)]:
                for name, (values, meta, (_, labels, transformed), _) in runs.items():
                    accumulated[name].append(values)
                    require(all(meta[key] == anchor[1][key] for key in paired_metadata),
                            f"Different data or preprocessing: {dataset}/{seed}/{name}")
                    np.testing.assert_array_equal(transformed, anchor[2][2])
                    np.testing.assert_array_equal(labels, anchor[2][1])
            for name in (PAPER, BACKGROUND):
                require(current_runs[name][1]["factory_source_sha256"] == old_runs[name][1]["factory_source_sha256"],
                        f"Common model source changed: {name}")
                np.testing.assert_array_equal(current_runs[name][2][0], old_runs[name][2][0])
            for key, value in anchor[3].items():
                np.testing.assert_array_equal(value, old_runs[BACKGROUND][3][key])
            for name in (RATIO, NEUTRAL):
                if name in old_runs:
                    check_weights(old_runs[name], old_runs[BACKGROUND], name)
        official_rows = aggregate(official_values, seed_count, [r for r in official_summary if r["dataset"] == dataset])
        old_rows = aggregate(old_values, seed_count, [r for r in historical_summary if r["dataset"] == dataset])
        for name in (PAPER, RATIO, BACKGROUND, NEUTRAL):
            if name in old_rows:
                row = official_rows[name] if name in official_rows else old_rows[name]
                selected_rows.append({"suite": suite, **row,
                                      "source": "official" if name in official_rows else "historical-v2"})
    return selected_rows, {"paired_splits": dataset_count * seed_count,
                           "official_runs_checked": len(official[2]), "historical_runs_checked": len(historical[2]),
                           "paper_and_background_score_vectors_identical": 2 * dataset_count * seed_count,
                           "historical_archive_sha256": HISTORICAL_ARCHIVES[suite],
                           "historical_manifest_sha256": sha256_file(historical_path / "run_manifest.json")}


def render(rows, folder, tex):
    with (folder / "control-comparison.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    deltas = []
    latex_rows = []
    for suite in SUITES:
        indexed = {(row["dataset"], row["model"]): row for row in rows if row["suite"] == suite}
        datasets = sorted({name for name, _ in indexed})
        for model, label in [(PAPER, "Paper"), (RATIO, "A-only"), (BACKGROUND, "Background"), (NEUTRAL, "Equal")]:
            if (datasets[0], model) not in indexed:
                continue
            means = [statistics.mean(float(indexed[name, model][metric + "_mean"]) for name in datasets)
                     for metric in METRICS]
            latex_rows.append(f"{suite} & {label} & {means[0]:.4f} & {means[1]:.4f}")
        for control in (PAPER, RATIO, NEUTRAL):
            if (datasets[0], control) not in indexed:
                continue
            for metric in METRICS:
                column = metric + "_mean"
                values = {name: float(indexed[name, BACKGROUND][column]) - float(indexed[name, control][column])
                          for name in datasets}
                deltas.append({"suite": suite, "control": control, "metric": metric,
                               "macro_mean_delta": statistics.mean(values.values()),
                               "gain": sum(value > 1e-12 for value in values.values()),
                               "tie": sum(abs(value) <= 1e-12 for value in values.values()),
                               "loss": sum(value < -1e-12 for value in values.values()), "entry_deltas": values})
    (folder / "control-deltas.json").write_text(json.dumps(deltas, indent=2) + "\n", encoding="utf-8", newline="\n")
    tex.write_text("".join(row + r" \\" + "\n" for row in latex_rows), encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, required=True, help="Download directory with official/ and historical/ subdirs")
    parser.add_argument("--unpacked", type=Path, required=True, help="Extracted suites under official/ and historical/")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tex", type=Path, required=True)
    args = parser.parse_args()
    lock_file = ROOT / "experiments/week2-lock.json"
    lock = read_json(lock_file)
    require(lock["lock_sha256"] == digest({k: v for k, v in lock.items() if k != "lock_sha256"})
            and lock["code_hashes"] == sources(), "Official lock or source differs")
    published = read_json(ROOT / "reports/week2/artifacts.json")
    for asset in published["assets"]:
        check_hash(args.assets / "official" / asset["filename"], asset["sha256"])
    check_hash(args.assets / "official" / "week2-lock.json", sha256_file(lock_file))
    rows = []
    checks = {}
    for suite, item in zip(SUITES, lock["suites"], strict=True):
        official_path = args.unpacked / "official" / Path(item["output"]).name
        historical_path = args.unpacked / "historical" / f"week2-{suite}-v2"
        paired, checks[suite] = compare_suite(suite, official_path, historical_path, item, args.assets)
        rows.extend(paired)
        print(suite, checks[suite], flush=True)
    args.output.mkdir(parents=True, exist_ok=True)
    proof = {"lock_sha256": lock["lock_sha256"], "published_official_assets_sha256_verified": True,
             "official_runtime": lock["environment"], "historical_ratio_source_sha256": RATIO_SOURCE,
             "phase": "validation", "test_scores_accessed": False, "benchmarks_refit": False, "suites": checks}
    (args.output / "control-verification.json").write_text(json.dumps(proof, indent=2) + "\n",
                                                           encoding="utf-8", newline="\n")
    render(rows, args.output, args.tex)


if __name__ == "__main__":
    main()

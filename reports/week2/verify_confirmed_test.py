"""Verify held-out artifacts, then create separate tables for the IEEE report."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import statistics
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from ecod_lab.data.benchmark import array_hash, load_entry
from ecod_lab.data.datasets import sha256_file
from ecod_lab.evaluation import ranking_metrics
from experiments import week2

MODELS = {
    "ecod-paper": "Paper",
    "ecod-background-train": "Background",
    "isolation-forest": "IF",
    "lof": "LOF",
    "hbos-numpy": "HBOS",
}
METRICS = ("ap", "roc_auc")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_suite(root, payload, suite, data_dir):
    validation = Path(suite["output"])
    cfg = read(validation / "run_manifest.json")["config"]
    output = root / cfg["suite"]
    manifest = read(output / "run_manifest.json")
    require(
        manifest["phase"] == "test" and manifest["protocol"] == "locked_fixed_train_test"
        and manifest["config"] == cfg and manifest["lock_sha256"] == payload["lock_sha256"]
        and manifest["source_validation_manifest_sha256"] == suite["manifest_sha256"]
        and sha256_file(validation / "run_manifest.json") == suite["manifest_sha256"]
        and manifest["code_hashes"] == payload["code_hashes"]
        and manifest["environment"] == payload["environment"],
        f"Wrong test manifest: {output}",
    )
    matrix = week2.expected(cfg)
    require(read(output / "expected_matrix.json") == matrix, f"Wrong test matrix: {output}")
    expected_paths = {row["path"] + "/run.json" for row in matrix}
    actual_paths = {path.relative_to(output).as_posix() for path in output.rglob("run.json")}
    require(actual_paths == expected_paths, f"Wrong run count/paths: {output}")

    records = []
    grouped = defaultdict(list)
    metrics_by_key = {}
    for entry in cfg["datasets"]:
        data, ids = load_entry(entry, data_dir)
        content_hash = array_hash(data.X, data.y, ids)
        fixed_test = None
        for seed in cfg["seeds"]:
            fold = week2.fold(entry, data, ids, seed, data_dir)
            indices = fold["test"]
            if fixed_test is None:
                fixed_test = indices
            np.testing.assert_array_equal(indices, fixed_test)
            require(not np.intersect1d(indices, fold["train"]).size, "Test overlaps train")
            require(not np.intersect1d(indices, fold["validation"]).size, "Test overlaps validation")
            split = validation / "splits" / entry["id"] / f"seed_{seed}.npz"
            with np.load(split, allow_pickle=False) as saved:
                np.testing.assert_array_equal(saved["test"], indices)
                np.testing.assert_array_equal(saved["test_row_ids"], ids[indices])

            for spec in cfg["models"]:
                cell = Path(entry["id"]) / f"seed_{seed}" / spec["name"]
                run_path = output / cell / "run.json"
                run = read(run_path)
                prior_path = validation / cell / "run.json"
                prior = read(prior_path)
                require(
                    run["status"] == "complete" and run["test_scored"] is True
                    and run["split"] == "test" and run["protocol"] == manifest["protocol"]
                    and run["reference_mode"] == "train" and run["model"] == spec
                    and run["seed"] == seed and run["lock_sha256"] == payload["lock_sha256"]
                    and run["environment"] == payload["environment"]
                    and run["source_validation_run_sha256"] == sha256_file(prior_path)
                    and run["data_content_sha256"] == content_hash
                    and run["split_sha256"] == sha256_file(split)
                    and run["split_content_sha256"] == week2.split_content_sha256(fold)
                    and run["n_test"] == len(indices),
                    f"Wrong run provenance: {run_path}",
                )
                for key in ("factory_source_sha256", "metrics_source_sha256", "config_sha256",
                            "preprocessing", "requested_parameters", "effective_parameters",
                            "model_backend", "source_sha256", "score_convention"):
                    require(run[key] == prior[key], f"Changed {key}: {run_path}")

                raw_path = output / cell / "test_scores.npz"
                require(sha256_file(raw_path) == run["scores_sha256"], f"Score hash: {raw_path}")
                with np.load(raw_path, allow_pickle=False) as raw:
                    np.testing.assert_array_equal(raw["row_indices"], ids[indices])
                    np.testing.assert_array_equal(raw["y_true"], data.y[indices])
                    np.testing.assert_array_equal(raw["scores"], raw["raw_scores"])
                    week2.validate_scores(raw["scores"], len(indices))
                    metrics = ranking_metrics(raw["y_true"], raw["scores"])
                require(metrics == read(output / cell / "metrics.json"), f"Metric mismatch: {cell}")

                if spec["name"] == "ecod-background-train":
                    state = output / cell / "model_state.npz"
                    pinned = validation / cell / "model_state.npz"
                    require(sha256_file(state) == run["model_state_sha256"], f"State hash: {state}")
                    require(sha256_file(pinned) == prior["model_state_sha256"], f"State hash: {pinned}")
                    with np.load(state, allow_pickle=False) as fitted, np.load(pinned, allow_pickle=False) as frozen:
                        require(set(fitted.files) == set(frozen.files), f"Wrong state fields: {state}")
                        for key in fitted.files:
                            np.testing.assert_array_equal(fitted[key], frozen[key])
                grouped[entry["id"], spec["name"]].append(metrics)
                metrics_by_key[entry["id"], spec["name"], seed] = metrics
                records.append({"path": (cell / "run.json").as_posix(), "run_sha256": sha256_file(run_path),
                                "scores_sha256": run["scores_sha256"]})

    with (output / "per_run.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == len(matrix), f"Per-run CSV coverage: {output}")
    seen = set()
    for row in rows:
        key = row["dataset"], row["model"], int(row["seed"])
        require(key not in seen and row["status"] == "complete", f"Invalid per-run row: {key}")
        seen.add(key)
        for metric in METRICS:
            require(float(row[metric]) == metrics_by_key[key][metric], f"Per-run {metric}: {key}")

    with (output / "summary.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == len(grouped), f"Summary coverage: {output}")
    means = {}
    observed_groups = set()
    for row in rows:
        key = row["dataset"], row["model"]
        require(key not in observed_groups, f"Duplicate summary: {key}")
        observed_groups.add(key)
        values = grouped[key]
        require(len(values) == int(row["completed"]), f"Group size: {key}")
        means[key] = {}
        for metric in METRICS:
            numbers = [v[metric] for v in values]
            mean, sigma = statistics.mean(numbers), statistics.stdev(numbers)
            require(mean == float(row[metric + "_mean"]) and sigma == float(row[metric + "_sample_sd"]),
                    f"Summary mismatch: {key} {metric}")
            means[key][metric] = mean

    names = [model["name"] for model in cfg["models"]]
    datasets = [entry["id"] for entry in cfg["datasets"]]
    macro = {model: {metric: statistics.mean(means[d, model][metric] for d in datasets)
                    for metric in METRICS} for model in names}
    counts = {}
    for metric in METRICS:
        deltas = {d: means[d, "ecod-background-train"][metric] - means[d, "ecod-paper"][metric]
                  for d in datasets}
        bins = Counter("tie" if abs(delta) <= 1e-12 else "gain" if delta > 0 else "loss"
                       for delta in deltas.values())
        counts[metric] = {"counts": dict(bins), "by_entry": deltas}
    summary = read(output / "summary.json")
    require(summary["counts"] == {"complete": len(matrix)} and summary["expected"] == len(matrix)
            and summary["observed"] == len(matrix), "Wrong summary run counts")
    for model, metrics in macro.items():
        recorded = summary["macro_average_of_dataset_means"][model]
        require(recorded == {"n_datasets": len(datasets), **metrics}, "Macro summary mismatch")
    for metric in METRICS:
        require(summary["background_minus_paper_dataset_counts"][metric] == counts[metric]["counts"],
                f"Win/tie/loss differs: {metric}")
    return {"expected": len(matrix), "completed": len(records), "failed_or_missing": 0,
            "validation_refit_scope": "same frozen train; validation scores checked before test",
            "macro": macro, "paired_entry_deltas": counts, "records": records}


def render_latex(suites):
    rows = []
    prose = []
    for suite, result in suites.items():
        for model, metrics in result["macro"].items():
            rows.append(f"{suite} & {MODELS[model]} & {metrics['ap']:.3f} & {metrics['roc_auc']:.3f}")
        counts = result["paired_entry_deltas"]
        def triple(metric):
            values = counts[metric]["counts"]
            return "/".join(str(values.get(key, 0)) for key in ("gain", "tie", "loss"))
        prose.append(f"{suite} held-out gain/tie/loss counts are {triple('ap')} for AP and "
                     f"{triple('roc_auc')} for ROC-AUC.")
    (ROOT / "reports/ieee/week2-heldout-macro.tex").write_text(
        "".join(row + " " + chr(92) * 2 + "\n" for row in rows), encoding="utf-8")
    (ROOT / "reports/ieee/week2-heldout-discussion.tex").write_text(
        "\n\n".join(prose) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--latex", action="store_true")
    args = parser.parse_args()
    payload = read(Path("experiments/week2-lock.json"))
    auth = read(args.input / "authorization.json")
    require(week2.digest({k: v for k, v in payload.items() if k != "lock_sha256"})
            == payload["lock_sha256"] == auth["lock_sha256"]
            and payload["code_hashes"] == week2.sources()
            and payload["environment"] == week2.environment(), "Wrong lock or environment")
    suites = {}
    for suite in payload["suites"]:
        name = read(Path(suite["output"]) / "run_manifest.json")["config"]["suite"]
        suites[name] = verify_suite(args.input, payload, suite, Path("data"))
        print(name, suites[name]["completed"], "verified, 0 failed/missing", flush=True)
    evidence = {"phase": "test", "lock_sha256": payload["lock_sha256"], "authorization": auth,
                "verified_utc": datetime.now(timezone.utc).isoformat(), "suites": suites}
    proof_path = args.input / "heldout-verification.json"
    if proof_path.exists():
        prior = read(proof_path)
        require({k: v for k, v in prior.items() if k != "verified_utc"}
                == {k: v for k, v in evidence.items() if k != "verified_utc"},
                "Held-out verification proof changed")
    else:
        week2.dump(proof_path, evidence)
    if args.latex:
        render_latex(suites)


if __name__ == "__main__":
    main()

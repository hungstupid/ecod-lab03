"""Verify week-three validation outputs against locked sources and stored scores."""

import csv
from pathlib import Path
from statistics import mean, stdev

import numpy as np

from ecod_lab.data.benchmark import load_entry
from ecod_lab.data.datasets import sha256_file
from experiments.issue20_benchmark import (
    BACKGROUND,
    PCA_MODEL,
    benchmark_sources,
    dump,
    configuration,
    factory_pins,
    locked_suite,
    pca_input_status,
    read_json,
    requested_parameters,
    require,
    selected_matrix,
    setup_fold,
    validate_components,
    validate_raw,
    verify_baseline,
)


def check_pca_state(directory, meta, train, train_ids):
    state_path = directory / "pca_state.npz"
    require(sha256_file(state_path) == meta["pca_state_sha256"], "PCA state checksum differs")
    require(meta["learned_state_before_score_sha256"] == meta["learned_state_after_score_sha256"],
            "The query changed the fitted state")
    n, d = train.shape
    r = meta["pca_rank"]
    params = {"reference_mode": "train", "pca_solver": "full", "pca_round_decimals": 12,
              "original_weight": .5, "pca_weight": .5}
    require(meta["model_backend"] == "numpy+sklearn" and
            meta["effective_parameters"] == params and 0 < r <= min(n - 1, d),
            "PCA settings or dimensions differ")
    with np.load(state_path, allow_pickle=False) as state:
        np.testing.assert_array_equal(state["train_row_ids"], train_ids)
        np.testing.assert_allclose(state["mean"], train.mean(axis=0), rtol=1e-12, atol=1e-12)
        components = state["components"]
        scales = state["pca_scales"]
        singular = state["singular_values"]
        require(components.shape == (r, d) and scales.shape == (r,) and
                singular.shape == (min(n, d),), "Unexpected PCA shapes")
        for key in ("mean", "components", "pca_scales", "singular_values",
                    "original_weights", "pca_weights"):
            require(np.isfinite(state[key]).all(), f"Nonfinite PCA state: {key}")
        require(np.all(scales > 0) and np.all(singular >= 0) and np.all(np.diff(singular) <= 0),
                "Invalid PCA scales or singular values")
        threshold = singular[0] * max(n, d) * np.finfo(train.dtype).eps
        require(meta["pca_rank_threshold"] == threshold and (singular > threshold).sum() == r,
                "PCA numerical rank differs")
        np.testing.assert_allclose(scales, singular[:r] / np.sqrt(n - 1), rtol=1e-12, atol=0)
        np.testing.assert_allclose(components @ components.T, np.eye(r), rtol=0, atol=1e-10)
        for key, dim in (("original_weights", d), ("pca_weights", r)):
            weights = state[key]
            require(weights.shape == (dim,) and np.all((weights >= 0) & (weights <= 1)),
                    f"Invalid ECODBackground branch weights: {key}")


def check_run(directory, spec, seed, common, pin, lock, prior_hash):
    path = directory / "run.json"
    meta = read_json(path)
    require(all(meta.get(key) == value for key, value in common.items()) and
            meta["status"] == "complete" and meta["model"] == spec and
            meta["requested_parameters"] == requested_parameters(spec, seed) and
            meta["factory_source_sha256"] == pin["sha256"], f"Unexpected run metadata: {path}")
    if prior_hash is not None and spec["name"] != PCA_MODEL:
        prior_path = directory / "week2-run.json"
        require(meta["origin"] == "week2-locked-baseline" and
                sha256_file(prior_path) == prior_hash == meta["week2_run_sha256"],
                f"Week 2 per-run proof differs: {prior_path}")
        prior = read_json(prior_path)
        verify_baseline(prior, spec, seed, common, lock, pin)
        require(prior["split_sha256"] == common["split_file_sha256"] and
                prior["scores_sha256"] == meta["scores_sha256"] and
                prior["effective_parameters"] == meta["effective_parameters"] and
                prior["model_backend"] == meta["model_backend"],
                f"Week 2 split, score hash or fit metadata differs: {path}")
    else:
        require(meta["origin"] == "week3-run", f"Wrong source of run scores: {path}")
    require(all(np.isfinite(t) and t >= 0 for t in meta["timings_seconds"].values()),
            f"Invalid timings: {path}")
    return meta


def check_tables(output, metrics):
    with (output / "per_run.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    index = {(row["dataset"], int(row["seed"]), row["model"]): row for row in rows}
    require(len(index) == len(rows) and index.keys() == metrics.keys(),
            "Per-run CSV has missing or repeated cells")
    by_entry = {}
    for key, result in metrics.items():
        row = index[key]
        require(row["status"] == "complete" and
                all(float(row[metric]) == val for metric, val in result.items()),
                f"Per-run CSV differs: {key}")
        by_entry.setdefault((key[0], key[2]), []).append(result)

    with (output / "summary.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    index = {(row["dataset"], row["model"]): row for row in rows}
    require(len(index) == len(rows) and index.keys() == by_entry.keys(),
            "Summary CSV has missing or repeated groups")
    macro = {}
    for key, group in by_entry.items():
        row = index[key]
        require(len(group) == int(row["completed"]) == int(row["observed"]),
                f"Summary count differs: {key}")
        for metric in ("ap", "roc_auc"):
            values = [item[metric] for item in group]
            require(float(row[metric + "_mean"]) == mean(values), f"Summary mean differs: {key}")
            if len(values) > 1:
                require(float(row[metric + "_sample_sd"]) == stdev(values), f"Summary SD differs: {key}")
        macro.setdefault(key[1], []).append({metric: mean(item[metric] for item in group)
                                             for metric in ("ap", "roc_auc")})
    expected_macro = {model: {
        "n_datasets": len(groups),
        **{metric: mean(group[metric] for group in groups) for metric in ("ap", "roc_auc")},
    } for model, groups in macro.items()}
    summary = read_json(output / "summary.json")
    require(summary["expected"] == summary["observed"] == len(metrics)
            and summary["counts"] == {"complete": len(metrics)}
            and summary["macro_average_of_dataset_means"] == expected_macro,
            "Summary JSON differs")


def verify(suite_name, data_dir, output):
    output = Path(output)
    cfg = configuration(suite_name)
    lock, suite = locked_suite(cfg)
    manifest_path = output / "run_manifest.json"
    manifest = read_json(manifest_path)
    matrix = selected_matrix(cfg, **manifest["selection"])
    pins = factory_pins(cfg, frozen=manifest["week2_verification_sha256"] is not None)
    require(manifest["suite"] == cfg["suite"] and manifest["protocol"] == cfg["protocol"] and
            manifest["week2_config_sha256"] == cfg["config_sha256"] and
            manifest["extended_manifest_sha256"] == cfg.get("data_manifest_sha256") and
            manifest["score_batch"] == "one-full-validation-fold" and
            manifest["pca_input_status"] == pca_input_status(pins[PCA_MODEL]) and
            manifest["week2_lock_sha256"] == lock["lock_sha256"] and
            manifest["model_sources"] == pins and manifest["test_scored"] is False and
            manifest["code_hashes"] == benchmark_sources(),
            "Run manifest does not match the configuration, code or Week 2 lock")
    require(matrix == read_json(output / "expected_matrix.json"), "Expected matrix differs")
    expected = {f'{cell["path"]}/run.json' for cell in matrix}
    actual = {path.relative_to(output).as_posix() for path in output.rglob("run.json")}
    require(actual == expected and not list(output.rglob("error.txt")) and
            not list(output.rglob("test_scores.npz")), "Some validation runs are missing, extra, failed or score test")
    prior = {}
    if manifest["week2_verification_sha256"] is not None:
        require(manifest["environment"] == lock["environment"],
                "Recorded environment differs from the Week 2 lock")
        proof_file = output / "week2-verification.json"
        require(sha256_file(proof_file) == manifest["week2_verification_sha256"]
                == suite["verification_sha256"], "Invalid Week 2 proof checksum")
        prior = {record["path"]: record["sha256"] for record in read_json(proof_file)["records"]}

    metrics, origins, records = {}, {}, []
    for entry in cfg["datasets"]:
        name = entry["id"]
        folds = sorted({cell["seed"] for cell in matrix if cell["dataset"] == name})
        if not folds:
            continue
        dataset, ids = load_entry(entry, data_dir)
        for seed in folds:
            split, train, validation, labels, common = setup_fold(entry, dataset, ids, seed, data_dir)
            split_path = output / "splits" / name / f"seed_{seed}.npz"
            with np.load(split_path, allow_pickle=False) as archived:
                for key, values in split.items():
                    np.testing.assert_array_equal(archived[key], values)
            common.update(suite=cfg["suite"], protocol=cfg["protocol"],
                          split_file_sha256=sha256_file(split_path))
            fold_dir = output / name / f"seed_{seed}"
            background = None
            original = None
            for spec in cfg["models"]:
                model = spec["name"]
                directory = fold_dir / model
                run_path = directory / "run.json"
                relative = run_path.relative_to(output).as_posix()
                prior_hash = prior.get(relative)
                require(not prior or model == PCA_MODEL or prior_hash is not None,
                        f"Missing Week 2 per-run proof: {relative}")
                meta = check_run(directory, spec, seed, common, pins[model], lock, prior_hash)
                raw_path = directory / "validation_scores.npz"
                require(sha256_file(raw_path) == meta["scores_sha256"], f"Score checksum differs: {directory}")
                with np.load(raw_path, allow_pickle=False) as raw:
                    outcome = validate_raw(raw, split["validation_row_ids"], labels, validation)
                    if model == BACKGROUND:
                        background = raw["scores"]
                    if model == PCA_MODEL:
                        check_pca_state(directory, meta, train, split["train_row_ids"])
                        validate_components(raw, len(validation), train.shape[1], meta["pca_rank"])
                        original = raw["original_scores"]
                require(outcome == read_json(directory / "metrics.json"),
                        f"Recomputed AP/ROC-AUC differs: {directory}")
                key = (name, seed, model)
                metrics[key], origins[key] = outcome, meta["origin"]
                records.append({"path": relative, "run_sha256": sha256_file(run_path),
                                "scores_sha256": meta["scores_sha256"],
                                "pca_state_sha256": meta.get("pca_state_sha256"),
                                "origin": meta["origin"]})
            np.testing.assert_allclose(original, background, rtol=0, atol=1e-12,
                                       err_msg=f"Original branch vs ECODBackground: {name}/{seed}")
    check_tables(output, metrics)
    counts = {
        "suite": cfg["suite"], "expected": len(matrix), "completed": len(metrics),
        "pca": sum(key[2] == PCA_MODEL for key in metrics),
        "reused_week2": sum(source == "week2-locked-baseline" for source in origins.values()),
        "failed": 0, "test_scored": False, "manifest_sha256": sha256_file(manifest_path),
        "runner_revision": manifest["runner_revision"], "week2_lock_sha256": lock["lock_sha256"],
    }
    dump(output / "verification.json", {**counts, "records": records})
    print(counts)
    return counts

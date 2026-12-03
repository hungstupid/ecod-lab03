"""Issue #20 runner for the frozen Week 2 splits and a pinned PCA input."""

from __future__ import annotations

import argparse
import inspect
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))

from experiments import week2
from experiments.run_validation import (
    code_provenance,
    environment,
    load_callable,
    fitted_model_metadata,
    validate_scores,
)
from ecod_lab.data.benchmark import load_entry, array_hash
from ecod_lab.data.datasets import sha256_file, sha256_source_file
from ecod_lab.data.preprocessing import make_preprocessor, preprocessing_state
from ecod_lab.data.splits import split_content_sha256
from ecod_lab.evaluation import ranking_metrics

PCA_MODEL = "ecod-background-pca"
BACKGROUND = "ecod-background-train"
LOCK = ROOT / "experiments/week2-lock.json"

SUITES = ("main6", "extended30")
PCA_REVISION = "f0cb6f2f465fcffabd7ef2cd82d06eab6abddf05"
PCA_SHA256 = "a0358b3eb281ba8141bb33a19e7c275ca9470f51ef0980c57a93d0264f40f1c1"
PCA_INPUT_STATUS = "restored-pca-checkout"
MODELS_EXPORTS = "src/ecod_lab/models/__init__.py"
RESTORED_EXPORTS_SHA256 = "fd05cf2b84985cbe99c4500fd24afc2e8102fab55b18745782b5337e03841fcd"
PCA_SOURCE = "src/ecod_lab/models/ecod_background_pca.py"
PCA_FACTORY = "ecod_lab.models.ecod_background_pca"
PCA_SPEC = {
    "name": PCA_MODEL, "factory": PCA_FACTORY + ":ECODBackgroundPCA",
    "parameters": {}, "score_direction": "higher",
}


def dump(path, value):
    week2.dump(path, value)


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def configuration(suite):
    require(suite in SUITES, f"Unknown suite: {suite}")
    baseline = week2.config(ROOT / f"experiments/week2-background-{suite}.json")
    return {**baseline, "models": [*baseline["models"], PCA_SPEC]}


def factory_pins(cfg, *, frozen=False):
    digest = sha256_source_file(ROOT / PCA_SOURCE)
    if frozen:
        require(digest == PCA_SHA256,
                f"Checkout PCA differs from the pinned revision {PCA_REVISION}")
    baselines = [spec for spec in cfg["models"] if spec["name"] != PCA_MODEL]
    return {**week2.factory_pins({"models": baselines}), PCA_MODEL: {
        "factory": PCA_SPEC["factory"], "source": PCA_SOURCE,
        "sha256": digest, "git_revision": PCA_REVISION if digest == PCA_SHA256 else None,
    }}


def pca_input_status(pin):
    return PCA_INPUT_STATUS if pin["git_revision"] else "current-pca-checkout"


def requested_parameters(spec, seed):
    params = dict(spec.get("parameters", {}))
    if spec.get("seed_parameter"):
        params[spec["seed_parameter"]] = seed
    return params


def pca_state(model, train_ids):
    return {
        "mean": model.pca_.mean_,
        "components": model.components_,
        "pca_scales": model.pca_scales_,
        "singular_values": model.pca_.singular_values_,
        "train_row_ids": train_ids,
        "original_weights": model.original_model_.weights_left_,
        "pca_weights": model.pca_model_.weights_left_,
    }


def learned_hash(model, train_ids):
    arrays = [*pca_state(model, train_ids).values(), model.pca_.components_]
    for branch in (model.original_model_, model.pca_model_):
        arrays.extend([branch.sorted_X_ref_, branch.weights_left_, branch.weights_right_,
                       branch.suspect_mask_, branch.background_mask_])
    return array_hash(*arrays)


def validate_raw(raw, val_ids, y_val, X_val):
    np.testing.assert_array_equal(raw["row_indices"], val_ids)
    np.testing.assert_array_equal(raw["y_true"], y_val)
    np.testing.assert_array_equal(raw["X_validation"], X_val)
    np.testing.assert_array_equal(raw["raw_scores"], raw["scores"])
    scores = validate_scores(raw["scores"], len(val_ids))
    return ranking_metrics(y_val, scores)


def validate_components(raw, n_rows, d, r):
    require(raw["d"].shape == raw["r"].shape == () and
            (int(raw["d"]), int(raw["r"])) == (d, r),
            "Dimensions in component scores differ from train")
    original = validate_scores(raw["original_scores"], n_rows)
    projected = validate_scores(raw["pca_scores"], n_rows)
    normalized_original = validate_scores(raw["original_normalized_scores"], n_rows)
    normalized_pca = validate_scores(raw["pca_normalized_scores"], n_rows)
    np.testing.assert_allclose(normalized_original, original / d, atol=1e-12, rtol=0)
    np.testing.assert_allclose(normalized_pca, projected / r, atol=1e-12, rtol=0)
    np.testing.assert_allclose(raw["scores"], .5 * (original / d) + .5 * (projected / r),
                               atol=1e-12, rtol=0)


def run_one(spec, pin, X_train, X_val, y_val, val_ids, train_ids,
            seed, directory, common, *, pca_factory=None):
    directory.mkdir(parents=True, exist_ok=False)
    params = requested_parameters(spec, seed)
    is_pca = spec["name"] == PCA_MODEL
    factory = pca_factory if is_pca else load_callable(spec["factory"])
    model = factory(**params)

    t0 = time.perf_counter()
    model.fit(X_train)
    fit_seconds = time.perf_counter() - t0
    backend, effective = fitted_model_metadata(model, params)
    meta = {
        **common, "model": spec, "seed": seed, "status": "complete",
        "factory_source_sha256": pin["sha256"], "origin": "week3-run",
        "model_backend": backend, "requested_parameters": params, "effective_parameters": effective,
    }

    components = {}
    if is_pca:
        before = learned_hash(model, train_ids)
        t0 = time.perf_counter()
        explained = model.explain(X_val)
        elapsed = time.perf_counter() - t0
        after = learned_hash(model, train_ids)
        require(before == after, "Validation changed the fitted PCA or ECOD state")
        scores = validate_scores(explained["scores"], len(val_ids))
        d, r = model.n_features_in_, model.n_components_
        components = {
            "d": np.asarray(d), "r": np.asarray(r),
            "original_scores": explained["original_scores"],
            "pca_scores": explained["pca_scores"],
            "original_normalized_scores": explained["original_normalized"],
            "pca_normalized_scores": explained["pca_normalized"],
        }
        validate_components({**components, "scores": scores}, len(val_ids), d, r)
        state_path = directory / "pca_state.npz"
        np.savez_compressed(state_path, **pca_state(model, train_ids))
        meta.update({
            "pca_state_sha256": sha256_file(state_path),
            "pca_rank": int(r), "pca_rank_threshold": float(model.rank_threshold_),
            "learned_state_before_score_sha256": before, "learned_state_after_score_sha256": after,
        })
    else:
        t0 = time.perf_counter()
        scores = validate_scores(model.decision_function(X_val), len(val_ids))
        elapsed = time.perf_counter() - t0

    raw_path = directory / "validation_scores.npz"
    np.savez_compressed(raw_path, scores=scores, raw_scores=scores, y_true=y_val,
                        row_indices=val_ids, X_validation=X_val, **components)
    meta["scores_sha256"] = sha256_file(raw_path)
    meta["timings_seconds"] = {"fit": fit_seconds, "score_validation": elapsed,
                               "fit_plus_score": fit_seconds + elapsed}
    dump(directory / "metrics.json", ranking_metrics(y_val, scores))
    dump(directory / "run.json", meta)


def setup_fold(entry, dataset, ids, seed, data_dir):
    split = week2.fold(entry, dataset, ids, seed, data_dir)
    original_ids = {name + "_row_ids": ids[rows] for name, rows in split.items()}
    prep = make_preprocessor()
    X_train = prep.fit_transform(dataset.X[split["train"]])
    X_val = prep.transform(dataset.X[split["validation"]])
    y_val = dataset.y[split["validation"]]
    common = {
        "dataset": entry["id"], "seed": seed,
        "source_sha256": dataset.source_sha256,
        "data_content_sha256": array_hash(dataset.X, dataset.y, ids),
        "split_content_sha256": split_content_sha256(split),
        "train_row_ids_sha256": array_hash(original_ids["train_row_ids"]),
        "validation_row_ids_sha256": array_hash(original_ids["validation_row_ids"]),
        "train_array_sha256": array_hash(X_train),
        "validation_array_sha256": array_hash(X_val),
        "preprocessing": preprocessing_state(prep),
        "n_train": len(X_train),
        "n_validation": len(X_val),
        "n_features_after_preprocessing": X_train.shape[1],
        "feature_names": [dataset.feature_names[j]
                          for j in prep["nonconstant"].get_support(indices=True)],
        "reference_mode": "train",
        "score_direction": "higher_is_more_anomalous",
        "test_seed": 2026, "split": "validation", "test_scored": False,
    }
    return {**split, **original_ids}, X_train, X_val, y_val, common


def locked_suite(cfg):
    lock = read_json(LOCK)
    require(lock["lock_sha256"] == week2.digest({k: v for k, v in lock.items()
                                                 if k != "lock_sha256"}), "Invalid Week 2 lock")
    suite = next(suite for suite in lock["suites"]
                 if suite["output"].endswith(f'{cfg["suite"]}-20261122'))
    return lock, suite


def baseline_source(path, cfg, output):
    lock, suite = locked_suite(cfg)
    historical = {**cfg, "models": [spec for spec in cfg["models"] if spec["name"] != PCA_MODEL]}
    for name in ("manifest", "expected_matrix", "verification"):
        filename = "run_manifest.json" if name == "manifest" else name + ".json"
        require(sha256_file(path / filename) == suite[name + "_sha256"],
                f"Week 2 lock mismatch: {path / filename}")
    prior = read_json(path / "run_manifest.json")
    require(prior["config"] == historical and prior["code_hashes"] == lock["code_hashes"] and
            prior["environment"] == lock["environment"] == environment() and
            prior["factories"] == week2.factory_pins(historical), "Incompatible Week 2 baseline")
    current = week2.sources()
    # The exact restored export adds PCA alongside the unchanged baseline classes.
    expected = {**lock["code_hashes"], MODELS_EXPORTS: RESTORED_EXPORTS_SHA256}
    require(all(current.get(key) == digest for key, digest in expected.items()),
            "Locked Week 2 implementation or restored model exports changed")
    shutil.copyfile(path / "verification.json", output / "week2-verification.json")
    proof = read_json(output / "week2-verification.json")
    require(proof["failed_or_missing"] == 0 and not proof["test_scored"],
            "Week 2 source is not a complete validation suite")
    return {record["path"]: record["sha256"] for record in proof["records"]}


def verify_baseline(metadata, spec, seed, common, lock, pin):
    backend = "sklearn" if spec["name"] in {"isolation-forest", "lof"} else "numpy"
    require(metadata["environment"] == lock["environment"] and
            metadata["model"] == spec and metadata["model_backend"] == backend and
            metadata["requested_parameters"] == requested_parameters(spec, seed) and
            metadata["factory_source_sha256"] == pin["sha256"] and
            metadata["metrics_source_sha256"] == sha256_source_file(inspect.getfile(ranking_metrics)) and
            metadata["seed"] == seed and metadata["status"] == "complete" and
            metadata["score_convention"] == common["score_direction"] and
            not metadata["test_scored"], "Week 2 run is not compatible")
    for key in ("dataset", "source_sha256", "data_content_sha256", "split_content_sha256",
                "preprocessing", "n_train", "n_validation", "reference_mode",
                "test_seed", "split"):
        require(metadata[key] == common[key], f"Week 2 run differs on {key}")


def reuse_baseline(prior_dir, directory, spec, seed, common, expected_hash, lock, pin):
    prior_file = prior_dir / "run.json"
    require(sha256_file(prior_file) == expected_hash, f"Week 2 proof mismatch: {prior_file}")
    prior = read_json(prior_file)
    verify_baseline(prior, spec, seed, common, lock, pin)
    require(prior["split_sha256"] == common["split_file_sha256"], "Week 2 split file differs")
    directory.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(prior_file, directory / "week2-run.json")
    for name in ("validation_scores.npz", "metrics.json"):
        shutil.copyfile(prior_dir / name, directory / name)
    timings = prior["timings_seconds"]
    dump(directory / "run.json", {
        **common, "model": spec, "origin": "week2-locked-baseline", "status": "complete",
        "factory_source_sha256": pin["sha256"], "scores_sha256": prior["scores_sha256"],
        "model_backend": prior["model_backend"], "requested_parameters": prior["requested_parameters"],
        "effective_parameters": prior["effective_parameters"], "week2_run_sha256": expected_hash,
        "timings_seconds": {"fit": timings["fit"], "score_validation": timings["score_validation"],
                            "fit_plus_score": timings["fit_plus_score"]},
    })


def benchmark_sources():
    scripts = {
        "experiments/issue20_benchmark.py", "experiments/issue20_verify.py",
        "experiments/week2.py", "experiments/run_validation.py",
    }
    return {name: value for name, value in week2.sources().items()
            if name.startswith("src/") or name in scripts}


def selected_matrix(cfg, dataset, seed):
    matrix = [cell for cell in week2.expected(cfg)
              if (dataset is None or cell["dataset"] == dataset)
              and (seed is None or cell["seed"] == seed)]
    require(matrix, "No matching dataset/seed in the selected suite")
    return matrix


def run(suite_name, data_dir, output, *, download=False, baseline=None, dataset=None, seed=None):
    cfg = configuration(suite_name)
    pins = factory_pins(cfg, frozen=baseline is not None)
    pca_factory = load_callable(PCA_SPEC["factory"])
    require(Path(inspect.getfile(pca_factory)).resolve() == (ROOT / PCA_SOURCE).resolve(),
            "Imported PCA factory is outside the pinned source")
    matrix = selected_matrix(cfg, dataset, seed)
    output = Path(output)
    if baseline is not None:
        baseline = Path(baseline)
    lock, suite = locked_suite(cfg)
    output.mkdir(parents=True, exist_ok=False)
    proof = baseline_source(baseline, cfg, output) if baseline is not None else None
    provenance = code_provenance()
    dump(output / "run_manifest.json", {
        "issue": 20,
        "suite": cfg["suite"],
        "protocol": cfg["protocol"],
        "week2_config_sha256": cfg["config_sha256"],
        "extended_manifest_sha256": cfg.get("data_manifest_sha256"),
        "pca_input_status": pca_input_status(pins[PCA_MODEL]),
        "score_batch": "one-full-validation-fold",
        "model_sources": pins,
        "code_hashes": benchmark_sources(),
        "runner_revision": provenance["git_commit"],
        "runner_worktree_dirty": provenance["worktree_dirty"],
        "environment": environment(),
        "week2_lock_sha256": lock["lock_sha256"],
        "week2_verification_sha256": suite["verification_sha256"] if proof is not None else None,
        "selection": {"dataset": dataset, "seed": seed},
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "test_scored": False,
    })
    dump(output / "expected_matrix.json", matrix)

    for entry in cfg["datasets"]:
        name = entry["id"]
        cells = [cell for cell in matrix if cell["dataset"] == name]
        if not cells:
            continue
        data, ids = load_entry(entry, data_dir, download)
        for fold_seed in sorted({cell["seed"] for cell in cells}):
            split, X_train, X_val, y_val, common = setup_fold(entry, data, ids, fold_seed, data_dir)
            split_path = output / "splits" / name / f"seed_{fold_seed}.npz"
            split_path.parent.mkdir(parents=True, exist_ok=True)
            if baseline is not None:
                original_split = baseline / split_path.relative_to(output)
                with np.load(original_split, allow_pickle=False) as frozen:
                    for key, values in split.items():
                        np.testing.assert_array_equal(frozen[key], values)
                shutil.copyfile(original_split, split_path)
            else:
                np.savez_compressed(split_path, **split)
            common = {**common, "suite": cfg["suite"], "protocol": cfg["protocol"],
                      "split_file_sha256": sha256_file(split_path)}
            for spec in cfg["models"]:
                relative = Path(name) / f"seed_{fold_seed}" / spec["name"]
                if proof is not None and spec["name"] != PCA_MODEL:
                    reuse_baseline(baseline / relative, output / relative, spec, fold_seed,
                                   common, proof[(relative / "run.json").as_posix()],
                                   lock, pins[spec["name"]])
                else:
                    run_one(spec, pins[spec["name"]], X_train, X_val, y_val,
                            split["validation_row_ids"], split["train_row_ids"],
                            fold_seed, output / relative, common, pca_factory=pca_factory)
        print(f"{name} finished", flush=True)

    rows = week2.summarize(output, matrix)
    completed = sum(r["status"] == "complete" for r in rows)
    print(f"Expected: {len(matrix)}; observed: {len(rows)}; complete: {completed}")
    print(f"Artifacts: {output}")
    return 0 if len(rows) == len(matrix) and completed == len(matrix) else 2


def main():
    from experiments.issue20_verify import verify

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["run", "verify"])
    parser.add_argument("--suite", choices=SUITES, required=True)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--reuse-week2", type=Path)
    parser.add_argument("--dataset")
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    if args.action == "verify":
        verify(args.suite, args.data_dir, args.output)
    else:
        raise SystemExit(run(args.suite, args.data_dir, args.output,
                             download=args.download, baseline=args.reuse_week2,
                             dataset=args.dataset, seed=args.seed))


if __name__ == "__main__":
    main()

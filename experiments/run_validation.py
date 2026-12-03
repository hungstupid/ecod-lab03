"""Shared validation runner. There is deliberately no test-scoring mode."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import importlib
from importlib.metadata import PackageNotFoundError, version
import inspect
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import time
import traceback

import numpy as np

from ecod_lab.data.datasets import SOURCES, load_dataset, sha256_file, sha256_source_file
from ecod_lab.data.preprocessing import make_preprocessor, preprocessing_state
from ecod_lab.data.splits import SPLIT_SEEDS, load_split, split_content_sha256
from ecod_lab.models import ECODPaper


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def load_callable(spec):
    module_name, attribute = spec.split(":", 1)
    value = getattr(importlib.import_module(module_name), attribute)
    if not callable(value):
        raise TypeError(f"{spec} is not callable")
    return value


def validate_config(config):
    if (config.get("schema_version") != 1
            or config.get("protocol") != "fixed_train_validation_only"
            or config.get("seeds") != list(SPLIT_SEEDS)):
        raise ValueError("Use the fixed validation-only protocol and seeds 0–4")
    names = []
    for model in config["models"]:
        name = model["name"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", name) or name in names:
            raise ValueError("Model names must be unique safe directory names")
        names.append(name)
        if model.get("factory"):
            if (model.get("score_direction") not in ("higher", "lower")
                    or not isinstance(model.get("parameters", {}), dict)):
                raise ValueError("Declare score direction and parameter mapping for each factory")
        elif not model.get("blocked_reason"):
            raise ValueError("An unavailable factory must have an explicit blocked reason")
    if not names:
        raise ValueError("No model configured")
    if config.get("metrics") is not None and not isinstance(config["metrics"], str):
        raise ValueError("metrics must be null or module:function")


def validate_scores(raw_scores, n_rows):
    scores = np.asarray(raw_scores, dtype=np.float64)
    if scores.shape != (n_rows,) or not np.isfinite(scores).all():
        raise ValueError("decision_function must return one finite score per validation row")
    return scores


def fitted_model_metadata(model, parameters):
    """Observe fitted backend and parameters; do not infer HBOS from use_pyod."""
    backend = getattr(model, "backend_", None)
    wrapped = getattr(model, "model_", None)
    if backend is None:
        if isinstance(model, ECODPaper):
            backend = "numpy"
        elif wrapped is not None and type(wrapped).__module__.startswith("sklearn."):
            backend = "sklearn"
        else:
            raise ValueError("Cannot identify fitted backend; factory must expose backend_")
    if not isinstance(backend, str) or not backend.strip():
        raise ValueError("Fitted backend must be a nonempty string")
    effective = {**parameters, **getattr(model, "params", {})}
    if hasattr(model, "n_neighbors_used_"):
        effective["n_neighbors_used"] = int(model.n_neighbors_used_)
    if hasattr(wrapped, "max_samples_"):
        effective["max_samples_used"] = int(wrapped.max_samples_)
    if hasattr(wrapped, "estimators_"):
        effective["n_estimators_used"] = len(wrapped.estimators_)
    return backend, effective


def capture_fit_state(model, directory, train_row_ids=None):
    if hasattr(model, "weights_left_"):
        state = {name.rstrip("_"): getattr(model, name) for name in (
            "weights_left_", "weights_right_", "suspect_mask_", "background_mask_",
            "seed_scores_", "mean_left_A_", "mean_right_A_", "mean_left_N_", "mean_right_N_"
        ) if getattr(model, name, None) is not None}
        state["train_row_ids"] = (np.arange(len(model.seed_scores_)) if train_row_ids is None else train_row_ids)
        state_path = directory / "model_state.npz"
        np.savez_compressed(state_path, **state)
        return dict(model_state_sha256=sha256_file(state_path),
                        group_counts=model.group_counts_, weight_fallback=bool(model.weight_fallback_),
                        seed_threshold=float(model.seed_threshold_),
                        reference_mode=model.reference_mode_,
                        weight_rule=type(model).__name__,
                        state_row_ids_are_source=train_row_ids is not None)
    return {}


def code_provenance():
    root = Path(__file__).resolve().parents[1]
    head = dirty = None
    if shutil.which("git"):
        git = ["git", "-C", str(root)]
        revision = subprocess.run([*git, "rev-parse", "--show-toplevel", "HEAD"],
                                  capture_output=True, text=True, check=False)
        if revision.returncode == 0:
            toplevel, candidate = revision.stdout.splitlines()
            if Path(toplevel).resolve() == root:
                head = candidate
                dirty = bool(subprocess.check_output([*git, "status", "--porcelain"], text=True).strip())
    paths = [Path(__file__), *sorted((root / "src/ecod_lab/data").glob("*.py"))]
    return {
        "git_commit": head, "worktree_dirty": dirty,
        "source_hash_rule": "sha256_source_lf_v1",
        "source_sha256": {str(path.resolve().relative_to(root)): sha256_source_file(path) for path in paths},
    }


def environment():
    packages = {}
    for name in ("numpy", "scipy", "scikit-learn", "pyod"):
        try:
            packages[name] = version(name)
        except PackageNotFoundError:
            packages[name] = None
    return {
        "python": platform.python_version(), "platform": platform.platform(),
        "packages": packages,
        "thread_environment": {key: os.environ.get(key) for key in
                               ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS")},
    }


def run_one(model_config, X_train, X_validation, y_validation, row_indices,
            seed, directory, common, metrics_spec, *, train_row_ids=None):
    directory.mkdir(parents=True, exist_ok=False)
    metadata = {**common, "model": model_config, "seed": seed,
                "status": "blocked", "timings_seconds": {}}
    start = time.perf_counter()
    try:
        if not model_config.get("factory"):
            metadata["blocked_reason"] = model_config["blocked_reason"]
            return metadata
        try:
            factory = load_callable(model_config["factory"])
        except (ImportError, AttributeError) as exc:
            metadata["blocked_reason"] = f"Model dependency unavailable: {exc}"
            return metadata
        source_file = Path(inspect.getfile(factory))
        metadata["factory_source_sha256"] = sha256_source_file(source_file)
        parameters = dict(model_config.get("parameters", {}))
        if model_config.get("seed_parameter"):
            parameters[model_config["seed_parameter"]] = seed
        metadata["requested_parameters"] = parameters.copy()
        model = factory(**parameters)
        fit_start = time.perf_counter()
        model.fit(X_train)  # No labels, validation rows or test rows enter fit.
        metadata["timings_seconds"]["fit"] = time.perf_counter() - fit_start
        metadata["model_backend"], metadata["effective_parameters"] = fitted_model_metadata(model, parameters)
        metadata.update(capture_fit_state(model, directory, train_row_ids))
        score_start = time.perf_counter()
        raw_scores = validate_scores(model.decision_function(X_validation), len(row_indices))
        metadata["timings_seconds"]["score_validation"] = time.perf_counter() - score_start
        metadata["timings_seconds"]["fit_plus_score"] = (
            metadata["timings_seconds"]["fit"] + metadata["timings_seconds"]["score_validation"])
        scores = raw_scores if model_config["score_direction"] == "higher" else -raw_scores
        if isinstance(model, ECODPaper):
            threshold_start = time.perf_counter()
            train_scores = validate_scores(model.decision_function(X_train), len(X_train))
            metadata["threshold"] = float(np.quantile(train_scores, 0.95))
            metadata["threshold_source"] = "train"
            metadata["threshold_rule"] = "quantile(train_scores, 0.95); score >= threshold"
            metadata["timings_seconds"]["analysis_threshold"] = time.perf_counter() - threshold_start
        score_path = directory / "validation_scores.npz"
        np.savez_compressed(score_path, scores=scores, raw_scores=raw_scores,
                            y_true=y_validation, row_indices=row_indices, X_validation=X_validation)
        metadata["scores_sha256"] = sha256_file(score_path)
        metadata["score_convention"] = "higher_is_more_anomalous"
        metadata["status"] = "scores_only"
        if metrics_spec is None:
            metadata["metrics_blocked_reason"] = "Await teammate metric callable/schema"
        else:
            try:
                metric_function = load_callable(metrics_spec)
            except (ImportError, AttributeError) as exc:
                metadata["metrics_blocked_reason"] = f"Metric dependency unavailable: {exc}"
            else:
                metric_start = time.perf_counter()
                # Reuse teammate metrics; do not implement or infer any metric here.
                metrics = metric_function(y_validation.copy(), scores.copy())
                if not isinstance(metrics, dict) or not metrics:
                    raise ValueError("Metric callable must return a nonempty JSON-compatible dict")
                write_json(directory / "metrics.json", metrics)
                metadata["timings_seconds"]["metrics"] = time.perf_counter() - metric_start
                metadata["metrics_factory"] = metrics_spec
                metadata["metrics_source_sha256"] = sha256_source_file(inspect.getfile(metric_function))
                metadata["status"] = "complete"
        return metadata
    except Exception as exc:
        metadata["status"] = "error"
        metadata["error"] = f"{type(exc).__name__}: {exc}"
        (directory / "error.txt").write_text(traceback.format_exc())
        return metadata
    finally:
        metadata["timings_seconds"]["run_total"] = time.perf_counter() - start
        write_json(directory / "run.json", metadata)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("experiments/validation.json"))
    parser.add_argument("--datasets", nargs="+", choices=SOURCES, default=list(SOURCES))
    parser.add_argument("--models", nargs="+", help="Optional subset of configured model names")
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, required=True, help="New directory; never overwrite a run")
    args = parser.parse_args(argv)
    config = json.loads(args.config.read_text())
    validate_config(config)
    model_configs = config["models"]
    if args.models:
        if set(args.models) - {item["name"] for item in model_configs}:
            parser.error("Unknown model name")
        model_configs = [item for item in model_configs if item["name"] in args.models]
    args.output.mkdir(parents=True, exist_ok=False)
    provenance = code_provenance()
    env = environment()
    write_json(args.output / "config.json", config)
    summary = {
        "schema_version": 1, "started_utc": datetime.now(timezone.utc).isoformat(),
        "protocol": config["protocol"], "test_scored": False,
        "code": provenance, "environment": env, "runs": [],
    }
    # Save progress even if a dataset/split/preprocessing error stops a later run.
    write_json(args.output / "summary.json", summary)
    try:
        for name in dict.fromkeys(args.datasets):
            dataset = load_dataset(name, args.data_dir / "raw")
            for seed in SPLIT_SEEDS:
                split, split_hash = load_split(dataset, args.data_dir / "splits", seed)
                preprocess = make_preprocessor()
                prep_start = time.perf_counter()
                X_train = preprocess.fit_transform(dataset.X[split["train"]])
                X_validation = preprocess.transform(dataset.X[split["validation"]])
                prep_seconds = time.perf_counter() - prep_start
                common = {
                    "schema_version": 1, "dataset": name,
                    "protocol": config["protocol"], "test_scored": False,
                    "source_sha256": dataset.source_sha256, "split_sha256": split_hash,
                    "split_content_sha256": split_content_sha256(split),
                    "split_file": str(args.data_dir / "splits" / name / f"seed_{seed}.npz"),
                    "test_seed": 2026, "config_sha256": sha256_file(args.config),
                    "n_train": len(split["train"]), "n_validation": len(split["validation"]),
                    "preprocessing": preprocessing_state(preprocess),
                    "feature_names": list(dataset.feature_names),
                    "retained_feature_names": [dataset.feature_names[j] for j in
                                               preprocess["nonconstant"].get_support(indices=True)],
                    "preprocessing_seconds": prep_seconds, "code": provenance, "environment": env,
                }
                for model_config in model_configs:
                    relative = Path(name) / f"seed_{seed}" / model_config["name"]
                    record = run_one(
                        model_config, X_train.copy(), X_validation.copy(),
                        dataset.y[split["validation"]], split["validation"], seed,
                        args.output / relative, common, config.get("metrics"),
                    )
                    summary["runs"].append({"path": str(relative / "run.json"),
                                            "status": record["status"]})
                write_json(args.output / "summary.json", summary)
    except Exception as exc:
        summary["fatal_error"] = f"{type(exc).__name__}: {exc}"
        (args.output / "error.txt").write_text(traceback.format_exc())
    summary["counts"] = dict(Counter(item["status"] for item in summary["runs"]))
    summary["finished_utc"] = datetime.now(timezone.utc).isoformat()
    write_json(args.output / "summary.json", summary)
    print(json.dumps({"output": str(args.output), "counts": summary["counts"],
                      "fatal_error": summary.get("fatal_error"), "test_scored": False}))
    return 2 if summary.get("fatal_error") or any(
        item["status"] != "complete" for item in summary["runs"]
    ) else 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Issue #19: validation-only PCA benchmark using the Week 2 protocol."""

from __future__ import annotations

import argparse
import csv
import inspect
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import time
import traceback

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments import week2
from experiments.run_validation import (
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

EXPECTED = {
    "main6": (list(range(5)), 6, {
        "ecod-paper", "ecod-background-train", "ecod-background-pca",
        "isolation-forest", "lof", "hbos-numpy",
    }),
    "extended30": (list(range(10)), 30, {
        "ecod-paper", "ecod-background-train", "ecod-background-pca",
    }),
}


def json_default(value):
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, Path):
        return str(value)
    raise TypeError(f"Cannot encode {type(value).__name__}")


def dump(path, value):
    Path(path).write_text(
        json.dumps(value, indent=2, allow_nan=False, default=json_default) + "\n",
        encoding="utf-8",
    )


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_config(path):
    path = Path(path)
    cfg = json.loads(path.read_text(encoding="utf-8"))
    suite = cfg.get("suite")
    if suite not in EXPECTED:
        raise ValueError(f"Unsupported suite: {suite}")

    seeds, dataset_count, model_names = EXPECTED[suite]
    if cfg.get("schema_version") != 2:
        raise ValueError("Expected schema_version=2")
    if cfg.get("protocol") != "fixed_train_validation_only":
        raise ValueError("Expected fixed_train_validation_only")
    if cfg.get("seeds") != seeds:
        raise ValueError(f"Unexpected seeds for {suite}")

    manifest_hash = None
    if cfg.get("manifest"):
        manifest_path = ROOT / cfg["manifest"]
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest["seeds"] != cfg["seeds"]:
            raise ValueError("Manifest/config seed mismatch")
        cfg["datasets"] = manifest["datasets"]
        manifest_hash = sha256_file(manifest_path)

    if len(cfg.get("datasets", [])) != dataset_count:
        raise ValueError("Unexpected dataset count")
    if len({d["id"] for d in cfg["datasets"]}) != dataset_count:
        raise ValueError("Dataset IDs are not unique")
    if len(cfg["models"]) != len(model_names) or {m["name"] for m in cfg["models"]} != model_names:
        raise ValueError("Unexpected model matrix")

    for model in cfg["models"]:
        if model.get("score_direction") != "higher":
            raise ValueError("All methods must use higher-is-anomalous")
        if model.get("parameters", {}).get("reference_mode", "train") != "train":
            raise ValueError("Only fixed train reference is allowed")

    cfg["_config_sha256"] = sha256_file(path)
    cfg["_manifest_sha256"] = manifest_hash
    return cfg


def matrix_for(cfg):
    return [
        {
            "dataset": d["id"],
            "seed": seed,
            "model": m["name"],
            "path": f'{d["id"]}/seed_{seed}/{m["name"]}',
        }
        for d in cfg["datasets"]
        for seed in cfg["seeds"]
        for m in cfg["models"]
    ]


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
    arrays = list(pca_state(model, train_ids).values())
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


def run_one(model_config, X_train, X_val, y_val, val_ids, train_ids,
            seed, directory, common):
    directory.mkdir(parents=True, exist_ok=False)
    meta = {
        **common,
        "model": model_config,
        "seed": seed,
        "status": "error",
        "test_scored": False,
        "timings_seconds": {},
    }
    started = time.perf_counter()

    try:
        factory = load_callable(model_config["factory"])
        source = Path(inspect.getfile(factory)).resolve()
        meta["factory_source"] = source.relative_to(ROOT).as_posix()
        meta["factory_source_sha256"] = sha256_source_file(source)

        params = requested_parameters(model_config, seed)
        meta["requested_parameters"] = params
        model = factory(**params)

        t0 = time.perf_counter()
        model.fit(X_train.copy())
        meta["timings_seconds"]["fit"] = time.perf_counter() - t0

        backend, effective = fitted_model_metadata(model, params)
        meta["model_backend"] = backend
        meta["effective_parameters"] = effective

        component_scores = {}
        is_pca = model_config["name"] == PCA_MODEL
        if is_pca:
            state_path = directory / "pca_state.npz"
            np.savez_compressed(state_path, **pca_state(model, train_ids))
            before = learned_hash(model, train_ids)
            meta.update({
                "pca_state_file": state_path.name,
                "pca_state_sha256": sha256_file(state_path),
                "pca_rank": int(model.n_components_),
                "pca_rank_threshold": float(model.rank_threshold_),
                "pca_solver": "full",
                "pca_round_decimals": 12,
                "original_weight": 0.5,
                "pca_weight": 0.5,
                "pca_reference_mode": "train",
            })

        t0 = time.perf_counter()
        if is_pca:
            explained = model.explain(X_val)
            scores = validate_scores(explained["scores"], len(val_ids))
        else:
            scores = validate_scores(model.decision_function(X_val), len(val_ids))
        meta["timings_seconds"]["score_validation"] = time.perf_counter() - t0

        if is_pca:
            after = learned_hash(model, train_ids)
            require(before == after, "Validation changed the fitted PCA or ECOD state")
            meta["learned_state_before_score_sha256"] = before
            meta["learned_state_after_score_sha256"] = after
            d, r = model.n_features_in_, model.n_components_
            component_scores = {
                "d": np.asarray(d), "r": np.asarray(r),
                "original_scores": explained["original_scores"],
                "pca_scores": explained["pca_scores"],
                "original_normalized_scores": explained["original_normalized"],
                "pca_normalized_scores": explained["pca_normalized"],
            }
            validate_components({**component_scores, "scores": scores}, len(val_ids), d, r)

        np.savez_compressed(
            directory / "validation_scores.npz",
            scores=scores,
            raw_scores=scores,
            y_true=y_val,
            row_indices=val_ids,
            X_validation=X_val,
            **component_scores,
        )
        meta["scores_sha256"] = sha256_file(directory / "validation_scores.npz")
        metrics = ranking_metrics(np.asarray(y_val).copy(), scores.copy())
        if not isinstance(metrics, dict):
            raise TypeError("ranking_metrics did not return a dict")
        dump(directory / "metrics.json", metrics)
        meta["metrics"] = metrics
        meta["origin"] = "week3-run"
        meta["status"] = "complete"

    except Exception as exc:
        meta["error"] = f"{type(exc).__name__}: {exc}"
        (directory / "error.txt").write_text(
            traceback.format_exc(), encoding="utf-8"
        )
    finally:
        meta["timings_seconds"]["total"] = time.perf_counter() - started
        dump(directory / "run.json", meta)

    return meta


def summarize(output, matrix):
    rows = []
    for cell in matrix:
        run_file = output / cell["path"] / "run.json"
        if not run_file.exists():
            continue
        meta = json.loads(run_file.read_text(encoding="utf-8"))
        row = {k: cell[k] for k in ("dataset", "seed", "model")}
        row["status"] = meta["status"]
        row["origin"] = meta.get("origin", "failed")
        if meta["status"] == "complete":
            metrics = json.loads(
                (run_file.parent / "metrics.json").read_text(encoding="utf-8")
            )
            row.update(metrics)
            for key in ("fit", "score_validation", "total"):
                row[key + "_seconds"] = meta["timings_seconds"].get(key)
        else:
            row["error"] = meta.get("error", "")
        rows.append(row)

    if rows:
        fields = list(dict.fromkeys(k for row in rows for k in row))
        with (output / "per_run.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    # Preserve the exact metric names returned by ranking_metrics.
    metric_names = sorted({
        key for row in rows if row["status"] == "complete"
        for key in row if key not in {
            "dataset", "seed", "model", "status", "origin",
            "fit_seconds", "score_validation_seconds", "total_seconds",
        }
    })

    summary_rows = []
    for dataset in sorted({r["dataset"] for r in rows}):
        for model in sorted({r["model"] for r in rows}):
            selected = [
                r for r in rows
                if r["dataset"] == dataset and r["model"] == model
                and r["status"] == "complete"
            ]
            if not selected:
                continue
            item = {
                "dataset": dataset,
                "model": model,
                "completed": len(selected),
                "expected_seeds": len({
                    r["seed"] for r in rows if r["dataset"] == dataset
                }),
            }
            for metric in metric_names + [
                "fit_seconds", "score_validation_seconds", "total_seconds"
            ]:
                vals = [float(r[metric]) for r in selected if r.get(metric) is not None]
                item[metric + "_mean"] = statistics.mean(vals) if vals else None
                item[metric + "_sd"] = (
                    statistics.stdev(vals) if len(vals) > 1 else None
                )
            summary_rows.append(item)

    if summary_rows:
        fields = list(dict.fromkeys(k for r in summary_rows for k in r))
        with (output / "summary.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(summary_rows)

    dump(output / "summary.json", {
        "expected_runs": len(matrix),
        "observed_runs": len(rows),
        "completed_runs": sum(r["status"] == "complete" for r in rows),
        "error_runs": sum(r["status"] == "error" for r in rows),
        "test_scored": False,
        "note": "Validation-only. Compare PCA against ECODBackground on identical splits.",
    })
    return rows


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
    historical = week2.config(ROOT / f'experiments/week2-background-{cfg["suite"]}.json')
    require(cfg["datasets"] == historical["datasets"] and cfg["seeds"] == historical["seeds"] and
            cfg["metrics"] == historical["metrics"] and
            [m for m in cfg["models"] if m["name"] != PCA_MODEL] == historical["models"],
            "Week 3 must re-use the locked Week 2 data, splits, baselines and metrics")
    return lock, suite, historical


def baseline_source(path, cfg, output):
    lock, suite, historical = locked_suite(cfg)
    for name in ("manifest", "expected_matrix", "verification"):
        filename = "run_manifest.json" if name == "manifest" else name + ".json"
        require(sha256_file(path / filename) == suite[name + "_sha256"],
                f"Week 2 lock mismatch: {path / filename}")
    prior = read_json(path / "run_manifest.json")
    require(prior["config"] == historical and prior["code_hashes"] == lock["code_hashes"] and
            prior["environment"] == lock["environment"] == environment() and
            prior["factories"] == week2.factory_pins(historical), "Incompatible Week 2 baseline")
    current = week2.sources()
    require(all(current.get(key) == digest for key, digest in lock["code_hashes"].items()
                if key != "src/ecod_lab/models/__init__.py"),
            "Locked Week 2 implementation changed")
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
                            "total": timings["run_total"]},
    })


def benchmark_sources():
    scripts = {
        "experiments/issue19_benchmark.py", "experiments/issue20_verify.py",
        "experiments/week2.py", "experiments/run_validation.py",
    }
    return {name: value for name, value in week2.sources().items()
            if name.startswith("src/") or name in scripts}


def selected_matrix(cfg, dataset, seed):
    matrix = [cell for cell in matrix_for(cfg)
              if (dataset is None or cell["dataset"] == dataset)
              and (seed is None or cell["seed"] == seed)]
    require(matrix, "No matching dataset/seed in the selected suite")
    return matrix


def run(config_path, data_dir, output, download=False, *, baseline=None, dataset=None, seed=None):
    cfg = load_config(config_path)
    matrix = selected_matrix(cfg, dataset, seed)
    output = Path(output)
    if baseline is not None:
        baseline = Path(baseline)
    lock, suite, _ = locked_suite(cfg)
    output.mkdir(parents=True, exist_ok=False)
    pins = week2.factory_pins(cfg)
    proof = baseline_source(baseline, cfg, output) if baseline is not None else None
    revision = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                              capture_output=True, text=True, check=False)
    dump(output / "run_manifest.json", {
        "issue": 20,
        "suite": cfg["suite"],
        "protocol": cfg["protocol"],
        "config_sha256": cfg["_config_sha256"],
        "extended_manifest_sha256": cfg["_manifest_sha256"],
        "model_sources": pins,
        "code_hashes": benchmark_sources(),
        "runner_revision": revision.stdout.strip() or None,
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
                    run_one(spec, X_train, X_val, y_val, split["validation_row_ids"],
                            split["train_row_ids"], fold_seed, output / relative, common)
        print(f"{name} finished", flush=True)

    rows = summarize(output, matrix)
    completed = sum(r["status"] == "complete" for r in rows)
    print(f"Expected: {len(matrix)}; observed: {len(rows)}; complete: {completed}")
    print(f"Artifacts: {output}")
    return 0 if len(rows) == len(matrix) and completed == len(matrix) else 2


def main():
    from experiments.issue20_verify import verify

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["run", "verify"])
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--reuse-week2", type=Path)
    parser.add_argument("--dataset")
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    if args.action == "verify":
        verify(args.config, args.data_dir, args.output)
    else:
        raise SystemExit(run(args.config, args.data_dir, args.output, args.download,
                             baseline=args.reuse_week2, dataset=args.dataset, seed=args.seed))


if __name__ == "__main__":
    main()

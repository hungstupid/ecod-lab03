"""Issue #19: validation-only PCA benchmark using the Week 2 protocol."""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import inspect
import json
from datetime import datetime, timezone
from pathlib import Path
import statistics
import sys
import time
import traceback

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from experiments import week2
from experiments.run_validation import (
    environment,
    fitted_model_metadata,
    validate_scores,
)
from ecod_lab.data.benchmark import load_entry, array_hash
from ecod_lab.data.datasets import sha256_file, sha256_source_file
from ecod_lab.data.preprocessing import make_preprocessor, preprocessing_state
from ecod_lab.data.splits import split_content_sha256
from ecod_lab.evaluation import ranking_metrics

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


def load_callable(spec):
    module_name, attr = spec.split(":", 1)
    return getattr(importlib.import_module(module_name), attr)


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
    if {m["name"] for m in cfg["models"]} != model_names:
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


def source_pin(model_config):
    factory = load_callable(model_config["factory"])
    source = Path(inspect.getfile(factory)).resolve()
    return {
        "factory": model_config["factory"],
        "source": str(source),
        "sha256": sha256_source_file(source),
    }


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
        meta["factory_source"] = str(source)
        meta["factory_source_sha256"] = sha256_source_file(source)

        params = dict(model_config.get("parameters", {}))
        if model_config.get("seed_parameter"):
            params[model_config["seed_parameter"]] = seed
        meta["requested_parameters"] = params
        model = factory(**params)

        t0 = time.perf_counter()
        model.fit(X_train.copy())
        meta["timings_seconds"]["fit"] = time.perf_counter() - t0

        backend, effective = fitted_model_metadata(model, params)
        meta["model_backend"] = backend
        meta["effective_parameters"] = effective

        if model_config["name"] == "ecod-background-pca":
            state_path = directory / "pca_state.npz"
            np.savez_compressed(
                state_path,
                mean=model.pca_.mean_,
                components=model.components_,
                pca_scales=model.pca_scales_,
                singular_values=model.pca_.singular_values_,
                train_row_ids=np.asarray(train_ids),
            )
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
        scores = validate_scores(model.decision_function(X_val.copy()), len(val_ids))
        meta["timings_seconds"]["score_validation"] = time.perf_counter() - t0

        np.savez_compressed(
            directory / "validation_scores.npz",
            scores=scores,
            raw_scores=scores,
            y_true=y_val,
            row_indices=val_ids,
            X_validation=X_val,
        )
        meta["scores_sha256"] = sha256_file(directory / "validation_scores.npz")
        metrics = ranking_metrics(np.asarray(y_val).copy(), scores.copy())
        if not isinstance(metrics, dict):
            raise TypeError("ranking_metrics did not return a dict")
        dump(directory / "metrics.json", metrics)
        meta["metrics"] = metrics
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
            "dataset", "seed", "model", "status",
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


def run(config_path, data_dir, output, download=False):
    cfg = load_config(config_path)
    matrix = matrix_for(cfg)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)

    pins = {m["name"]: source_pin(m) for m in cfg["models"]}
    dump(output / "run_manifest.json", {
        "issue": 19,
        "suite": cfg["suite"],
        "protocol": cfg["protocol"],
        "config_sha256": cfg["_config_sha256"],
        "extended_manifest_sha256": cfg["_manifest_sha256"],
        "model_sources": pins,
        "environment": environment(),
        "split_function": "experiments.week2.fold",
        "loader": "ecod_lab.data.benchmark.load_entry",
        "preprocessor": "ecod_lab.data.preprocessing.make_preprocessor",
        "metrics": "ecod_lab.evaluation.ranking_metrics",
        "pca_pr22_commit": "1a641e424ba25a2a1af8571ea8aa68b689912e36",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "test_scored": False,
    })
    dump(output / "expected_matrix.json", matrix)

    for entry in cfg["datasets"]:
        try:
            dataset, ids = load_entry(entry, data_dir, download)
            for seed in cfg["seeds"]:
                split = week2.fold(entry, dataset, ids, seed, data_dir)
                split_path = output / "splits" / entry["id"] / f"seed_{seed}.npz"
                split_path.parent.mkdir(parents=True, exist_ok=True)
                np.savez_compressed(
                    split_path,
                    **split,
                    **{k + "_row_ids": ids[v] for k, v in split.items()},
                )

                prep = make_preprocessor()
                t0 = time.perf_counter()
                X_train = prep.fit_transform(dataset.X[split["train"]])
                X_val = prep.transform(dataset.X[split["validation"]])
                prep_seconds = time.perf_counter() - t0
                train_ids = ids[split["train"]]
                val_ids = ids[split["validation"]]
                y_val = dataset.y[split["validation"]]

                common = {
                    "schema_version": 1,
                    "issue": 19,
                    "suite": cfg["suite"],
                    "dataset": entry["id"],
                    "protocol": cfg["protocol"],
                    "seed": seed,
                    "test_seed": 2026,
                    "split": "validation",
                    "test_scored": False,
                    "source_sha256": dataset.source_sha256,
                    "data_content_sha256": array_hash(dataset.X, dataset.y, ids),
                    "split_file_sha256": sha256_file(split_path),
                    "split_content_sha256": split_content_sha256(split),
                    "train_row_ids_sha256": hashlib.sha256(
                        np.asarray(train_ids, dtype="<i8").tobytes()
                    ).hexdigest(),
                    "validation_row_ids_sha256": hashlib.sha256(
                        np.asarray(val_ids, dtype="<i8").tobytes()
                    ).hexdigest(),
                    "train_array_sha256": array_hash(X_train),
                    "validation_array_sha256": array_hash(X_val),
                    "preprocessing": preprocessing_state(prep),
                    "preprocessing_seconds": prep_seconds,
                    "n_train": len(train_ids),
                    "n_validation": len(val_ids),
                    "n_features_after_preprocessing": int(X_train.shape[1]),
                    "reference_mode": "train",
                    "score_direction": "higher_is_more_anomalous",
                }

                for model_cfg in cfg["models"]:
                    run_one(
                        model_cfg, X_train, X_val, y_val, val_ids, train_ids,
                        seed, output / entry["id"] / f"seed_{seed}" / model_cfg["name"],
                        common,
                    )
            print(f"{entry['id']} finished", flush=True)
        except Exception:
            (output / f'{entry["id"]}-error.txt').write_text(
                traceback.format_exc(), encoding="utf-8"
            )
            print(f'{entry["id"]}: ERROR (see dataset error file)', flush=True)

    rows = summarize(output, matrix)
    completed = sum(r["status"] == "complete" for r in rows)
    print(f"Expected: {len(matrix)}; observed: {len(rows)}; complete: {completed}")
    print(f"Artifacts: {output}")
    return 0 if len(rows) == len(matrix) and completed == len(matrix) else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["run"])
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    raise SystemExit(run(args.config, args.data_dir, args.output, args.download))


if __name__ == "__main__":
    main()

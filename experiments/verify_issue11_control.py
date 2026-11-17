"""Independent verifier for the Issue #11 five-model control experiment.

Uses Phuc's artifact reader in non-legacy mode, then checks the exact
Issue #11 run matrix and the original runner artifacts. Never scores test.
"""

import argparse
from collections import Counter
import hashlib
import importlib
import inspect
import json
from pathlib import Path
import subprocess

import numpy as np

from ecod_lab.data.datasets import SOURCES, load_dataset, sha256_file
from ecod_lab.data.preprocessing import make_preprocessor, preprocessing_state
from ecod_lab.data.splits import load_split, split_content_sha256


EXPECTED_MODELS = {
    "ecod-paper",
    "ecod-background-train",
    "isolation-forest",
    "lof",
    "hbos-numpy",
}

EXPECTED_BACKENDS = {
    "ecod-paper": "numpy",
    "ecod-background-train": "numpy",
    "isolation-forest": "sklearn",
    "lof": "sklearn",
    "hbos-numpy": "numpy",
}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def sha256_source_file(path):
    """Hash source content after normalizing line endings to LF."""
    content = Path(path).read_bytes()
    normalized = content.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(normalized).hexdigest()


def verify_model_provenance(
    original,
    expected_model,
    manifest_entry,
    repo_root,
):
    """Verify model metadata and the actual imported factory source."""
    model_name = expected_model["name"]

    recorded_model = original.get("model", {})

    require(
        recorded_model.get("name") == expected_model["name"],
        f"{model_name}: recorded model name differs from trusted config",
    )
    require(
        recorded_model.get("factory") == expected_model["factory"],
        f"{model_name}: recorded factory differs from trusted config",
    )
    require(
        recorded_model.get("parameters") == expected_model["parameters"],
        f"{model_name}: recorded parameters differ from trusted config",
    )

    expected_factory = expected_model["factory"]

    require(
        manifest_entry.get("factory") == expected_factory,
        f"{model_name}: manifest factory differs from trusted config",
    )

    recorded_hash = original.get("factory_source_sha256")
    pinned_hash = manifest_entry.get("sha256")

    require(
        isinstance(recorded_hash, str)
        and len(recorded_hash) == 64
        and all(c in "0123456789abcdef" for c in recorded_hash),
        f"{model_name}: missing or invalid factory_source_sha256",
    )
    require(
        isinstance(pinned_hash, str)
        and len(pinned_hash) == 64
        and all(c in "0123456789abcdef" for c in pinned_hash),
        f"{model_name}: missing or invalid pinned source hash",
    )
    require(
        recorded_hash == pinned_hash,
        f"{model_name}: artifact source hash differs from manifest",
    )

    try:
        module_name, attribute_name = expected_factory.split(":", 1)
        module = importlib.import_module(module_name)
        factory = getattr(module, attribute_name)
    except (ImportError, AttributeError, ValueError) as exc:
        raise AssertionError(
            f"{model_name}: cannot import factory {expected_factory}: {exc}"
        ) from exc

    require(callable(factory), f"{model_name}: factory is not callable")

    actual_source = Path(inspect.getfile(factory)).resolve()
    expected_source = (repo_root / manifest_entry["source"]).resolve()

    require(
        actual_source == expected_source,
        f"{model_name}: imported source path mismatch: "
        f"expected {expected_source}, got {actual_source}",
    )
    require(
        actual_source.is_file(),
        f"{model_name}: factory source file does not exist",
    )

    actual_hash = sha256_source_file(actual_source)

    require(
        actual_hash == pinned_hash,
        f"{model_name}: imported source hash differs from pinned manifest",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, required=True,
                        help="New proof JSON; refuses overwrite")
    parser.add_argument("--datasets", nargs="+", choices=SOURCES,
                        default=list(SOURCES))
    parser.add_argument("--metrics-revision",
                        default="a119ef516e7a0f355f938816d70021a320f2c1c8")
    args = parser.parse_args()

    from ecod_lab.evaluation import ranking_metrics
    from ecod_lab.evaluation.artifacts import load_runs

    require(not args.output.exists(), f"Refusing to overwrite {args.output}")
    require(args.input.is_dir(), f"Input directory does not exist: {args.input}")

    repo_root = Path(__file__).resolve().parents[1]

    trusted_config_path = (
        repo_root / "experiments" / "issue11-control.json"
    )
    manifest_path = (
        repo_root / "experiments" / "issue11-control-provenance.json"
    )

    config_path = args.input / "config.json"
    summary_path = args.input / "summary.json"

    require(config_path.is_file(), "Missing config.json")
    require(summary_path.is_file(), "Missing summary.json")

    require(trusted_config_path.is_file(), "Missing trusted Issue #11 config")
    require(manifest_path.is_file(), "Missing Issue #11 provenance manifest")

    # Phải đọc config trước khi so sánh
    config = json.loads(config_path.read_text(encoding="utf-8"))
    summary = json.loads(summary_path.read_text(encoding="utf-8"))

    trusted_config = json.loads(
        trusted_config_path.read_text(encoding="utf-8")
    )
    manifest = json.loads(
        manifest_path.read_text(encoding="utf-8")
    )

    require(
        config == trusted_config,
        "Artifact config differs from trusted repository config",
    )
    require(
        manifest.get("schema_version") == 1,
        "Unexpected provenance manifest schema",
    )

    config_models = {
        model["name"]: model
        for model in trusted_config["models"]
    }
    manifest_models = manifest.get("models", {})

    require(
        set(manifest_models) == set(config_models),
        "Provenance manifest model set differs from trusted config",
    )

    for name, model_config in config_models.items():
        require(
            manifest_models[name].get("factory") == model_config["factory"],
            f"{name}: manifest factory differs from trusted config",
        )

    require(config.get("schema_version") == 1, "Unexpected config schema")
    require(config.get("protocol") == "fixed_train_validation_only",
            "Unexpected experiment protocol")
    require(config.get("seeds") == [0, 1, 2, 3, 4],
            "Expected seeds 0..4")

    model_names = [model["name"] for model in config["models"]]
    require(len(model_names) == len(set(model_names)),
            "Duplicate model names in config")
    require(set(model_names) == EXPECTED_MODELS,
            f"Unexpected model set: {model_names}")

    require("fatal_error" not in summary,
            f"Runner reported fatal_error: {summary.get('fatal_error')}")
    require(summary.get("protocol") == config["protocol"],
            "Summary/config protocol mismatch")
    require(summary.get("test_scored") is False,
            "Runner summary says test was scored")

    expected_count = len(args.datasets) * len(EXPECTED_MODELS) * 5
    require(summary.get("counts") == {"complete": expected_count},
            f"Expected {expected_count} complete runs; got {summary.get('counts')}")

    summary_runs = summary.get("runs", [])
    require(len(summary_runs) == expected_count,
            f"Expected {expected_count} summary entries; got {len(summary_runs)}")
    require(all(item.get("status") == "complete" for item in summary_runs),
            "Summary contains a non-complete run")

    expected_paths = {
        (dataset, seed, model)
        for dataset in args.datasets
        for seed in range(5)
        for model in EXPECTED_MODELS
    }
    actual_paths = set()
    for item in summary_runs:
        parts = Path(item["path"]).parts
        require(len(parts) >= 4, f"Unexpected run path: {item['path']}")
        dataset, seed_part, model = parts[0], parts[1], parts[2]
        require(seed_part.startswith("seed_"), f"Bad seed path: {item['path']}")
        seed = int(seed_part.removeprefix("seed_"))
        actual_paths.add((dataset, seed, model))

    require(actual_paths == expected_paths,
            f"Run path matrix mismatch; missing={expected_paths - actual_paths}, "
            f"unexpected={actual_paths - expected_paths}")

    metric_file = Path(inspect.getfile(ranking_metrics))
    pinned_metric = subprocess.check_output([
        "git", "show",
        f"{args.metrics_revision}:src/ecod_lab/evaluation/metrics.py"
    ])
    metric_hash = sha256_file(metric_file)
    require(metric_hash == hashlib.sha256(pinned_metric).hexdigest(),
            "Metrics implementation differs from the pinned revision")

    # False bypasses Phuc's legacy 120-run gate only. The reader still checks
    # checksums, duplicate keys, shared row IDs/labels and backend consistency.
    runs = load_runs(args.input, require_complete=False)
    require(len(runs) == expected_count,
            f"Artifact reader loaded {len(runs)} runs, expected {expected_count}")

    datasets = {
        name: load_dataset(name, args.data_dir / "raw")
        for name in args.datasets
    }
    folds = {}
    for name, dataset in datasets.items():
        test_indices = None
        for seed in range(5):
            split, digest = load_split(dataset, args.data_dir / "splits", seed)
            if test_indices is None:
                test_indices = split["test"]
            else:
                np.testing.assert_array_equal(test_indices, split["test"])

            prep = make_preprocessor()
            prep.fit(dataset.X[split["train"]])
            validation = prep.transform(dataset.X[split["validation"]])
            folds[name, seed] = (
                split,
                digest,
                split_content_sha256(split),
                preprocessing_state(prep),
                validation,
            )

    verified = []
    backends = Counter()
    seen = set()

    for run in runs:
        meta = run["meta"]
        original = meta["original_runner_metadata"]
        dataset_name = original["dataset"]
        model_name = original["model"]["name"]
        seed = original["seed"]

        require(
            model_name in config_models,
            f"Unexpected model in artifact: {model_name}",
        )

        verify_model_provenance(
            original=original,
            expected_model=config_models[model_name],
            manifest_entry=manifest_models[model_name],
            repo_root=repo_root,
        )

        key = (dataset_name, seed, model_name)
        require(key in expected_paths, f"Unexpected artifact: {key}")
        require(key not in seen, f"Duplicate artifact: {key}")
        seen.add(key)

        require(original.get("status") == "complete",
                f"{key}: original runner status is not complete")
        require(original.get("test_scored") is False,
                f"{key}: test_scored is not false")
        require(original.get("protocol") == "fixed_train_validation_only",
                f"{key}: unexpected protocol")
        require(original["config_sha256"] == sha256_file(config_path),
                f"{key}: config checksum mismatch")

        dataset = datasets[dataset_name]
        split, digest, content_digest, state, validation = folds[dataset_name, seed]

        require(original["source_sha256"] == dataset.source_sha256,
                f"{key}: dataset source checksum mismatch")
        require(original["split_sha256"] == digest,
                f"{key}: split checksum mismatch")
        require(original["split_content_sha256"] == content_digest,
                f"{key}: split content checksum mismatch")
        require(original["preprocessing"] == state,
                f"{key}: preprocessing state mismatch")
        require(
            original["retained_feature_names"] ==
            [dataset.feature_names[j] for j in state["kept_feature_indices"]],
            f"{key}: retained feature names mismatch",
        )

        score_path = run["path"].with_name("validation_scores.npz")
        with np.load(score_path, allow_pickle=False) as arrays:
            np.testing.assert_array_equal(arrays["row_indices"], split["validation"])
            np.testing.assert_array_equal(
                arrays["y_true"], dataset.y[split["validation"]]
            )
            np.testing.assert_allclose(
                arrays["X_validation"], validation, rtol=1e-12, atol=1e-12
            )
            require(
                not np.intersect1d(arrays["row_indices"], split["test"]).size,
                f"{key}: test row appears in validation scores",
            )

            direction = original["model"]["score_direction"]
            expected_scores = (
                arrays["raw_scores"]
                if direction == "higher"
                else -arrays["raw_scores"]
            )
            np.testing.assert_array_equal(arrays["scores"], expected_scores)

        stored_metrics = json.loads(
            run["path"].with_name("metrics.json").read_text(encoding="utf-8")
        )
        recomputed_metrics = ranking_metrics(run["y"], run["scores"])
        require(stored_metrics == recomputed_metrics == run["metrics"],
                f"{key}: metrics mismatch")

        timing = original["timings_seconds"]
        require(
            timing["fit_plus_score"] == timing["fit"] + timing["score_validation"],
            f"{key}: fit_plus_score timing mismatch",
        )
        require(timing["run_total"] >= timing["fit_plus_score"],
                f"{key}: run_total is smaller than fit_plus_score")
        require(
            all(np.isfinite(value) and value >= 0 for value in timing.values()),
            f"{key}: invalid timing",
        )

        expected_backend = EXPECTED_BACKENDS[model_name]
        require(original["model_backend"] == expected_backend,
                f"{key}: expected backend {expected_backend}, "
                f"got {original['model_backend']}")

        parameters = original["model"].get("parameters", {})
        effective = original["effective_parameters"]

        if model_name == "ecod-background-train":
            require(parameters.get("reference_mode") == "train",
                    f"{key}: background ECOD must use reference_mode=train")

        if model_name == "hbos-numpy":
            require(parameters.get("use_pyod") is False,
                    f"{key}: expected NumPy HBOS backend")

        if model_name == "lof":
            require(effective.get("novelty") is True,
                    f"{key}: LOF must use novelty=True")
            require(effective.get("n_neighbors_used") == 20,
                    f"{key}: unexpected effective LOF neighbor count")

        if model_name == "isolation-forest":
            require(effective.get("random_state") == seed,
                    f"{key}: Isolation Forest random_state mismatch")
            require(
                effective.get("max_samples_used") ==
                min(256, len(split["train"])),
                f"{key}: Isolation Forest max_samples mismatch",
            )

        if model_name in ("ecod-paper", "ecod-background-train"):
            require(original.get("threshold_source") == "train",
                    f"{key}: ECOD threshold must come from train only")

        require(original.get("metrics_source_sha256") == metric_hash,
                f"{key}: metrics source checksum mismatch")

        backends[f"{model_name}:{expected_backend}"] += 1
        verified.append({
            "dataset": dataset_name,
            "model": model_name,
            "seed": seed,
            "run": str(run["path"].relative_to(args.input)),
            "run_sha256": sha256_file(run["path"]),
            "scores_sha256": original["scores_sha256"],
        })

    require(seen == expected_paths,
            f"Loaded artifact matrix mismatch; missing={expected_paths - seen}")

    proof = {
        "status": "PASS",
        "protocol": "fixed_train_validation_only",
        "datasets": list(args.datasets),
        "models": model_names,
        "seeds": [0, 1, 2, 3, 4],
        "runs_verified": len(runs),
        "test_scored": False,
        "backend_counts": dict(backends),
        "metrics_dependency_revision": args.metrics_revision,
        "metrics_source_sha256": metric_hash,
        "runner_code": summary["code"],
        "environment": summary["environment"],
        "verification_script_sha256": sha256_file(__file__),
        "split_content_sha256": {
            f"{name}/seed_{seed}": value[2]
            for (name, seed), value in folds.items()
        },
        "legacy_120_run_gate": "NOT USED; verified exact Issue #11 matrix independently",
        "report_generated": False,
        "raw_artifacts_committed": False,
        "verified_run_hashes": verified,
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(proof, indent=2, allow_nan=False) + "\n")

    print(
        f"PASS: {len(runs)} Issue #11 runs; "
        f"{len(args.datasets) * 5} shared dataset/seed splits; "
        f"five models; validation-only; {args.output}"
    )


if __name__ == "__main__":
    main()

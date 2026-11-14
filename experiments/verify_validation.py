"""Verify the shared week-one runner artifacts using Phúc's existing reader.

Requires the evaluation dependency in an integration worktree. Never scores test.
"""

import argparse
from collections import Counter
import inspect
import json
from pathlib import Path
import subprocess

import numpy as np

from ecod_lab.data.datasets import SOURCES, load_dataset, sha256_file
from ecod_lab.data.preprocessing import make_preprocessor, preprocessing_state
from ecod_lab.data.splits import load_split, split_content_sha256


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, required=True, help="New small verification JSON")
    parser.add_argument("--report-output", type=Path, help="New local directory for Phúc's reader check")
    parser.add_argument("--metrics-revision", default="a119ef516e7a0f355f938816d70021a320f2c1c8")
    args = parser.parse_args()
    from ecod_lab.evaluation import ranking_metrics
    from ecod_lab.evaluation.artifacts import load_runs

    metric_file = Path(inspect.getfile(ranking_metrics))
    import hashlib
    pinned_metric = subprocess.check_output([
        "git", "show", f"{args.metrics_revision}:src/ecod_lab/evaluation/metrics.py"])
    assert sha256_file(metric_file) == hashlib.sha256(pinned_metric).hexdigest()
    summary = json.loads((args.input / "summary.json").read_text())
    assert summary["counts"] == {"complete": 120} and "fatal_error" not in summary
    assert summary["test_scored"] is False
    runs = load_runs(args.input, require_complete=True)
    assert len(runs) == 120
    datasets = {name: load_dataset(name, args.data_dir / "raw") for name in SOURCES}
    quality, folds = {}, {}
    for name, dataset in datasets.items():
        audit = dataset.summary()
        complete = ~np.isnan(dataset.X).any(axis=1)
        _, inverse, counts = np.unique(dataset.X[complete], axis=0,
                                       return_inverse=True, return_counts=True)
        positive_counts = np.bincount(inverse, weights=dataset.y[complete])
        quality[name] = {
            "source_sha256": dataset.source_sha256,
            "shape": list(dataset.X.shape), "anomalies": int(dataset.y.sum()),
            "anomaly_fraction": float(dataset.y.mean()),
            "missing_values": int(np.isnan(dataset.X).sum()),
            "constant_feature_indices": audit["constant_feature_indices"],
            "duplicate_complete_feature_rows": int(complete.sum() - len(counts)),
            "complete_feature_vectors_with_both_labels": int(
                np.sum((positive_counts > 0) & (positive_counts < counts))),
        }
        test = None
        for seed in range(5):
            split, digest = load_split(dataset, args.data_dir / "splits", seed)
            if test is None:
                test = split["test"]
            np.testing.assert_array_equal(test, split["test"])
            prep = make_preprocessor()
            prep.fit(dataset.X[split["train"]])
            # Validation only. Test indices are checked, never transformed/scored.
            validation = prep.transform(dataset.X[split["validation"]])
            folds[name, seed] = (split, digest, split_content_sha256(split),
                                  preprocessing_state(prep), validation)
    verified, backends = [], Counter()
    for run in runs:
        meta = run["meta"]["original_runner_metadata"]
        dataset = datasets[meta["dataset"]]
        split, digest, content_digest, state, validation = folds[meta["dataset"], meta["seed"]]
        assert meta["source_sha256"] == dataset.source_sha256
        assert meta["split_sha256"] == digest and meta["split_content_sha256"] == content_digest
        assert meta["preprocessing"] == state
        assert meta["retained_feature_names"] == [dataset.feature_names[j] for j in state["kept_feature_indices"]]
        with np.load(run["path"].with_name("validation_scores.npz"), allow_pickle=False) as arrays:
            np.testing.assert_array_equal(arrays["row_indices"], split["validation"])
            np.testing.assert_array_equal(arrays["y_true"], dataset.y[split["validation"]])
            np.testing.assert_allclose(arrays["X_validation"], validation, rtol=1e-12, atol=1e-12)
            assert not np.intersect1d(arrays["row_indices"], split["test"]).size
        stored = json.loads(run["path"].with_name("metrics.json").read_text())
        assert stored == ranking_metrics(run["y"], run["scores"]) == run["metrics"]
        timing = meta["timings_seconds"]
        assert timing["fit_plus_score"] == timing["fit"] + timing["score_validation"]
        assert timing["run_total"] >= timing["fit_plus_score"]
        assert all(value >= 0 and np.isfinite(value) for value in timing.values())
        name = meta["model"]["name"]
        expected_backend = "numpy" if name in ("ecod-paper", "hbos") else "sklearn"
        assert meta["model_backend"] == expected_backend
        if name == "hbos":
            assert meta["model"]["parameters"]["use_pyod"] is False
        if name == "lof":
            assert meta["effective_parameters"]["novelty"] is True
            assert meta["effective_parameters"]["n_neighbors_used"] == 20
        if name == "isolation-forest":
            assert meta["effective_parameters"]["random_state"] == meta["seed"]
            assert meta["effective_parameters"]["max_samples_used"] == min(256, len(split["train"]))
        backends[name + ":" + expected_backend] += 1
        verified.append({"run": str(run["path"].relative_to(args.input)),
                         "run_sha256": sha256_file(run["path"]),
                         "scores_sha256": meta["scores_sha256"]})
    if args.report_output:
        from ecod_lab.evaluation.report import generate_report
        groups = generate_report(args.input, args.report_output, require_complete=True, make_plots=False)
        assert len(groups) == 24
    proof = {
        "status": "PASS", "protocol": "fixed_train_validation_only", "runs_verified": len(runs),
        "test_scored": False, "backend_counts": dict(backends),
        "metrics_dependency_revision": args.metrics_revision,
        "metrics_source_sha256": sha256_file(metric_file),
        "runner_code": summary["code"], "environment": summary["environment"],
        "verification_script_sha256": sha256_file(__file__),
        "dataset_quality": quality,
        "split_content_sha256": {f"{name}/seed_{seed}": value[2] for (name, seed), value in folds.items()},
        "phuc_reader_120_run_gate": "PASS", "phuc_report_24_groups": bool(args.report_output),
        "cross_platform": "Controlled ZIP repacking test passes; original Windows NPZ files unavailable for direct byte/array comparison here.",
        "raw_artifacts_committed": False, "verified_run_hashes": verified,
    }
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(proof, indent=2, allow_nan=False) + "\n")
    print(f"PASS: {len(runs)} genuine runs, 30 shared splits, fitted backends/timings, labels, metrics and validation-only rows; {args.output}")


if __name__ == "__main__":
    main()

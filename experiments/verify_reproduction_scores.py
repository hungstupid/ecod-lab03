"""Verify a Table IV replay's declared run matrix and raw ROC-AUC scores."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score


def verify(run):
    manifest = json.loads((run / "run.json").read_text(encoding="utf-8"))
    if (manifest["protocol"] != "equivalent_to_paper_table4_pool_only"
            or manifest["test_scored"] is not False):
        raise ValueError("Expected the Table IV development-pool protocol.")
    models = [spec["name"] for spec in manifest["models"]]
    expected = {(dataset, trial, model) for dataset in manifest["pool_sizes"]
                for trial in range(int(manifest["args"]["trials"])) for model in models}
    with (run / "trials.csv").open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    index = {(row["dataset"], int(row["trial"]), row["model"]): row for row in rows}
    if not expected or len(set(models)) != len(models) or len(index) != len(rows) or index.keys() != expected:
        raise ValueError("Missing, duplicate or unexpected Table IV trials.")
    files = {key: run / "scores" / key[0] / f"trial_{key[1]}" / f"{key[2]}.npz" for key in index}
    if set(files.values()) != set((run / "scores").rglob("*.npz")):
        raise ValueError("Missing or unexpected Table IV raw score files.")
    worst = 0.0
    for key, row in index.items():
        if row["status"] != "ok" or row["error"] or (key[2] == "hbos" and row["backend"] != "pyod"):
            raise ValueError(f"Reproduction trial failed or used an unexpected backend: {key}")
        with np.load(files[key], allow_pickle=False) as raw:
            scores, labels, ids = raw["scores"], raw["y_true"], raw["row_indices"]
        if (scores.ndim != 1 or scores.shape != labels.shape or scores.shape != ids.shape
                or not np.isfinite(scores).all() or scores.dtype.kind not in "biuf"
                or labels.dtype.kind not in "biuf" or not np.array_equal(np.unique(labels), (0, 1))
                or ids.dtype.kind not in "iu" or np.any(ids < 0) or len(np.unique(ids)) != len(ids)
                or len(ids) != int(row["n_eval"]) or int(labels.sum()) != int(row["n_anomaly_eval"])):
            raise ValueError(f"Invalid Table IV score rows: {key}")
        saved = float(row["roc_auc"])
        if not np.isfinite(saved) or not 0 <= saved <= 1:
            raise ValueError(f"Invalid Table IV AUC: {key}")
        worst = max(worst, abs(float(roc_auc_score(labels, scores)) - saved))
    if worst > 1e-12:
        raise ValueError(f"Recomputed Table IV ROC-AUC differs by {worst:.3g}.")
    return len(index), worst


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args(argv)
    trials, difference = verify(args.run)
    print(f"Verified {trials} Table IV trials, max |Δ ROC-AUC| {difference:.3g}")


if __name__ == "__main__":
    main()

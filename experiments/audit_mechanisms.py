"""Run the prespecified smoothing/weighting controls and duplicate sensitivity."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

from ecod_lab.data.benchmark import array_hash, load_entry
from ecod_lab.data.preprocessing import make_preprocessor
from ecod_lab.evaluation.metrics import ranking_metrics
from ecod_lab.models import ECODBackground, ECODBackgroundPCA, ECODPaper
from experiments import week2
from experiments.audit_data import row_keys
from experiments.run_validation import code_provenance, environment


def background_controls(train, validation):
    model = ECODBackground().fit(train)
    parts = model.explain(validation)
    left, right = parts["left_scores"], parts["right_scores"]
    automatic = np.where(model.skewness_ < 0, left, right)
    return {
        "paper": ECODPaper().fit(train).decision_function(validation),
        "smoothed_paper": np.maximum.reduce((left.sum(axis=1), right.sum(axis=1), automatic.sum(axis=1))),
        "smoothed_fixed": (0.5 * (left + right)).sum(axis=1),
        "smoothed_learned": parts["scores"],
    }


def group_partition(X, y, split, seed):
    pool = np.sort(np.r_[split["train"], split["validation"]])
    _, groups = np.unique(row_keys(X[pool]), return_inverse=True)
    kfold = StratifiedGroupKFold(n_splits=4, shuffle=True, random_state=seed)
    train, validation = next(kfold.split(X[pool], y[pool], groups))
    if (np.intersect1d(groups[train], groups[validation]).size
            or not np.array_equal(np.sort(np.r_[train, validation]), np.arange(len(pool)))):
        raise ValueError("Group split failed to partition the non-test pool")
    return pool[train], pool[validation]


def prepare(dataset, train, validation):
    prep = make_preprocessor()
    return prep.fit_transform(dataset.X[train]), prep.transform(dataset.X[validation])


def save_fold(output, protocol, dataset, seed, ids, t, v, scores):
    labels = dataset.y[v]
    file = output / f"{protocol}-{dataset.name}-seed{seed}.npz"
    np.savez_compressed(file, train_ids=ids[t], row_ids=ids[v], y_true=labels, **scores)
    return [{"protocol": protocol, "dataset": dataset.name, "seed": seed, "model": model,
             "n_train": len(t), "n_validation": len(v), "n_validation_positives": int(labels.sum()),
             "partition_sha256": array_hash(ids[t], ids[v]), **ranking_metrics(labels, values)}
            for model, values in scores.items()]


def run(data_dir, output):
    cfg = week2.config(week2.ROOT / "experiments/week2-background-main6.json")
    output.mkdir(parents=True, exist_ok=False)
    raw_dir = output / "raw"
    raw_dir.mkdir()
    rows = []
    for entry in cfg["datasets"]:
        dataset, ids = load_entry(entry, data_dir)
        for seed in cfg["seeds"]:
            split = week2.fold(entry, dataset, ids, seed, data_dir)
            t, v = split["train"], split["validation"]
            scores = background_controls(*prepare(dataset, t, v))
            rows.extend(save_fold(raw_dir, "background_ablation", dataset, seed, ids, t, v, scores))
            if entry["id"] in ("breastw", "mammography"):
                t, v = group_partition(dataset.X, dataset.y, split, seed)
                train, validation = prepare(dataset, t, v)
                scores = {name: model.fit(train).decision_function(validation) for name, model in (
                    ("paper", ECODPaper()), ("background", ECODBackground()), ("pca", ECODBackgroundPCA()),
                )}
                rows.extend(save_fold(raw_dir, "vector_group", dataset, seed, ids, t, v, scores))
    with (output / "per-run.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    provenance = {"source": code_provenance(), "environment": environment(),
                  "config_sha256": cfg["config_sha256"], "test_scored": False}
    (output / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(f"Scored {len(rows)} model/split combinations")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.data_dir, args.output)

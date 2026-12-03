"""Run the prespecified smoothing/weighting controls and duplicate sensitivity."""

import argparse
import csv
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

from ecod_lab.data.benchmark import array_hash, load_entry
from ecod_lab.data.datasets import sha256_file
from ecod_lab.data.preprocessing import make_preprocessor, preprocessing_state
from ecod_lab.data.splits import TEST_SEED, validate_split
from ecod_lab.evaluation.metrics import ranking_metrics
from ecod_lab.models import ECODBackground, ECODBackgroundPCA, ECODPaper
from experiments import week2
from experiments.audit_data import row_keys
from experiments.run_validation import code_provenance, environment, write_json


GROUP_DATASETS = ("breastw", "mammography")
MODELS = {"paper": ECODPaper, "background": ECODBackground, "pca": ECODBackgroundPCA}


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


def first_group_fold(X, y, pool, seed, folds):
    _, groups = np.unique(row_keys(X[pool]), return_inverse=True)
    kfold = StratifiedGroupKFold(n_splits=folds, shuffle=True, random_state=seed)
    train, validation = next(kfold.split(X[pool], y[pool], groups))
    if (np.intersect1d(groups[train], groups[validation]).size
            or not np.array_equal(np.sort(np.r_[train, validation]), np.arange(len(pool)))):
        raise ValueError("Group split did not partition the supplied pool")
    return pool[train], pool[validation]


def group_partition(X, y, split, seed):
    validate_split(split, len(y))
    pool = np.sort(np.r_[split["train"], split["validation"]])
    return first_group_fold(X, y, pool, seed, 4)


def group_holdout_split(X, y, seed):
    pool, test = first_group_fold(X, y, np.arange(len(y)), TEST_SEED, 5)
    train, validation = first_group_fold(X, y, pool, seed, 4)
    split = {"train": train, "validation": validation, "test": test}
    validate_split(split, len(y))
    if any(len(np.unique(y[part])) != 2 for part in split.values()):
        raise ValueError("Each group-disjoint partition must contain both classes")
    return split


def prepare(dataset, train, validation):
    prep = make_preprocessor()
    return prep.fit_transform(dataset.X[train]), prep.transform(dataset.X[validation])


def save_fold(output, protocol, dataset, seed, ids, t, v, scores):
    labels = dataset.y[v]
    file = output / f"{protocol}-{dataset.name}-seed{seed}.npz"
    rows = [{"protocol": protocol, "dataset": dataset.name, "seed": seed, "model": model,
             "n_train": len(t), "n_validation": len(v), "n_validation_positives": int(labels.sum()),
             "partition_sha256": array_hash(ids[t], ids[v]), **ranking_metrics(labels, values)}
            for model, values in scores.items()]
    with file.open("xb") as stream:
        np.savez_compressed(stream, train_ids=ids[t], row_ids=ids[v], y_true=labels, **scores)
    return rows


def score_group_holdout(dataset, ids, seed, raw_dir):
    split = group_holdout_split(dataset.X, dataset.y, seed)
    train = split["train"]
    prep = make_preprocessor()
    X_train = prep.fit_transform(dataset.X[train])
    models = {name: factory().fit(X_train) for name, factory in MODELS.items()}
    arrays = {"train_ids": ids[train]}
    rows = []
    for partition in ("validation", "test"):
        indices = split[partition]
        features = prep.transform(dataset.X[indices])
        labels = dataset.y[indices]
        arrays[f"{partition}_ids"] = ids[indices]
        arrays[f"{partition}_labels"] = labels
        for name, model in models.items():
            scores = model.decision_function(features)
            arrays[f"{partition}_{name}"] = scores
            rows.append({"dataset": dataset.name, "seed": seed, "partition": partition, "model": name,
                         "n_train": len(train), "n_train_positive": int(dataset.y[train].sum()),
                         "n_eval": len(indices), "n_positive": int(labels.sum()),
                         "partition_sha256": array_hash(ids[train], ids[indices]), **ranking_metrics(labels, scores)})
    with (raw_dir / f"{dataset.name}-seed{seed}.npz").open("xb") as stream:
        np.savez_compressed(stream, **arrays)
    return rows, {"source_sha256": dataset.source_sha256, "preprocessing": preprocessing_state(prep)}


def run(data_dir, output, *, group_holdout=False):
    cfg = week2.config(week2.ROOT / "experiments/week2-background-main6.json")
    output.mkdir(parents=True, exist_ok=False)
    raw_dir = output / "raw"
    raw_dir.mkdir()
    rows, fold_provenance = [], {}
    for entry in cfg["datasets"]:
        if group_holdout and entry["id"] not in GROUP_DATASETS:
            continue
        dataset, ids = load_entry(entry, data_dir)
        for seed in cfg["seeds"]:
            if group_holdout:
                scores, state = score_group_holdout(dataset, ids, seed, raw_dir)
                rows.extend(scores)
                fold_provenance[f"{entry['id']}/seed_{seed}"] = state
                continue
            split = week2.fold(entry, dataset, ids, seed, data_dir)
            t, v = split["train"], split["validation"]
            scores = background_controls(*prepare(dataset, t, v))
            rows.extend(save_fold(raw_dir, "background_ablation", dataset, seed, ids, t, v, scores))
            if entry["id"] in GROUP_DATASETS:
                t, v = group_partition(dataset.X, dataset.y, split, seed)
                train, validation = prepare(dataset, t, v)
                scores = {name: factory().fit(train).decision_function(validation) for name, factory in MODELS.items()}
                rows.extend(save_fold(raw_dir, "vector_group", dataset, seed, ids, t, v, scores))
    with (output / "per-run.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    files = [output / "per-run.csv", *sorted(raw_dir.glob("*.npz"))]
    write_json(output / "provenance.json", {
        "source": code_provenance("experiments/audit_mechanisms.py", "experiments/audit_data.py",
                                  "experiments/week2.py"),
        "environment": environment(), "config_sha256": cfg["config_sha256"],
        "protocol": "group_holdout_sensitivity" if group_holdout else "development_validation_sensitivity",
        "test_scored": group_holdout, "historical_test_protocol": False,
        "folds": fold_provenance,
        "output_sha256": {path.relative_to(output).as_posix(): sha256_file(path) for path in files},
    })
    print(f"Scored {len(rows)} model/split combinations")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--group-holdout", action="store_true", help="Run the three-way group sensitivity protocol")
    args = parser.parse_args()
    run(args.data_dir, args.output, group_holdout=args.group_holdout)

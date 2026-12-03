"""Inventory the pinned data and measure exact feature overlap in the locked splits."""

import argparse
import csv
from itertools import combinations
from pathlib import Path

import numpy as np

from ecod_lab.data.benchmark import array_hash, load_entry
from ecod_lab.data.datasets import SOURCES, sha256_file
from ecod_lab.data.splits import split_content_sha256
from experiments import week2
from experiments.run_validation import code_provenance, environment, write_json


PARTITIONS = ("train", "validation", "test")


def row_keys(X):
    """Canonicalize signed zero and missing values for exact row comparison."""
    values = np.array(X, dtype="<f8", order="C", copy=True)
    values[values == 0] = 0
    values[np.isnan(values)] = np.nan
    return values.view(np.dtype((np.void, values.shape[1] * values.itemsize))).ravel()


def describe(entry, dataset, ids, unique, groups):
    X, y = dataset.X, dataset.y
    counts = np.bincount(groups)
    positives = np.bincount(groups, weights=y)
    source = SOURCES[entry["base_name"]] if entry["format"] == "week1" else entry["source"]
    feature_names = list(dataset.feature_names)
    if ids.shape != y.shape or ids.dtype.kind not in "iu" or np.any(ids < 0) or len(np.unique(ids)) != len(y):
        raise ValueError(f"{entry['id']}: invalid or duplicate source row IDs")
    if set(map(str.lower, feature_names)) & {"id", "outlier", "machine failure", "twf", "hdf", "pwf", "osf", "rnf"}:
        raise ValueError(f"{entry['id']}: target or excluded identifier in X")
    label_mapping = "Source binary benchmark y, 1=positive"
    if entry["format"] == "arff_tar":
        label_mapping = "DAMI Outlier yes=1, no=0"
    if entry["id"] == "ai4i":
        label_mapping = "UCI Machine failure 1=positive"
    return {
        "entry": entry["id"], "format": entry["format"], "source_url": source["url"],
        "source_sha256": source["sha256"], "member": entry.get("member"),
        "member_sha256": entry.get("member_sha256"), "source_shape": entry.get("source_shape", list(X.shape)),
        "shape": list(X.shape), "feature_names": feature_names, "sampling": entry.get("sampling"),
        "label_mapping": label_mapping,
        "labels": {"normal": int(len(y) - y.sum()), "anomaly": int(y.sum())},
        "missing_cells": int(np.isnan(X).sum()),
        "constant_features": [feature_names[j] for j, column in enumerate(X.T)
                              if len(np.unique(column[np.isfinite(column)])) == 1],
        "source_row_range_inclusive": [int(ids[0]), int(ids[-1])],
        "source_rows_unique": len(ids), "row_id_sha256": array_hash(ids),
        "content_sha256": array_hash(X, y, ids), "distinct_vectors": len(unique),
        "duplicate_rows_excess": len(y) - len(unique), "repeated_vector_groups": int((counts > 1).sum()),
        "conflicting_label_groups": int(((positives > 0) & (positives < counts)).sum()),
    }


def fold_row(suite, entry, dataset, ids, vector_ids, split, seed):
    row = {"suite": suite, "entry": entry["id"], "seed": seed,
           "split_content_sha256": split_content_sha256(split),
           "test_row_ids_sha256": array_hash(ids[split["test"]])}
    for part in PARTITIONS:
        row[f"{part}_rows"] = len(split[part])
        row[f"{part}_anomalies"] = int(dataset.y[split[part]].sum())
    for left, right in combinations(PARTITIONS, 2):
        shared_rows = np.intersect1d(ids[split[left]], ids[split[right]])
        if shared_rows.size:
            raise ValueError(f"{entry['id']}: overlapping source row IDs")
        shared = np.intersect1d(vector_ids[split[left]], vector_ids[split[right]])
        row[f"{left}_{right}_shared_vectors"] = len(shared)
        for part in (left, right):
            row[f"{left}_{right}_rows_in_{part}"] = int(np.isin(vector_ids[split[part]], shared).sum())
    return row


def run(data_dir, output, download):
    if output.exists():
        raise FileExistsError(output)
    inventory, uniqueness, folds, existing = [], {}, [], {}
    configs = {}
    for suite in ("main6", "extended30"):
        config_path = f"experiments/week2-background-{suite}.json"
        cfg = week2.config(week2.ROOT / config_path)
        configs[config_path] = cfg["config_sha256"]
        if cfg.get("data_manifest_sha256"):
            configs[cfg["manifest"]] = cfg["data_manifest_sha256"]
        for entry in cfg["datasets"]:
            dataset, ids = load_entry(entry, data_dir, download=download)
            unique, groups = np.unique(row_keys(dataset.X), return_inverse=True)
            name = entry["id"]
            inventory.append({"suite": suite, **describe(entry, dataset, ids, unique, groups)})
            normal = np.bincount(groups, weights=1 - dataset.y) > 0
            anomaly = np.bincount(groups, weights=dataset.y) > 0
            # Encode each vector's set of labels: 1 normal, 2 anomaly, 3 both.
            uniqueness[name] = (dataset.X.shape[1], unique, normal + 2 * anomaly)
            for seed in cfg["seeds"]:
                split = week2.fold(entry, dataset, ids, seed, data_dir)
                result = fold_row(suite, entry, dataset, ids, groups, split, seed)
                fixed = existing.setdefault(name, result["test_row_ids_sha256"])
                if fixed != result["test_row_ids_sha256"]:
                    raise ValueError(f"{name}: test changed across seeds")
                folds.append(result)
    matching = []
    for (a, (da, va, la)), (b, (db, vb, lb)) in combinations(uniqueness.items(), 2):
        if da == db:
            shared, ia, ib = np.intersect1d(va, vb, assume_unique=True, return_indices=True)
            if len(shared):
                matching.append({"left": a, "right": b, "shared_exact_vectors": len(shared),
                                 "left_unique": len(va), "right_unique": len(vb),
                                 "different_label_sets": int(np.count_nonzero(la[ia] != lb[ib])),
                                 "left_normal_right_anomaly": int(np.count_nonzero((la[ia] == 1) & (lb[ib] == 2))),
                                 "left_anomaly_right_normal": int(np.count_nonzero((la[ia] == 2) & (lb[ib] == 1)))})
    output.mkdir(parents=True, exist_ok=False)
    report = {"datasets": inventory, "same_width_ordered_feature_overlap": matching,
              "source_row_id_base": 0, "fixed_test_seed": 2026}
    write_json(output / "data-inventory.json", report)
    with (output / "split-overlap.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, list(folds[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(folds)
    write_json(output / "provenance.json", {
        "source": code_provenance("experiments/audit_data.py", "experiments/week2.py"),
        "environment": environment(), "configs_sha256": configs,
        "output_sha256": {name: sha256_file(output / name)
                          for name in ("data-inventory.json", "split-overlap.csv")},
    })
    print(f"Verified {len(inventory)} entries and {len(folds)} splits")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    run(args.data_dir, args.output, args.download)

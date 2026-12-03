"""One locked test set, five stratified train/validation partitions."""

import json
import hashlib
from pathlib import Path

import numpy as np
from sklearn.model_selection import train_test_split

from .datasets import sha256_file


TEST_SEED = 2026
SPLIT_SEEDS = tuple(range(5))


def split_content_sha256(split):
    """Portable digest of the indices, independent of NPZ ZIP headers/packing."""
    digest = hashlib.sha256()
    for key in ("train", "validation", "test"):
        values = np.asarray(split[key])
        if values.ndim != 1 or not np.issubdtype(values.dtype, np.integer):
            raise ValueError("Split content hash requires integer index vectors")
        digest.update(key.encode("ascii") + b"\0")
        digest.update(len(values).to_bytes(8, "little"))
        digest.update(np.asarray(values, dtype="<i8").tobytes())
    return digest.hexdigest()


def validate_split(split, n_rows):
    groups = [np.asarray(split[key]) for key in ("train", "validation", "test")]
    for group in groups:
        if (group.ndim != 1 or not np.issubdtype(group.dtype, np.integer)
                or len(group) == 0):
            raise ValueError("Each split must be a nonempty integer vector")
    all_indices = np.concatenate(groups)
    if not np.array_equal(np.sort(all_indices), np.arange(n_rows)):
        raise ValueError("Split indices must be disjoint and cover each source row once")


def make_splits(y):
    y = np.asarray(y)
    if y.ndim != 1 or y.dtype.kind not in "biuf" or not np.array_equal(np.unique(y), [0, 1]):
        raise ValueError("Stratification requires a one-dimensional binary label vector")
    remaining, test = train_test_split(
        np.arange(len(y)), test_size=0.2, random_state=TEST_SEED, stratify=y,
    )
    splits = {}
    for seed in SPLIT_SEEDS:
        train, validation = train_test_split(
            remaining, test_size=0.25, random_state=seed, stratify=y[remaining],
        )
        split = {"train": np.sort(train), "validation": np.sort(validation),
                 "test": np.sort(test)}
        validate_split(split, len(y))
        if any(len(np.unique(y[indices])) != 2 for indices in split.values()):
            raise ValueError("Every partition must contain both label classes")
        splits[seed] = split
    return splits


def save_splits(dataset, output_dir):
    """Do not silently replace partitions created with another data/version."""
    directory = Path(output_dir) / dataset.name
    directory.mkdir(parents=True, exist_ok=True)
    splits = make_splits(dataset.y)
    manifest = {
        "schema_version": 1, "dataset": dataset.name,
        "source_sha256": dataset.source_sha256, "n_rows": len(dataset.y),
        "test_seed": TEST_SEED, "test_fraction": 0.2,
        "validation_fraction_of_remaining": 0.25,
        "split_seeds": list(SPLIT_SEEDS), "stratified": True,
        "row_index": "zero-based source row order", "files": {},
    }
    for seed, split in splits.items():
        path = directory / f"seed_{seed}.npz"
        if path.exists():
            with np.load(path, allow_pickle=False) as old:
                if set(old.files) != set(split) or any(
                    not np.array_equal(old[key], values) for key, values in split.items()
                ):
                    raise ValueError(f"{path}: existing split differs; left untouched")
        else:
            np.savez_compressed(path, **split)
        manifest["files"][str(seed)] = {
            "filename": path.name, "sha256": sha256_file(path),
            "counts": {key: len(values) for key, values in split.items()},
            "anomalies": {key: int(dataset.y[values].sum())
                          for key, values in split.items()},
        }
    manifest_path = directory / "manifest.json"
    if manifest_path.exists() and json.loads(manifest_path.read_text()) != manifest:
        raise ValueError(f"{manifest_path}: existing manifest differs; left untouched")
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def load_split(dataset, splits_dir, seed):
    directory = Path(splits_dir) / dataset.name
    manifest = json.loads((directory / "manifest.json").read_text())
    if (manifest["dataset"] != dataset.name
            or manifest["source_sha256"] != dataset.source_sha256
            or manifest["test_seed"] != TEST_SEED
            or manifest["test_fraction"] != 0.2
            or manifest["validation_fraction_of_remaining"] != 0.25
            or manifest["split_seeds"] != list(SPLIT_SEEDS)
            or manifest["n_rows"] != len(dataset.y)):
        raise ValueError("Split manifest does not match the registered dataset/protocol")
    entry = manifest["files"][str(seed)]
    path = directory / f"seed_{seed}.npz"
    if sha256_file(path) != entry["sha256"]:
        raise ValueError(f"{path}: split checksum mismatch")
    with np.load(path, allow_pickle=False) as arrays:
        split = {key: arrays[key].copy() for key in ("train", "validation", "test")}
    validate_split(split, len(dataset.y))
    # Recreate the fixed protocol to reject a tampered manifest plus split file.
    expected = make_splits(dataset.y)[seed]
    if any(not np.array_equal(split[key], expected[key]) for key in split):
        raise ValueError("Split indices do not match the fixed stratified protocol")
    return split, entry["sha256"]

"""Versioned handoff between the experiment runner and member 4.

One run.json and predictions.csv per dataset/model/seed. Never read test scores.
"""

import csv
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np

from .metrics import ranking_metrics

DATASETS = ("breastw", "cardio", "mammography", "satimage-2", "ionosphere", "ai4i")
MODELS = ("ecod", "iforest", "lof", "hbos")
TEXT_FIELDS = ("dataset", "model", "protocol", "split_id", "dataset_source",
               "source_commit", "backend", "preprocessing", "hardware")


def file_sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git_state(root):
    """Record Git provenance only when the given directory is the checkout root."""
    state = {"git_commit": None, "worktree_dirty": None}
    executable = shutil.which("git")
    if executable is None:
        return state
    root = Path(root).resolve()
    git = [executable, "-C", str(root)]
    revision = subprocess.run([*git, "rev-parse", "--show-toplevel", "HEAD"],
                              capture_output=True, text=True, check=False)
    if revision.returncode == 0:
        toplevel, head = revision.stdout.splitlines()
        if Path(toplevel).resolve() == root:
            dirty = subprocess.check_output([*git, "status", "--porcelain"], text=True)
            state = {"git_commit": head, "worktree_dirty": bool(dirty.strip())}
    return state


def source_identifier(code):
    commit = code.get("git_commit")
    if commit:
        return commit + ("+dirty" if code.get("worktree_dirty") else "")
    hashes = code.get("source_sha256")
    if not isinstance(hashes, dict) or not hashes or any(
            not isinstance(path, str) or not isinstance(digest, str)
            or re.fullmatch("[0-9a-f]{64}", digest) is None for path, digest in hashes.items()
    ):
        raise ValueError("Archived runs must record a source fingerprint.")
    return "sha256:" + hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()


def validate_metadata(meta):
    if meta.get("schema_version") != 1:
        raise ValueError("Expected schema_version=1.")
    for key in TEXT_FIELDS:
        if not isinstance(meta.get(key), str) or not meta[key].strip():
            raise ValueError(f"Missing metadata: {key}")
    if meta.get("split") != "validation":
        raise ValueError("Week 1 accepts validation only; test must remain unopened.")
    if type(meta.get("seed")) is not int or meta["seed"] not in range(5):
        raise ValueError("seed must be an integer in 0..4.")
    if type(meta.get("is_demo")) is not bool:
        raise ValueError("is_demo must explicitly be true or false.")
    if meta.get("score_direction") not in ("higher", "lower"):
        raise ValueError("Declare score_direction as higher or lower.")
    for key in ("params", "versions"):
        if not isinstance(meta.get(key), dict):
            raise ValueError(f"{key} must be an object.")
    if not meta["versions"]:
        raise ValueError("Record library versions.")
    if "split_content_sha256" in meta and not re.fullmatch("[0-9a-f]{64}", str(meta["split_content_sha256"])):
        raise ValueError("split_content_sha256 must be a SHA-256 hex digest.")
    for key in ("fit_seconds", "score_seconds"):
        value = meta.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not np.isfinite(value) or value < 0:
            raise ValueError(f"{key} must be finite and nonnegative.")
    if "threshold" in meta:
        if meta.get("threshold_source") != "train":
            raise ValueError("Error-analysis threshold must be fixed from train.")
        if not np.isfinite(float(meta["threshold"])):
            raise ValueError("threshold must be finite.")


def load_run(path):
    path = Path(path)
    meta = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(meta.get("model"), dict):
        from .hung_artifacts import load_hung_run
        run = load_hung_run(path, meta, file_sha256, source_identifier)
        if run is not None:
            validate_metadata(run["meta"])
        return run
    validate_metadata(meta)
    predictions = path.with_name("predictions.csv")
    with predictions.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not {"row_id", "y_true", "score"}.issubset(reader.fieldnames or []):
            raise ValueError(f"{predictions}: expected row_id,y_true,score.")
        rows = list(reader)
    ids = [row["row_id"] for row in rows]
    if any(not value for value in ids) or len(set(ids)) != len(ids):
        raise ValueError(f"{predictions}: empty or duplicate row_id.")
    y = np.array([float(row["y_true"]) for row in rows])
    scores = np.array([float(row["score"]) for row in rows])
    metrics = ranking_metrics(y, scores, score_direction=meta["score_direction"])
    return {"meta": meta, "rows": rows, "y": y.astype(int),
            "scores": scores if meta["score_direction"] == "higher" else -scores,
            "metrics": metrics, "path": path,
            "input_hashes": {str(path): file_sha256(path),
                             str(predictions): file_sha256(predictions)}}


def load_runs(root, *, require_complete=False):
    records = [load_run(path) for path in sorted(Path(root).rglob("run.json"))]
    runs = [run for run in records if run is not None]
    if not runs:
        raise ValueError(f"No run.json found under {root}.")
    if len({r["meta"]["is_demo"] for r in runs}) != 1:
        raise ValueError("Do not mix demo and real runs.")
    seen, splits, settings = set(), {}, {}
    for run in runs:
        m = run["meta"]
        key = (m["dataset"], m["model"], m["protocol"], m["seed"])
        if key in seen:
            raise ValueError(f"Duplicate run: {key}")
        seen.add(key)
        split_key = (m["dataset"], m["seed"])
        signature = (m.get("split_content_sha256", m["split_id"]), m["dataset_source"], m["preprocessing"],
                     json.dumps(m.get("preprocessing_state"), sort_keys=True),
                     json.dumps(m.get("retained_feature_names")),
                     sorted(zip((row["row_id"] for row in run["rows"]), run["y"].tolist())))
        if split_key in splits and splits[split_key] != signature:
            raise ValueError(f"Models must share row IDs, labels and preprocessing: {split_key}")
        splits[split_key] = signature
        group = key[:3]
        # random_state is allowed to follow the repeated split seed.
        params = {k: v for k, v in m["params"].items() if k != "random_state"}
        config = json.dumps({k: m[k] for k in ("backend", "versions", "source_commit", "hardware")}, sort_keys=True)
        signature = (config, json.dumps(params, sort_keys=True))
        if group in settings and settings[group] != signature:
            raise ValueError(f"Do not pool different backend/configuration/environment: {group}")
        settings[group] = signature
    if require_complete:
        protocols = {r["meta"]["protocol"] for r in runs}
        expected = {(d, model, "fixed_train", seed) for d in DATASETS for model in MODELS for seed in range(5)}
        if (len(records) != len(runs) or any(r["meta"]["is_demo"] or r["meta"]["backend"] == "unrecorded" for r in runs)
                or protocols != {"fixed_train"} or seen != expected):
            raise ValueError(f"Expected 120 real fixed_train runs with recorded backends, no blocked/error runs (6 datasets x 4 models x 5 seeds); found {len(runs)} scored runs.")
    return runs


def write_run(directory, metadata, row_ids, y_true, scores, *, features=None):
    """Adapter for member 3; refuses overwrite and validates before writing."""
    validate_metadata(metadata)
    ranking_metrics(y_true, scores, score_direction=metadata["score_direction"])
    ids = [str(value) for value in row_ids]
    if len(ids) != len(y_true) or len(set(ids)) != len(ids) or any(not value for value in ids):
        raise ValueError("row_ids must be unique, nonempty and match labels.")
    features = {} if features is None else features
    if any(not str(k).startswith("x__") or len(v) != len(ids) for k, v in features.items()):
        raise ValueError("Feature columns must start x__ and match row count.")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    if any((directory / name).exists() for name in ("run.json", "predictions.csv")):
        raise FileExistsError(f"Run already exists: {directory}")
    with (directory / "predictions.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["row_id", "y_true", "score", *features])
        for i, row_id in enumerate(ids):
            writer.writerow([row_id, int(y_true[i]), float(scores[i]), *(v[i] for v in features.values())])
    (directory / "run.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")

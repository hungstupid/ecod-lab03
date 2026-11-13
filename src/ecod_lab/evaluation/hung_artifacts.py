"""Read Hưng's NPZ handoff from issue #3 without changing raw scores."""

import json

import numpy as np

from .metrics import ranking_metrics


def load_hung_run(path, original, sha256):
    if (original.get("schema_version") != 1 or original.get("protocol") != "fixed_train_validation_only"
            or original.get("test_scored") is not False):
        raise ValueError(f"{path}: expected fixed train / validation-only artifact.")
    if original.get("status") in ("blocked", "error"):
        return None
    if original.get("status") not in ("complete", "scores_only"):
        raise ValueError(f"{path}: unknown runner status.")
    predictions = path.with_name("validation_scores.npz")
    if sha256(predictions) != original.get("scores_sha256"):
        raise ValueError(f"{path}: score checksum mismatch.")
    with np.load(predictions, allow_pickle=False) as archive:
        ids, y = archive["row_indices"], archive["y_true"]
        scores, raw = archive["scores"], archive["raw_scores"]
        features = archive["X_validation"] if "X_validation" in archive else None
    if ids.ndim != 1 or not np.issubdtype(ids.dtype, np.integer) or np.any(ids < 0) or len(set(ids.tolist())) != len(ids):
        raise ValueError(f"{path}: invalid original row indices.")
    metrics = ranking_metrics(y, scores)
    direction = original["model"].get("score_direction")
    if direction not in ("higher", "lower") or raw.shape != scores.shape or not np.isfinite(raw).all():
        raise ValueError(f"{path}: missing raw score convention.")
    if not np.array_equal(scores, raw if direction == "higher" else -raw):
        raise ValueError(f"{path}: normalized scores disagree with declared direction.")
    if len(ids) != len(y) or original.get("n_validation") != len(ids):
        raise ValueError(f"{path}: validation row count mismatch.")
    names = {"ecod-paper": "ecod", "isolation-forest": "iforest"}
    model = original["model"]["name"]
    code, env = original["code"], original["environment"]
    timings = original["timings_seconds"]
    meta = {
        "schema_version": 1, "dataset": original["dataset"], "model": names.get(model, model),
        "seed": original["seed"], "split": "validation", "protocol": "fixed_train", "is_demo": False,
        "split_id": original["split_sha256"], "dataset_source": original["source_sha256"],
        "source_commit": code["git_commit"] + ("+dirty" if code.get("worktree_dirty") else ""),
        "backend": original.get("model_backend", "unrecorded"),
        "params": original["effective_parameters"], "versions": env,
        "preprocessing": "median/drop-constant/standard-scaler; fit train only",
        "preprocessing_state": original["preprocessing"],
        "hardware": json.dumps({k: env.get(k) for k in ("platform", "thread_environment")}, sort_keys=True),
        "score_direction": "higher", "fit_seconds": timings["fit"], "score_seconds": timings["score_validation"],
        "original_runner_metadata": original,
    }
    if "threshold" in original:
        threshold = float(original["threshold"]) * (1 if direction == "higher" else -1)
        meta.update(threshold=threshold, threshold_source=original.get("threshold_source"),
                    threshold_rule=original.get("threshold_rule"))
    rows = [{"row_id": str(row_id), "y_true": str(label), "score": str(score)}
            for row_id, label, score in zip(ids, y, scores)]
    if features is not None:
        if features.ndim != 2 or len(features) != len(ids) or not np.isfinite(features).all():
            raise ValueError(f"{path}: invalid validation feature matrix.")
        for row, values in zip(rows, features):
            row.update({f"x__scaled_feature_{j}": str(value) for j, value in enumerate(values)})
    return {"meta": meta, "rows": rows, "y": y.astype(int), "scores": scores,
            "metrics": metrics, "path": path,
            "input_hashes": {str(path): sha256(path), str(predictions): sha256(predictions)}}

"""Ranking metrics; binary label 1 always denotes an anomaly."""

import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score


def ranking_metrics(y_true, scores, *, score_direction="higher"):
    """Return AP and ROC-AUC without fitting a threshold or choosing a sign.

    Both classes are required. Reject undefined evaluation instead of silently
    averaging NaNs or assigning an artificial score to a one-class split.
    """
    y = np.asarray(y_true)
    s = np.asarray(scores)
    if np.iscomplexobj(s):
        raise ValueError("Scores must be real.")
    s = s.astype(float, copy=False)
    if y.ndim != 1 or s.ndim != 1 or y.shape != s.shape or not y.size:
        raise ValueError("Labels and scores must be nonempty matching 1D arrays.")
    if y.dtype.kind not in "biuf" or not np.array_equal(np.unique(y), [0, 1]):
        raise ValueError("Labels must contain both 0 (normal) and 1 (anomaly).")
    if not np.isfinite(s).all():
        raise ValueError("Scores must be finite.")
    if score_direction not in ("higher", "lower"):
        raise ValueError("score_direction must be higher or lower.")
    s = s if score_direction == "higher" else -s
    return {"ap": float(average_precision_score(y, s)),
            "roc_auc": float(roc_auc_score(y, s))}

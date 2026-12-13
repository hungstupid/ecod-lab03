"""Batch ranking measures and their independent audit implementation."""

import numpy as np
from scipy.stats import rankdata
from sklearn.metrics import average_precision_score, roc_auc_score


def metrics(y, s):
    if s.shape != y.shape or not np.isfinite(s).all() or set(np.unique(y)) != {0, 1}:
        raise ValueError("Invalid ranking or labels")
    return dict(ap=average_precision_score(y, s), auc=roc_auc_score(y, s))


def independent(y, s):
    """AP at complete tie blocks and Mann-Whitney AUC with midranks."""
    if s.shape != y.shape or not np.isfinite(s).all():
        raise ValueError("Invalid scores")
    order = np.argsort(-s)
    ends = np.r_[np.flatnonzero(np.diff(s[order])), len(s) - 1]
    positives = y.sum()
    tp = np.cumsum(y[order])[ends]
    ap = np.dot(np.diff(np.r_[0, tp]), tp / (ends + 1)) / positives
    auc = (rankdata(s)[y == 1].sum() - positives * (positives + 1) / 2) / (
        positives * (len(y) - positives)
    )
    return ap, auc

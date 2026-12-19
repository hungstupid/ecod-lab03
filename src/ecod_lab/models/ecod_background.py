"""Directional tail weighting on one unlabelled batch."""

import numpy as np
from .ecod_paper import tails


def normalize(u, v):
    """Normalize nonnegative evidence, splitting an uninformative pair evenly."""
    if not np.isfinite([u, v]).all() or np.any(u < 0) or np.any(v < 0):
        raise ValueError("Invalid tail evidence")
    total = u + v
    return np.divide(
        u, total, out=np.full_like(total, 0.5, dtype=float), where=total > 0
    )


class ECODBackground:
    def __init__(self, quantile=0.90, weighting="contrast"):
        if not 0 < quantile < 1 or weighting not in ("contrast", "suspect", "equal"):
            raise ValueError("Invalid quantile or weighting")
        self.quantile, self.weighting = quantile, weighting

    def fit(self, X):
        self.left_probabilities_, self.right_probabilities_, self.skewness_ = tails(X)
        self.n_samples_, self.n_features_in_ = self.left_probabilities_.shape
        L, R = self.left_scores_, self.right_scores_
        self.weights_left_ = np.full(self.n_features_in_, 0.5)
        if self.weighting != "equal":
            self.seed_scores_ = np.where(
                self.skewness_ == 0, L + R, np.maximum(L, R)
            ).sum(axis=1)
            self.seed_threshold_ = np.quantile(
                self.seed_scores_, self.quantile, method="linear"
            )
            A = self.suspect_mask_ = self.seed_scores_ >= self.seed_threshold_
            N = self.background_mask_ = ~A
            self.group_counts_ = {"A": int(A.sum()), "N": int(N.sum())}
            self.means_A_ = L[A].mean(axis=0), R[A].mean(axis=0)
            self.means_N_ = None
            self.contrast_ = self.means_A_
            self.weight_fallback_ = A.sum() < 2
            if self.weighting == "contrast":
                self.weight_fallback_ |= N.sum() < 3
                if N.any():
                    a, b = self.means_A_
                    c, d = self.means_N_ = L[N].mean(axis=0), R[N].mean(axis=0)
                    # Cross-products give the one-sided limit for a zero divisor.
                    self.contrast_ = a * d, b * c
                else:
                    self.contrast_ = None
            if not self.weight_fallback_:
                self.weights_left_ = normalize(*self.contrast_)
        self.weights_right_ = 1 - self.weights_left_
        self.decision_scores_ = (L * self.weights_left_ + R * self.weights_right_).sum(
            axis=1
        )
        return self

    @property
    def left_scores_(self):
        return -np.log(self.left_probabilities_)

    @property
    def right_scores_(self):
        return -np.log(self.right_probabilities_)

    @property
    def contributions_(self):
        return (
            self.left_scores_ * self.weights_left_
            + self.right_scores_ * self.weights_right_
        )

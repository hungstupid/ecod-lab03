"""Background-adjusted ECOD from the group's two-tail weighting proposal.

Training learns one left/right weight pair per feature without labels.
Scoring uses a fixed training ECDF by default; ``train_query`` explicitly
uses the concatenation of training rows and the current query batch.
"""

import numpy as np

from .ecod_paper import ECODPaper


class ECODBackground(ECODPaper):
    """Combine smoothed tail scores using train-only background adjustment.

    Parameters
    ----------
    reference_mode : {"train", "train_query"}, default="train"
        ECDF reference used for queries. Weight learning always uses only
        training rows. ``train_query`` is batch dependent and concatenates
        every query row, including when the query equals the training set.

    Notes
    -----
    Quantile 0.9, epsilon 1e-12 and the minimum group sizes are fixed by
    the proposal. This is a separate model from the paper's max-of-three
    score. ``decision_scores_`` always records fixed-train training scores.
    """

    _QUANTILE = 0.9
    _EPSILON = 1e-12

    def __init__(self, reference_mode="train"):
        if not isinstance(reference_mode, str) or reference_mode not in (
            "train", "train_query"
        ):
            raise ValueError("reference_mode must be 'train' or 'train_query'.")
        self.reference_mode = reference_mode

    def get_params(self, deep=True):
        """Return constructor parameters; supports scikit-learn cloning."""
        return {"reference_mode": self.reference_mode}

    @property
    def params(self):
        """Return the configuration, including fixed proposal constants."""
        return {**self.get_params(), "quantile": self._QUANTILE,
                "epsilon": self._EPSILON}

    @staticmethod
    def _smoothed_tails(X, sorted_reference):
        n = sorted_reference.shape[0]
        left = np.empty(X.shape, dtype=float)
        right = np.empty(X.shape, dtype=float)
        for j in range(X.shape[1]):
            column = sorted_reference[:, j]
            count_left = np.searchsorted(column, X[:, j], side="right")
            count_right = n - np.searchsorted(column, X[:, j], side="left")
            left[:, j] = (count_left + 1) / (n + 1)
            right[:, j] = (count_right + 1) / (n + 1)
        return left, right

    @staticmethod
    def _group_mean(values, mask):
        return values[mask].mean(axis=0) if mask.any() else None

    def fit(self, X):
        """Learn reference ECDFs, seed groups and fixed weights from X only."""
        # Reuse our own paper model's validation, reference copy and skewness.
        super().fit(X)
        self.reference_mode_ = self.reference_mode
        fl, fr = self._smoothed_tails(self.X_ref_, self.sorted_X_ref_)
        left, right = -np.log(fl), -np.log(fr)
        seed_parts = np.where(self.skewness_[None, :] == 0,
                              left + right, np.maximum(left, right))
        self.seed_scores_ = seed_parts.sum(axis=1)
        self.seed_threshold_ = float(np.quantile(
            self.seed_scores_, self._QUANTILE, method="linear"
        ))
        self.suspect_mask_ = self.seed_scores_ >= self.seed_threshold_
        self.background_mask_ = ~self.suspect_mask_
        self.group_counts_ = {"A": int(self.suspect_mask_.sum()),
                              "N": int(self.background_mask_.sum())}
        self.mean_left_A_ = self._group_mean(left, self.suspect_mask_)
        self.mean_right_A_ = self._group_mean(right, self.suspect_mask_)
        self.mean_left_N_ = self._group_mean(left, self.background_mask_)
        self.mean_right_N_ = self._group_mean(right, self.background_mask_)
        self.alpha_left_ = self.alpha_right_ = None
        if self.group_counts_["A"] and self.group_counts_["N"]:
            self.alpha_left_ = ((self.mean_left_A_ + self._EPSILON)
                                / (self.mean_left_N_ + self._EPSILON))
            self.alpha_right_ = ((self.mean_right_A_ + self._EPSILON)
                                 / (self.mean_right_N_ + self._EPSILON))

        self.weight_fallback_ = (self.group_counts_["A"] < 2
                                 or self.group_counts_["N"] < 3)
        if self.weight_fallback_:
            self.weights_left_ = np.full(self.n_features_in_, 0.5)
        else:
            # Equivalent to alpha_L / (alpha_L + alpha_R), without large ratios.
            numerator = ((self.mean_left_A_ + self._EPSILON)
                         * (self.mean_right_N_ + self._EPSILON))
            other = ((self.mean_right_A_ + self._EPSILON)
                     * (self.mean_left_N_ + self._EPSILON))
            self.weights_left_ = numerator / (numerator + other)
        self.weights_right_ = 1 - self.weights_left_
        self.decision_scores_ = (left * self.weights_left_
                                 + right * self.weights_right_).sum(axis=1)
        return self

    def explain(self, X):
        """Return probabilities, tail scores and feature contributions.

        Matrix entries have shape (n_query, n_features); ``scores`` is a
        vector. Neither queries nor this method change any fitted statistic.
        Empty queries are rejected, consistently with ECODPaper.
        """
        if not hasattr(self, "weights_left_"):
            raise RuntimeError("Call fit before scoring or explaining queries.")
        X = self._as_2d_finite_array(X, "X_query")
        if X.shape[1] != self.n_features_in_:
            raise ValueError("X_query must have the same number of features as train.")
        if self.reference_mode_ == "train":
            reference = self.sorted_X_ref_
        else:
            reference = np.sort(np.concatenate((self.X_ref_, X), axis=0), axis=0)
        fl, fr = self._smoothed_tails(X, reference)
        left, right = -np.log(fl), -np.log(fr)
        contributions = left * self.weights_left_ + right * self.weights_right_
        return {
            "left_probabilities": fl, "right_probabilities": fr,
            "left_scores": left, "right_scores": right,
            "contributions": contributions, "scores": contributions.sum(axis=1),
            "reference_size": reference.shape[0], "reference_mode": self.reference_mode_,
        }

    def decision_function(self, X):
        """Return scores of shape (n_query,); larger means more anomalous."""
        return self.explain(X)["scores"]

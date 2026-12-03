"""NumPy implementation of ECOD's empirical-CDF scoring equations.

Fit the reference distribution with :meth:`ECODPaper.fit`, then score query
rows with :meth:`ECODPaper.decision_function`. To reproduce the paper's
batch protocol, fit and score the same matrix. To evaluate a fixed-reference
protocol, fit only on training data and keep that fitted object unchanged.
"""

import numpy as np


def _skewness_moments(centered):
    third_moment = np.mean(centered ** 3, axis=0)
    sample_variance = np.sum(centered ** 2, axis=0) / (len(centered) - 1)
    return third_moment, sample_variance ** 1.5


class ECODPaper:
    """Paper-formula ECOD with an explicit empirical reference dataset.

    Higher scores indicate observations that are more extreme in the
    marginal feature distributions. This class returns raw scores and does
    not choose an outlier threshold.

    Parameters
    ----------
    None

    Attributes
    ----------
    X_ref_ : ndarray of shape (n_reference, n_features)
        Copy of the data used to estimate marginal distributions and skewness.
    skewness_ : ndarray of shape (n_features,)
        Paper sample-skewness coefficient for each reference feature.
    """

    def fit(self, X_ref):
        """Estimate per-feature ECDFs and skewness from reference rows."""
        X_ref = self._as_2d_finite_array(X_ref, "X_ref")
        if X_ref.shape[0] < 2:
            raise ValueError("At least 2 reference samples are required.")

        reference = X_ref.copy()
        sorted_reference = np.sort(reference, axis=0)
        skewness = self._compute_skewness(reference)
        self.X_ref_, self.sorted_X_ref_, self.skewness_ = reference, sorted_reference, skewness
        self.n_samples_, self.n_features_in_ = reference.shape
        return self

    @staticmethod
    def _as_2d_finite_array(X, name):
        try:
            X = np.asarray(X)
            if np.iscomplexobj(X) or (X.dtype.kind == "O" and any(np.iscomplexobj(value) for value in X.flat)):
                raise ValueError("Complex features are unsupported.")
            X = X.astype(np.float64, copy=False)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError(f"{name} must contain only real numeric values.") from exc
        if X.ndim != 2:
            raise ValueError(f"{name} must be a two-dimensional array.")
        if X.shape[0] == 0 or X.shape[1] == 0:
            raise ValueError(f"{name} must contain at least one row and feature.")
        if not np.isfinite(X).all():
            raise ValueError(f"{name} must contain only finite values.")
        return X

    @staticmethod
    def _compute_skewness(X_ref):
        """Compute the skewness coefficient defined in the paper, by column."""
        constant = X_ref.min(axis=0) == X_ref.max(axis=0)
        with np.errstate(over="ignore", under="ignore", invalid="ignore"):
            centered = X_ref - np.mean(X_ref, axis=0)
            third_moment, denominator = _skewness_moments(centered)
        unstable = ~constant & (
            ~np.isfinite(third_moment) | ~np.isfinite(denominator)
            | (denominator < np.finfo(denominator.dtype).tiny)
        )
        if unstable.any():
            # Skewness is invariant to positive scaling. Rescale only columns
            # whose raw moments overflow or underflow to preserve normal fits.
            columns = X_ref[:, unstable]
            exponents = np.frexp(np.abs(columns).max(axis=0))[1]
            scaled = np.ldexp(columns, -exponents)
            shifted = scaled - scaled[0]
            third_moment[unstable], denominator[unstable] = _skewness_moments(
                shifted - shifted.mean(axis=0)
            )
        return np.divide(
            third_moment,
            denominator,
            out=np.zeros(X_ref.shape[1], dtype=np.float64),
            where=~constant & (denominator > 0),
        )

    def _compute_tail_probabilities(self, X_query):
        """Return inclusive left/right empirical tail probabilities.

        A zero probability for a query outside the reference range is floored
        to 1 / n_reference during score calculation so that its score remains
        finite and saturates at the most extreme value supported by this
        empirical reference.
        """
        if not hasattr(self, "sorted_X_ref_"):
            raise RuntimeError("Call fit before decision_function.")
        X_query = self._as_2d_finite_array(X_query, "X_query")
        if X_query.shape[1] != self.n_features_in_:
            raise ValueError(
                "X_query must have the same number of features as X_ref."
            )

        left = np.empty(X_query.shape, dtype=np.float64)
        right = np.empty(X_query.shape, dtype=np.float64)
        n_reference = self.n_samples_

        for j in range(self.n_features_in_):
            reference = self.sorted_X_ref_[:, j]
            left[:, j] = np.searchsorted(
                reference, X_query[:, j], side="right"
            ) / n_reference
            right[:, j] = (
                n_reference
                - np.searchsorted(reference, X_query[:, j], side="left")
            ) / n_reference

        return left, right

    def _compute_scores(self, left, right):
        """Aggregate probabilities using the three paper score branches."""
        probability_floor = 1.0 / self.n_samples_
        left = np.clip(left, probability_floor, 1.0)
        right = np.clip(right, probability_floor, 1.0)

        score_left = -np.log(left).sum(axis=1)
        score_right = -np.log(right).sum(axis=1)
        selected_tails = np.where(self.skewness_[None, :] < 0, left, right)
        score_auto = -np.log(selected_tails).sum(axis=1)

        return np.maximum.reduce((score_left, score_right, score_auto))

    def decision_function(self, X_query):
        """Return one paper-formula anomaly score for each query row."""
        left, right = self._compute_tail_probabilities(X_query)
        return self._compute_scores(left, right)

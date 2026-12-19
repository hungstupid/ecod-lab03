"""Inclusive in-sample ECDFs and Algorithm 1 of Li et al."""

import numpy as np
from sklearn.utils.validation import check_array


def tails(X):
    X = check_array(X, dtype=float)
    n, d = X.shape
    left, right = np.empty_like(X), np.empty_like(X)
    skew = np.zeros(d)
    for j, values in enumerate(X.T):
        x = np.sort(values)
        # Include each complete tie block on both sides, including the row itself.
        left[:, j] = np.searchsorted(x, values, side="right") / n
        right[:, j] = (n - np.searchsorted(x, values)) / n
        if x[0] == x[-1]:
            continue
        # Power-of-two scaling avoids overflow, including opposite float extremes.
        # Pair opposite order statistics to cancel symmetric third moments.
        z = np.ldexp(x, -np.frexp(np.max(np.abs(x)))[1])
        z -= (z[0] + z[-1]) / 2
        z /= np.max(np.abs(z))
        z -= (z + z[::-1]).mean() / 2
        cubes = z * z * z
        skew[j] = ((cubes + cubes[::-1]).mean() / 2) / ((z * z).sum() / (n - 1)) ** 1.5
    return left, right, skew


class ECODPaper:
    """Max of three sums. The winning sum supplies the row explanation."""

    def fit(self, X):
        self.left_probabilities_, self.right_probabilities_, self.skewness_ = tails(X)
        self.n_samples_, self.n_features_in_ = self.left_probabilities_.shape
        L, R = -np.log(self.left_probabilities_), -np.log(self.right_probabilities_)
        auto = np.where(self.skewness_ < 0, L, R)
        totals = np.column_stack([a.sum(axis=1) for a in (L, R, auto)])
        self.winner_ = totals.argmax(axis=1)
        self.decision_scores_ = totals.max(axis=1)
        return self

    @property
    def contributions_(self):
        L, R = -np.log(self.left_probabilities_), -np.log(self.right_probabilities_)
        return np.choose(
            self.winner_[:, None], [L, R, np.where(self.skewness_ < 0, L, R)]
        )

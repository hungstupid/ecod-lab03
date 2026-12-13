"""Full SVD on the same standardized matrix as the marginal branch."""

import numpy as np
from sklearn.decomposition import PCA
from sklearn.utils.validation import check_array
from .ecod_background import ECODBackground


class ECODBackgroundPCA:
    """Pass standardized X. pca_only omits all original-branch work."""

    def __init__(self, pca_only=False):
        self.pca_only = pca_only

    def fit(self, X):
        X = check_array(X, dtype=float, ensure_min_samples=2)
        n, d = X.shape
        if np.all(X == X[0]):
            raise ValueError("PCA numerical rank is zero")
        # A canonical row order prevents SVD rounding from depending on input order.
        pca = self.pca_ = PCA(svd_solver="full").fit(X[np.lexsort(X.T)])
        s = pca.singular_values_
        self.rank_threshold_ = s[0] * max(n, d) * np.finfo(float).eps
        r = self.n_components_ = int((s > self.rank_threshold_).sum())
        if not r:
            raise ValueError("PCA numerical rank is zero")
        self.pca_scales_ = s[:r] / np.sqrt(n - 1)
        coords = (
            np.einsum("ij,kj->ik", X - pca.mean_, pca.components_[:r])
            / self.pca_scales_
        )
        # Round standardized coordinates only, preserving the group's tie convention.
        self.pca_model_ = ECODBackground().fit(np.round(coords, 12))
        self.pca_scores_ = self.pca_model_.decision_scores_
        if self.pca_only:
            self.decision_scores_ = self.pca_scores_ / r
        else:
            self.original_model_ = ECODBackground().fit(X)
            self.original_scores_ = self.original_model_.decision_scores_
            self.decision_scores_ = (
                0.5 * self.original_scores_ / d + 0.5 * self.pca_scores_ / r
            )
        return self

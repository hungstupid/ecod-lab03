"""Two fixed-train ECODBackground branches on original and PCA features."""

import numpy as np

from .ecod_background import ECODBackground
from .ecod_paper import ECODPaper


class ECODBackgroundPCA:
    """Combine feature-normalized ECODBackground scores with equal weights.

    Input must already be preprocessed using a transformer fitted on train.
    PCA, both background detectors, and their ECDF references are train-only.
    """

    def get_params(self, deep=True):
        return {}

    @property
    def params(self):
        return {"reference_mode": "train", "pca_solver": "full",
                "pca_round_decimals": 12, "original_weight": 0.5,
                "pca_weight": 0.5}

    def fit(self, X):
        from sklearn.decomposition import PCA

        X = ECODPaper._as_2d_finite_array(X, "X_train")
        if X.shape[0] < 2:
            raise ValueError("At least 2 training samples are required.")
        if np.all(X == X[0]):
            raise ValueError("PCA numerical rank is 0; train has no varying axis.")
        self.n_samples_, self.n_features_in_ = X.shape
        self.pca_ = PCA(svd_solver="full").fit(X)
        singular = self.pca_.singular_values_
        self.rank_threshold_ = float(singular[0] * max(X.shape) * np.finfo(X.dtype).eps)
        self.n_components_ = int(np.count_nonzero(singular > self.rank_threshold_))
        if self.n_components_ == 0:
            raise ValueError("PCA numerical rank is 0; train has no varying axis.")
        self.pca_scales_ = singular[:self.n_components_] / np.sqrt(X.shape[0] - 1)
        self.components_ = self.pca_.components_[:self.n_components_].copy()
        self.original_model_ = ECODBackground(reference_mode="train").fit(X)
        self.pca_model_ = ECODBackground(reference_mode="train").fit(self._project(X))
        self.backend_ = "numpy+sklearn"
        self.decision_scores_ = self.decision_function(X)
        return self

    def _project(self, X):
        # Keep the per-row summation order independent of batch size and layout.
        # Dividing by a small valid scale can amplify BLAS rounding enough to undo ties.
        centered = np.subtract(X, self.pca_.mean_, order="C")
        coordinates = np.einsum("ij,kj->ik", centered, self.components_, optimize=False)
        return np.round(coordinates / self.pca_scales_, decimals=12)

    def explain(self, X):
        """Return branch scores, standardized PCA coordinates and contributions."""
        if not hasattr(self, "pca_model_"):
            raise RuntimeError("Call fit before scoring or explaining queries.")
        X = ECODPaper._as_2d_finite_array(X, "X_query")
        if X.shape[1] != self.n_features_in_:
            raise ValueError("X_query must have the same number of features as train.")
        coordinates = self._project(X)
        original = self.original_model_.explain(X)
        pca = self.pca_model_.explain(coordinates)
        original_normalized = original["scores"] / self.n_features_in_
        pca_normalized = pca["scores"] / self.n_components_
        return {
            "original_scores": original["scores"],
            "pca_scores": pca["scores"],
            "original_normalized": original_normalized,
            "pca_normalized": pca_normalized,
            "original_contributions": original["contributions"],
            "pca_contributions": pca["contributions"],
            "pca_coordinates": coordinates,
            "pca_left_probabilities": pca["left_probabilities"],
            "pca_right_probabilities": pca["right_probabilities"],
            "scores": 0.5 * original_normalized + 0.5 * pca_normalized,
        }

    def decision_function(self, X):
        return self.explain(X)["scores"]

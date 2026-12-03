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
        n_samples, n_features = X.shape
        try:
            with np.errstate(over="raise", invalid="raise", divide="raise"):
                pca = PCA(svd_solver="full").fit(X)
        except FloatingPointError as exc:
            raise ValueError("PCA fit exceeds float64 range; scale training features.") from exc
        singular = pca.singular_values_
        threshold = float(singular[0] * max(X.shape) * np.finfo(X.dtype).eps)
        rank = int(np.count_nonzero(singular > threshold))
        if rank == 0:
            raise ValueError("PCA numerical rank is 0; train has no varying axis.")
        scales = singular[:rank] / np.sqrt(n_samples - 1)
        components = pca.components_[:rank].copy()
        projected = self._project(X, pca.mean_, components, scales)
        original_model = ECODBackground(reference_mode="train").fit(X)
        pca_model = ECODBackground(reference_mode="train").fit(projected)
        self.n_samples_, self.n_features_in_ = n_samples, n_features
        self.pca_, self.rank_threshold_, self.n_components_ = pca, threshold, rank
        self.pca_scales_, self.components_ = scales, components
        self.original_model_, self.pca_model_ = original_model, pca_model
        self.backend_ = "numpy+sklearn"
        self.decision_scores_ = (
            0.5 * (original_model.decision_scores_ / n_features)
            + 0.5 * (pca_model.decision_scores_ / rank)
        )
        return self

    @staticmethod
    def _project(X, mean, components, scales):
        # Keep the per-row summation order independent of batch size and layout.
        # Dividing by a small valid scale can amplify BLAS rounding enough to undo ties.
        try:
            with np.errstate(over="raise", invalid="raise", divide="raise"):
                centered = np.subtract(X, mean, order="C")
                coordinates = np.einsum("ij,kj->ik", centered, components, optimize=False) / scales
        except FloatingPointError as exc:
            raise ValueError("PCA projection exceeds float64 range.") from exc
        if not np.isfinite(coordinates).all():
            raise ValueError("PCA projection exceeds float64 range.")
        # At this magnitude 12 decimals have no effect, but np.round scales
        # by 1e12 internally and could overflow an otherwise finite coordinate.
        safe_to_round = np.abs(coordinates) < np.finfo(coordinates.dtype).max / 2e12
        coordinates[safe_to_round] = np.round(coordinates[safe_to_round], decimals=12)
        return coordinates

    def explain(self, X):
        """Return branch scores, standardized PCA coordinates and contributions."""
        if not hasattr(self, "pca_model_"):
            raise RuntimeError("Call fit before scoring or explaining queries.")
        X = ECODPaper._as_2d_finite_array(X, "X_query")
        if X.shape[1] != self.n_features_in_:
            raise ValueError("X_query must have the same number of features as train.")
        coordinates = self._project(X, self.pca_.mean_, self.components_, self.pca_scales_)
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

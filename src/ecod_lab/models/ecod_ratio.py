"""A-only ratio control for issue #12, reusing Khiêm's frozen pipeline.

Only the weight formula differs from ECODBackground. No evaluation labels.
"""

import numpy as np

from .ecod_background import ECODBackground


class ECODRatio(ECODBackground):
    """w_L=(mean_A(L)+eps)/(mean_A(L)+mean_A(R)+2*eps)."""

    def fit(self, X):
        super().fit(X)
        if not self.weight_fallback_:
            left = self.mean_left_A_ + self._EPSILON
            right = self.mean_right_A_ + self._EPSILON
            self.weights_left_ = left / (left + right)
            self.weights_right_ = 1 - self.weights_left_
        fl, fr = self._smoothed_tails(self.X_ref_, self.sorted_X_ref_)
        self.decision_scores_ = (-np.log(fl) * self.weights_left_
                                 - np.log(fr) * self.weights_right_).sum(axis=1)
        return self


class ECODNeutral(ECODBackground):
    """Minimal smoothing/seed-pipeline control: same pipeline, weights 1/2."""

    def fit(self, X):
        super().fit(X)
        self.weights_left_ = np.full(self.n_features_in_, 0.5)
        self.weights_right_ = 1 - self.weights_left_
        fl, fr = self._smoothed_tails(self.X_ref_, self.sorted_X_ref_)
        self.decision_scores_ = (-0.5 * np.log(fl) - 0.5 * np.log(fr)).sum(axis=1)
        return self

import math
import unittest

import numpy as np

from ecod_lab.models.ecod_background import ECODBackground
from ecod_lab.models.ecod_ratio import ECODRatio, ECODNeutral


class MatchedControlTests(unittest.TestCase):
    def test_a_only_weights_from_independent_counts_and_same_seed_groups(self):
        X = np.array([[0, 3], [100, -80], [-3, -2], [2, -4], [-1, 1],
                      [80, -100], [4, -1], [-2, 0], [1, 2], [2, -3]], dtype=float)
        ratio, background = ECODRatio().fit(X), ECODBackground().fit(X)
        # The independently reviewed hand example selects rows 1 and 5 (0-based).
        np.testing.assert_array_equal(np.flatnonzero(ratio.suspect_mask_), [1, 5])
        np.testing.assert_array_equal(ratio.suspect_mask_, background.suspect_mask_)
        np.testing.assert_array_equal(ratio.seed_scores_, background.seed_scores_)
        for j in range(2):
            means = []
            for direction in ("left", "right"):
                scores = []
                for i in (1, 5):
                    count = sum(value <= X[i, j] if direction == "left" else value >= X[i, j]
                                for value in X[:, j])
                    scores.append(-math.log((count + 1) / 11))
                means.append(sum(scores) / 2)
            expected = (means[0] + 1e-12) / (sum(means) + 2e-12)
            self.assertAlmostEqual(ratio.weights_left_[j], expected, places=12)
            self.assertAlmostEqual(ratio.weights_right_[j], 1 - expected, places=12)
        self.assertFalse(np.allclose(ratio.weights_left_, background.weights_left_))
        before = ratio.weights_left_.copy()
        query = np.array([[1000, -1000]])
        expected = before[0] * 0 + (1-before[0])*math.log(11) + before[1]*math.log(11)
        self.assertAlmostEqual(ratio.decision_function(query)[0], expected, places=12)
        np.testing.assert_array_equal(before, ratio.weights_left_)

    def test_fallback_and_neutral_control_keep_same_scoring_pipeline(self):
        X = np.array([[0], [1], [2]])
        for cls in (ECODRatio, ECODBackground, ECODNeutral):
            model = cls().fit(X)
            np.testing.assert_array_equal(model.weights_left_, [0.5])
            np.testing.assert_allclose(model.decision_function([[100]]), [0.5*math.log(4)])


if __name__ == "__main__":
    unittest.main()

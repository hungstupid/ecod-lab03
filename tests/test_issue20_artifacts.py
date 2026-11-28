import unittest

import numpy as np

from experiments.issue20_benchmark import validate_components, validate_raw


class Issue20ArtifactTests(unittest.TestCase):
    def test_component_and_row_id_checks(self):
        ids, y = np.array([57, 31]), np.array([1, 0])
        query = np.array([[1., 2.], [2., 3.]])
        raw = {
            "row_indices": ids, "y_true": y, "X_validation": query,
            "d": np.array(2), "r": np.array(1),
            "original_scores": np.array([4., 2.]), "pca_scores": np.array([3., 2.]),
            "original_normalized_scores": np.array([2., 1.]),
            "pca_normalized_scores": np.array([3., 2.]),
            "scores": np.array([2.5, 1.5]), "raw_scores": np.array([2.5, 1.5]),
        }

        self.assertEqual(validate_raw(raw, ids, y, query), {"ap": 1., "roc_auc": 1.})
        validate_components(raw, 2, 2, 1)
        with self.assertRaises(AssertionError):
            validate_raw(raw, ids[::-1], y, query)
        with self.assertRaises(AssertionError):
            validate_components({**raw, "scores": np.array([2.4, 1.5])}, 2, 2, 1)


if __name__ == "__main__":
    unittest.main()

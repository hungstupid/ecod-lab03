import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))

from issue19_pca_simulation import (  # noqa: E402
    make_scenario_data,
    permute_second_column,
)


class Issue19PCASimulationTests(unittest.TestCase):
    def test_permutation_preserves_both_marginals_and_first_column(self):
        rng = np.random.default_rng(1901)
        X = rng.normal(size=(200, 2))
        permuted = permute_second_column(X, np.random.default_rng(1902))

        np.testing.assert_array_equal(permuted[:, 0], X[:, 0])
        np.testing.assert_array_equal(
            np.sort(permuted[:, 1]), np.sort(X[:, 1])
        )
        self.assertFalse(np.array_equal(permuted[:, 1], X[:, 1]))

    def test_dependence_break_scenario_has_binary_labels_and_expected_size(self):
        X, y = make_scenario_data(
            np.random.default_rng(1903),
            "dependence_break",
            n_normal=300,
            n_anomaly=100,
            rho=0.95,
            shift=5.0,
        )
        self.assertEqual(X.shape, (400, 2))
        self.assertEqual(y.shape, (400,))
        self.assertEqual(int(np.sum(y == 0)), 300)
        self.assertEqual(int(np.sum(y == 1)), 100)
        self.assertTrue(np.isfinite(X).all())

    def test_one_column_shift_scenario_has_expected_size_and_labels(self):
        rng = np.random.default_rng(1904)
        n_normal, n_anomaly, shift = 300, 100, 5.0
        X, y = make_scenario_data(
            rng, "one_column_shift", n_normal, n_anomaly, 0.95, shift
        )
        self.assertEqual(X.shape, (n_normal + n_anomaly, 2))
        self.assertEqual(int(np.sum(y == 1)), n_anomaly)
        self.assertTrue(np.isfinite(X).all())

    def test_same_seed_reproduces_exact_arrays(self):
        args = ("dependence_break", 300, 100, 0.95, 5.0)
        X1, y1 = make_scenario_data(np.random.default_rng(1905), *args)
        X2, y2 = make_scenario_data(np.random.default_rng(1905), *args)
        np.testing.assert_array_equal(X1, X2)
        np.testing.assert_array_equal(y1, y2)


if __name__ == "__main__":
    unittest.main()

import math
import unittest

import numpy as np

from ecod_lab.models import ECODBackground, ECODPaper


class ECODPaperTests(unittest.TestCase):
    def test_nonzero_constant_has_exactly_zero_skewness(self):
        train = np.full((3, 1), 0.1)
        for factory in (ECODPaper, ECODBackground):
            model = factory().fit(train)
            np.testing.assert_array_equal(model.skewness_, [0.0])
            np.testing.assert_array_equal(model.decision_function(train), [0.0] * 3)

    def test_skewness_and_scores_survive_extreme_scale(self):
        train = np.array([[-1., 2.], [1., -1.], [1., -1.], [0.5, -1.]])
        query = np.array([[-0.75, 1.5], [1.25, -0.5]])
        for factory in (ECODPaper, ECODBackground):
            reference = factory().fit(train)
            for factor in (1e180, 1e-180):
                with self.subTest(factory=factory, factor=factor):
                    model = factory().fit(train * factor)
                    np.testing.assert_allclose(model.skewness_, reference.skewness_, atol=1e-14, rtol=0)
                    np.testing.assert_array_equal(model.decision_function(query * factor),
                                                  reference.decision_function(query))

    def test_complex_arrays_fail_without_discarding_the_imaginary_part(self):
        for factory in (ECODPaper, ECODBackground):
            fitted = factory().fit([[0], [1]])
            for dtype in (complex, object):
                X = np.array([[np.complex128(0 + 1j)], [np.complex128(1 + 1j)]], dtype=dtype)
                with self.subTest(factory=factory, dtype=dtype), self.assertRaisesRegex(ValueError, "real numeric"):
                    factory().fit(X)
                with self.assertRaisesRegex(ValueError, "real numeric"):
                    fitted.decision_function(X)

    def test_hand_example_uses_per_dimension_skew_and_max_of_total_scores(self):
        X = np.array([
            [0, -100],
            [1, 0],
            [2, 1],
            [3, 2],
            [4, 3],
            [5, 4],
            [6, 5],
            [100, 6],
        ], dtype=float)

        scores = ECODPaper().fit(X).decision_function(X)

        self.assertAlmostEqual(scores[-1], 2 * math.log(8), places=12)

    def test_auto_tail_follows_skew_sign_for_opposite_extreme_query(self):
        X = np.array([
            [0, -100],
            [1, 0],
            [2, 1],
            [3, 2],
            [4, 3],
            [5, 4],
            [6, 5],
            [100, 6],
        ], dtype=float)
        model = ECODPaper().fit(X)
        left, right = model._compute_tail_probabilities([[100, -100]])

        self.assertAlmostEqual(-np.log(left).sum(), math.log(8), places=12)
        self.assertAlmostEqual(-np.log(right).sum(), math.log(8), places=12)
        selected = np.where(model.skewness_[None, :] < 0, left, right)
        self.assertAlmostEqual(-np.log(selected).sum(), 2 * math.log(8), places=12)
        self.assertAlmostEqual(
            model.decision_function([[100, -100]])[0],
            2 * math.log(8),
            places=12,
        )

    def test_inclusive_tails_handle_duplicate_values(self):
        X = np.array([[0, 1], [0, 1], [1, 0], [1, 0]], dtype=float)

        score = ECODPaper().fit(X).decision_function([[0, 1]])[0]

        self.assertAlmostEqual(score, math.log(2), places=12)

    def test_constant_columns_and_zero_skew_have_finite_zero_scores(self):
        X = np.zeros((4, 2))

        scores = ECODPaper().fit(X).decision_function(X)

        np.testing.assert_array_equal(scores, np.zeros(4))

    def test_queries_outside_reference_range_receive_finite_clipped_scores(self):
        X = np.array([[1], [2], [3], [4]], dtype=float)

        scores = ECODPaper().fit(X).decision_function([[-100], [100]])

        np.testing.assert_allclose(scores, [math.log(4), math.log(4)])

    def test_batch_reproduction_and_fixed_train_reference_are_distinct_protocols(self):
        X_train = np.array([[0], [1], [2], [3], [4]], dtype=float)
        X_batch = np.concatenate((X_train, [[100]]), axis=0)

        fixed_score = ECODPaper().fit(X_train).decision_function([[100]])[0]
        batch_score = ECODPaper().fit(X_batch).decision_function(X_batch)[-1]

        self.assertAlmostEqual(fixed_score, math.log(5), places=12)
        self.assertAlmostEqual(batch_score, math.log(6), places=12)
        self.assertNotAlmostEqual(fixed_score, batch_score, places=12)

    def test_fit_requires_at_least_two_rows_and_two_dimensional_input(self):
        with self.assertRaises(ValueError):
            ECODPaper().fit([[1]])
        with self.assertRaises(ValueError):
            ECODPaper().fit([1, 2, 3])

    def test_query_rejects_wrong_feature_count_and_non_finite_values(self):
        model = ECODPaper().fit([[1], [2], [3]])

        with self.assertRaises(ValueError):
            model.decision_function([[1, 2]])
        with self.assertRaises(ValueError):
            model.decision_function([[float("nan")]])


if __name__ == "__main__":
    unittest.main()

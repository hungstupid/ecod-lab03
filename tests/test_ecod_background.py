"""Hand-checked contracts for the background-adjusted ECOD variant."""

import math
import unittest

import numpy as np

import ecod_lab.models as models

try:
    from sklearn.base import clone
except ImportError:  # scikit-learn is optional for the ECOD models.
    clone = None


HAND_X = np.array([
    [0, 3],
    [100, -80],
    [-3, -2],
    [2, -4],
    [-1, 1],
    [80, -100],
    [4, -1],
    [-2, 0],
    [1, 2],
    [2, -3],
], dtype=float)

HAND_SEED = np.array([
    2.4932054526026954, 3.004031076368686, 2.310883895808741,
    1.6177367152487956, 2.0232018233569597, 3.004031076368686,
    1.6177367152487956, 2.087740344494531, 1.9054187877005764,
    1.3945931639345859,
])

HAND_SCORES = np.array([
    0.35511162568131416, 2.9555806917985237, 0.6315354539403552,
    1.599245421156267, 0.4284317882118918, 2.955311071784646,
    1.4528754618214728, 0.4415272302322442, 0.5702630422214922,
    1.3818882421636536,
])


class ECODBackgroundTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(
            hasattr(models, "ECODBackground"),
            "ECODBackground must be implemented and exported from ecod_lab.models.",
        )
        self.model_class = models.ECODBackground

    def test_default_protocol_and_fixed_parameters_are_reported(self):
        model = self.model_class()
        self.assertEqual(model.get_params(), {"reference_mode": "train"})
        self.assertEqual(model.get_params(deep=True), {"reference_mode": "train"})
        self.assertEqual(model.params["reference_mode"], "train")
        self.assertEqual(model.params["quantile"], 0.9)
        self.assertEqual(model.params["epsilon"], 1e-12)
        alternate = self.model_class(reference_mode="train_query")
        self.assertEqual(alternate.get_params(), {"reference_mode": "train_query"})

    @unittest.skipIf(clone is None, "scikit-learn is optional")
    def test_sklearn_clone_preserves_reference_mode(self):
        model = clone(self.model_class(reference_mode="train_query"))
        self.assertIsInstance(model, self.model_class)
        self.assertEqual(model.get_params(), {"reference_mode": "train_query"})
        self.assertFalse(hasattr(model, "weights_left_"))

    def test_hand_fixture_seed_uses_feature_tails_and_includes_quantile_ties(self):
        model = self.model_class()
        self.assertIs(model.fit(HAND_X), model)
        np.testing.assert_allclose(model.seed_scores_, HAND_SEED, atol=1e-12)
        self.assertAlmostEqual(model.seed_threshold_, 3.004031076368686, places=12)
        np.testing.assert_array_equal(np.flatnonzero(model.suspect_mask_), [1, 5])
        np.testing.assert_array_equal(
            np.flatnonzero(model.background_mask_), [0, 2, 3, 4, 6, 7, 8, 9]
        )
        self.assertFalse(model.weight_fallback_)

    def test_hand_fixture_exposes_group_means_alphas_and_normalized_weights(self):
        model = self.model_class().fit(HAND_X)
        expected = {
            "mean_left_A_": [0.04765508990216247, 1.502015538184343],
            "mean_right_A_": [1.502015538184343, 0.04765508990216247],
            "mean_left_N_": [0.7809754137101216, 0.4340767257176417],
            "mean_right_N_": [0.41128653111839736, 0.7976668377881868],
            "alpha_left_": [0.06101996178946271, 3.4602535662299343],
            "alpha_right_": [3.6519930134772753, 0.059743100308950164],
            "weights_left_": [0.016434082562040896, 0.9830275122482732],
            "weights_right_": [0.9835659174379591, 0.016972487751726773],
        }
        for attribute, values in expected.items():
            with self.subTest(attribute=attribute):
                np.testing.assert_allclose(getattr(model, attribute), values, atol=1e-12)

    def test_hand_fixture_training_scores_are_fixed_train_in_both_modes(self):
        for mode in ("train", "train_query"):
            with self.subTest(mode=mode):
                model = self.model_class(reference_mode=mode).fit(HAND_X)
                np.testing.assert_allclose(model.decision_scores_, HAND_SCORES, atol=1e-12)
                if mode == "train":
                    scores = model.decision_function(HAND_X)
                    self.assertEqual(scores.shape, (10,))
                    np.testing.assert_allclose(scores, HAND_SCORES, atol=1e-12)

    def test_explanation_uses_inclusive_smoothed_tails_for_duplicate_values(self):
        model = self.model_class().fit(HAND_X)
        explanation = model.explain([[2, -4]])
        self.assertEqual(set(explanation), {
            "left_probabilities", "right_probabilities", "left_scores", "right_scores",
            "contributions", "scores", "reference_size", "reference_mode",
        })
        np.testing.assert_allclose(explanation["left_probabilities"], [[8 / 11, 4 / 11]])
        np.testing.assert_allclose(explanation["right_probabilities"], [[6 / 11, 9 / 11]])
        np.testing.assert_allclose(
            explanation["left_scores"], [[math.log(11 / 8), math.log(11 / 4)]]
        )
        np.testing.assert_allclose(
            explanation["right_scores"], [[math.log(11 / 6), math.log(11 / 9)]]
        )
        np.testing.assert_allclose(
            explanation["contributions"], [[0.6014080126400239, 0.997837408516243]]
        )
        np.testing.assert_allclose(explanation["scores"], [1.599245421156267])
        for key in ("left_probabilities", "right_probabilities", "left_scores",
                    "right_scores", "contributions"):
            self.assertEqual(explanation[key].shape, (1, 2))
        self.assertEqual(explanation["scores"].shape, (1,))
        self.assertEqual(explanation["reference_size"], 10)
        self.assertEqual(explanation["reference_mode"], "train")

    def test_zero_skew_nonconstant_seed_adds_both_tail_scores(self):
        model = self.model_class().fit([[0], [1], [2], [3]])
        np.testing.assert_allclose(model.seed_scores_, [
            math.log(5 / 2), math.log(25 / 12),
            math.log(25 / 12), math.log(5 / 2),
        ])
        self.assertAlmostEqual(model.seed_threshold_, math.log(5 / 2), places=12)
        np.testing.assert_array_equal(model.suspect_mask_, [True, False, False, True])
        self.assertTrue(model.weight_fallback_)  # A has two rows, but N has only two.
        np.testing.assert_array_equal(model.weights_left_, [0.5])
        np.testing.assert_array_equal(model.weights_right_, [0.5])

    def test_near_zero_nonzero_skew_still_uses_larger_tail_for_seed(self):
        model = self.model_class().fit([[-3], [-1], [1], [3.00000001]])
        self.assertGreater(model.skewness_[0], 0)
        self.assertLess(abs(model.skewness_[0]), 1e-8)
        # At z=-1, L=-log(3/5) is larger than R=-log(4/5).
        self.assertAlmostEqual(model.seed_scores_[1], math.log(5 / 3), places=12)

    def test_one_suspect_uses_neutral_weight_fallback(self):
        model = self.model_class().fit([[0], [1], [2], [3], [100], [100]])
        self.assertAlmostEqual(
            model.seed_threshold_, 0.5 * (math.log(7 / 3) + math.log(7 / 2)),
            places=12,
        )
        np.testing.assert_array_equal(np.flatnonzero(model.suspect_mask_), [0])
        self.assertTrue(model.weight_fallback_)
        np.testing.assert_array_equal(model.weights_left_, [0.5])
        np.testing.assert_array_equal(model.weights_right_, [0.5])

    def test_constant_data_has_zero_scores_and_an_empty_background(self):
        model = self.model_class().fit(np.zeros((4, 2)))
        np.testing.assert_array_equal(model.seed_scores_, np.zeros(4))
        np.testing.assert_array_equal(model.decision_scores_, np.zeros(4))
        np.testing.assert_array_equal(model.decision_function(np.zeros((2, 2))), np.zeros(2))
        np.testing.assert_array_equal(model.suspect_mask_, np.ones(4, dtype=bool))
        np.testing.assert_array_equal(model.background_mask_, np.zeros(4, dtype=bool))
        np.testing.assert_array_equal(model.mean_left_A_, [0, 0])
        np.testing.assert_array_equal(model.mean_right_A_, [0, 0])
        for attribute in ("mean_left_N_", "mean_right_N_", "alpha_left_", "alpha_right_"):
            self.assertIsNone(getattr(model, attribute))
        self.assertTrue(model.weight_fallback_)
        np.testing.assert_array_equal(model.weights_left_, [0.5, 0.5])
        np.testing.assert_array_equal(model.weights_right_, [0.5, 0.5])

    def test_nonzero_constant_feature_stays_neutral_when_other_features_learn_weights(self):
        X = np.column_stack((HAND_X, np.full(10, 7.0)))
        model = self.model_class().fit(X)
        self.assertFalse(model.weight_fallback_)
        self.assertEqual(model.skewness_[-1], 0.0)
        self.assertEqual(model.weights_left_[-1], 0.5)
        self.assertEqual(model.weights_right_[-1], 0.5)
        np.testing.assert_allclose(model.decision_scores_, HAND_SCORES, atol=1e-12)

    def test_minimum_valid_group_sizes_do_not_trigger_fallback(self):
        model = self.model_class().fit([[0], [1], [2], [3], [100]])
        np.testing.assert_array_equal(np.flatnonzero(model.suspect_mask_), [0, 4])
        self.assertEqual(model.group_counts_, {"A": 2, "N": 3})
        self.assertFalse(model.weight_fallback_)

    def test_fixed_reference_is_invariant_to_query_batch_and_saturates_finitely(self):
        model = self.model_class().fit(HAND_X)
        query = np.array([[2, -4], [1000, -1000], [1e9, -1e9]])
        together = model.decision_function(query)
        individually = np.array([model.decision_function([row])[0] for row in query])
        np.testing.assert_allclose(together, individually, atol=1e-12)
        self.assertTrue(np.isfinite(together).all())
        self.assertAlmostEqual(together[1], together[2], places=12)
        explanation = model.explain(query[1:])
        np.testing.assert_allclose(explanation["left_probabilities"], [[1, 1 / 11]] * 2)
        np.testing.assert_allclose(explanation["right_probabilities"], [[1 / 11, 1]] * 2)

    def test_train_query_reference_includes_every_query_and_can_change_its_score(self):
        train = [[0], [1], [2], [3]]
        fixed = self.model_class().fit(train)
        combined = self.model_class(reference_mode="train_query").fit(train)
        self.assertAlmostEqual(fixed.decision_function([[10]])[0], 0.5 * math.log(5), places=12)
        self.assertAlmostEqual(combined.decision_function([[10]])[0], 0.5 * math.log(3), places=12)
        explanation = combined.explain([[10], [-100]])
        self.assertEqual(explanation["reference_size"], 6)
        self.assertEqual(explanation["reference_mode"], "train_query")
        np.testing.assert_allclose(explanation["left_probabilities"], [[1], [2 / 7]])
        np.testing.assert_allclose(explanation["right_probabilities"], [[2 / 7], [1]])
        np.testing.assert_allclose(explanation["scores"], [0.5 * math.log(7 / 2)] * 2)

    def test_train_query_keeps_non_neutral_weights_learned_from_train(self):
        fixed = self.model_class(reference_mode="train").fit(HAND_X)
        combined = self.model_class(reference_mode="train_query").fit(HAND_X)
        query = np.array([[1000, -1000], [2, -3]], dtype=float)
        original = {
            name: getattr(combined, name).copy()
            for name in (
                "weights_left_", "weights_right_", "skewness_",
                "suspect_mask_", "background_mask_", "decision_scores_",
            )
        }

        np.testing.assert_allclose(combined.weights_left_, [
            0.016434082562040896, 0.9830275122482732,
        ], atol=1e-12)
        self.assertFalse(np.allclose(combined.weights_left_, [0.5, 0.5]))
        details = combined.explain(query)
        self.assertEqual(details["reference_size"], 12)
        np.testing.assert_allclose(details["left_probabilities"], [
            [1, 2 / 13], [9 / 13, 7 / 13],
        ])
        np.testing.assert_allclose(details["right_probabilities"], [
            [2 / 13, 1], [8 / 13, 9 / 13],
        ])
        np.testing.assert_allclose(details["scores"], [
            3.6810738627670565, 1.0983459369997095,
        ], atol=1e-12)
        self.assertFalse(np.allclose(
            details["scores"], fixed.decision_function(query), atol=1e-12,
        ))
        for name, value in original.items():
            with self.subTest(attribute=name):
                np.testing.assert_array_equal(getattr(combined, name), value)

    def test_train_query_same_training_query_is_concatenated_without_relearning(self):
        train = np.array([[0], [1], [2], [3]], dtype=float)
        model = self.model_class(reference_mode="train_query").fit(train)
        learned = {name: getattr(model, name).copy() for name in (
            "weights_left_", "weights_right_", "seed_scores_", "suspect_mask_",
            "background_mask_", "decision_scores_",
        )}
        explanation = model.explain(train)
        self.assertEqual(explanation["reference_size"], 8)
        self.assertAlmostEqual(explanation["scores"][0], 0.5 * math.log(3), places=12)
        model.decision_function([[10], [-100]])
        self.assertAlmostEqual(model.decision_function([[10]])[0], 0.5 * math.log(3), places=12)
        for attribute, value in learned.items():
            with self.subTest(attribute=attribute):
                np.testing.assert_array_equal(getattr(model, attribute), value)
        np.testing.assert_allclose(model.decision_scores_, [
            0.5 * math.log(5 / 2), 0.5 * math.log(25 / 12),
            0.5 * math.log(25 / 12), 0.5 * math.log(5 / 2),
        ])

    def test_invalid_reference_modes_are_rejected(self):
        for mode in (None, "", "batch", 0):
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                self.model_class(reference_mode=mode)

    def test_fit_rejects_invalid_arrays_and_requires_two_rows(self):
        invalid = [
            [1, 2], [], [[1]], np.empty((0, 1)), np.empty((2, 0)),
            [[[1]], [[2]]], [["x"], ["y"]], [[1], [float("nan")]],
            [[1], [float("inf")]],
        ]
        for X in invalid:
            with self.subTest(X=repr(X)), self.assertRaises(ValueError):
                self.model_class().fit(X)

    def test_scoring_requires_fit_and_valid_matching_feature_arrays(self):
        for method in ("decision_function", "explain"):
            with self.subTest(method=method), self.assertRaises(RuntimeError):
                getattr(self.model_class(), method)([[1]])
        model = self.model_class().fit([[0], [1], [2]])
        invalid = [
            [1, 2], [], np.empty((0, 1)), np.empty((1, 0)), [[1, 2]],
            [["x"]], [[float("nan")]], [[float("inf")]],
        ]
        for method in ("decision_function", "explain"):
            for X in invalid:
                with self.subTest(method=method, X=repr(X)), self.assertRaises(ValueError):
                    getattr(model, method)(X)


if __name__ == "__main__":
    unittest.main()

import unittest
from pathlib import Path
import sys
import tempfile

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal

from ecod_lab.data.preprocessing import make_preprocessor
from ecod_lab.models.ecod_background import ECODBackground
from ecod_lab.models.ecod_background_pca import ECODBackgroundPCA


class ECODBackgroundPCATests(unittest.TestCase):
    def test_large_finite_coordinates_survive_rounding_and_saturate(self):
        model = ECODBackgroundPCA().fit([[-1], [0], [1]])
        details = model.explain([[1e300]])
        assert_allclose(np.abs(details["pca_coordinates"]), [[1e300]])
        assert_array_equal(details["scores"], model.decision_function([[10]]))
        assert_array_equal(model.decision_scores_, model.decision_function([[-1], [0], [1]]))
        with self.assertRaisesRegex(ValueError, "real numeric"):
            model.explain(np.array([[1 + 2j]]))

    def test_failed_refit_does_not_mix_old_and_new_state(self):
        model = ECODBackgroundPCA().fit([[-1], [0], [1]])
        before = model.decision_function([[10]])
        with self.assertRaisesRegex(ValueError, "exceeds float64 range"):
            model.fit([[-1e180, 0], [1e180, 1]])
        self.assertEqual(model.n_features_in_, 1)
        assert_array_equal(model.decision_function([[10]]), before)
        model.fit([[0, 1], [1, 0], [2, 1]])
        self.assertEqual(model.n_features_in_, 2)
        assert_array_equal(model.decision_scores_, model.decision_function([[0, 1], [1, 0], [2, 1]]))

    def setUp(self):
        self.train = np.array([
            [-3.4, -3], [1.2, 1.1], [-1.7, -2.1], [4.2, 3.8],
            [0.1, -0.3], [2.5, 2.2], [-4.8, -4], [0.8, 0.5],
            [3.3, 2.7], [2, -2], [2, -2], [0.5, 0.45],
        ], dtype=float)
        self.query = np.array([[2, -2], [1.5, 1.6], [8, -7]], dtype=float)

    def test_two_independent_backgrounds_and_combination(self):
        model = ECODBackgroundPCA().fit(self.train)
        details = model.explain(self.query)
        original = ECODBackground(reference_mode="train").fit(self.train)
        pca_train = np.round(model.pca_.transform(self.train)[:, :model.n_components_]
                             / model.pca_scales_, 12)
        pca_query = np.round(model.pca_.transform(self.query)[:, :model.n_components_]
                             / model.pca_scales_, 12)
        projected = ECODBackground(reference_mode="train").fit(pca_train)
        self.assertFalse(original.weight_fallback_)
        self.assertFalse(projected.weight_fallback_)
        self.assertGreater(np.max(np.abs(original.weights_left_ - 0.5)), 1e-4)
        self.assertGreater(np.max(np.abs(projected.weights_left_ - 0.5)), 1e-4)
        assert_allclose(details["original_scores"], original.decision_function(self.query))
        assert_allclose(details["pca_scores"], projected.decision_function(pca_query))
        expected = 0.5 * details["original_scores"] / 2 + 0.5 * details["pca_scores"] / model.n_components_
        assert_allclose(details["scores"], expected)
        assert_allclose(model.decision_function(self.query), expected)
        assert_allclose(details["pca_contributions"].sum(axis=1), details["pca_scores"])

    def test_batch_consistency_ties_and_fixed_train(self):
        model = ECODBackgroundPCA().fit(self.train)
        before_components = model.pca_.components_.copy()
        before_weights = model.pca_model_.weights_left_.copy()
        query = np.vstack([self.query, self.query[0]])
        batch = model.decision_function(query)
        alone = np.array([model.decision_function(row[None, :])[0] for row in query])
        assert_allclose(batch, alone, rtol=0, atol=1e-12)
        self.assertEqual(batch[0], batch[-1])
        assert_array_equal(before_components, model.pca_.components_)
        assert_array_equal(before_weights, model.pca_model_.weights_left_)
        self.assertEqual(model.pca_model_.reference_mode_, "train")
        self.assertEqual(model.original_model_.reference_mode_, "train")

    def test_low_variance_axis_is_batch_consistent(self):
        rng = np.random.default_rng(0)
        train = rng.normal(size=(47, 12))
        train[:, -1] = (train[:, :-1] @ rng.normal(size=11)
                       + 1e-9 * rng.normal(size=len(train)))
        train = (train - train.mean(axis=0)) / train.std(axis=0)
        model = ECODBackgroundPCA().fit(train)
        self.assertEqual(model.n_components_, 12)
        self.assertLess(model.pca_scales_[-1], 1e-9)

        # Exact training queries expose ties if projection depends on batch shape.
        query = np.vstack((train, train[:10]))
        alone = np.concatenate([model.decision_function(row[None, :]) for row in query])
        for batch in (query, np.asfortranarray(query)):
            assert_array_equal(model.decision_function(batch), alone)

    def test_rank_deficiency_constant_duplicate_and_low_nonzero_axis(self):
        X = np.column_stack((self.train[:, 0], self.train[:, 0], np.full(len(self.train), 7)))
        model = ECODBackgroundPCA().fit(X)
        self.assertEqual(model.n_components_, 1)
        self.assertEqual(model.n_features_in_, 3)
        self.assertTrue(np.isfinite(model.decision_function(X)).all())
        x = np.arange(12, dtype=float)
        near = np.column_stack((x, x + np.array([0, 1, -1] * 4) * 1e-8))
        self.assertEqual(ECODBackgroundPCA().fit(near).n_components_, 2)

    def test_constant_input_has_clear_rank_zero_error(self):
        with self.assertRaisesRegex(ValueError, "hạng.*0|rank.*0"):
            ECODBackgroundPCA().fit(np.ones((8, 2)))

    def test_numerical_rank_and_projected_coordinates_follow_pilot(self):
        model = ECODBackgroundPCA().fit(self.train)
        s = model.pca_.singular_values_
        threshold = s[0] * max(self.train.shape) * np.finfo(float).eps
        self.assertEqual(model.n_components_, int(np.sum(s > threshold)))
        assert_allclose(model.pca_scales_, s[:model.n_components_] / np.sqrt(len(self.train) - 1))
        details = model.explain(self.query)
        expected = np.round(model.pca_.transform(self.query)[:, :model.n_components_] / model.pca_scales_, 12)
        assert_array_equal(details["pca_coordinates"], expected)

    def test_preprocessor_is_fit_on_train_and_reused(self):
        raw_train = np.column_stack((self.train, np.ones(len(self.train)) * 7))
        raw_query = np.column_stack((self.query, np.array([8, 9, 10])))
        preprocessor = make_preprocessor()
        X_train = preprocessor.fit_transform(raw_train)
        before = preprocessor["scaler"].mean_.copy()
        model = ECODBackgroundPCA().fit(X_train)
        X_query = preprocessor.transform(raw_query)
        scores = model.decision_function(X_query)
        assert_array_equal(before, preprocessor["scaler"].mean_)
        self.assertEqual(len(scores), len(raw_query))
        self.assertEqual(model.n_features_in_, 2)

    def test_invalid_inputs_and_fit_interface(self):
        model = ECODBackgroundPCA()
        with self.assertRaises(RuntimeError):
            model.decision_function([[1, 2]])
        with self.assertRaises(ValueError):
            model.fit([[1, 2]])
        model.fit(self.train)
        with self.assertRaises(ValueError):
            model.decision_function([[1, 2, 3]])
        with self.assertRaises(ValueError):
            model.decision_function([[np.nan, 1]])
        self.assertEqual(model.get_params(), {})
        self.assertEqual(model.params["reference_mode"], "train")

    def test_real_runner_factory_and_score_artifact(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
        try:
            from run_validation import run_one
            config = {"name": "ecod-background-pca",
                      "factory": "ecod_lab.models:ECODBackgroundPCA",
                      "parameters": {}, "score_direction": "higher"}
            with tempfile.TemporaryDirectory() as temp:
                folder = Path(temp) / "run"
                result = run_one(config, self.train, self.query, np.array([0, 1, 1]),
                                 np.array([20, 21, 22]), 0, folder, {},
                                 "ecod_lab.evaluation:ranking_metrics")
                self.assertEqual(result["status"], "complete", result.get("error"))
                self.assertEqual(result["model_backend"], "numpy+sklearn")
                with np.load(folder / "validation_scores.npz") as data:
                    assert_allclose(data["scores"], ECODBackgroundPCA().fit(self.train).decision_function(self.query))
        finally:
            sys.path.pop(0)


if __name__ == "__main__":
    unittest.main()

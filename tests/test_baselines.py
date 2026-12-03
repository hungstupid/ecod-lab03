import importlib.util
import unittest
import numpy as np
from ecod_lab.models.baselines import make_model, BASELINES, HBOSBaseline


class BaselineDirectionTest(unittest.TestCase):
    """Điểm lớn hơn phải = bất thường hơn (kiểm tra chéo với Phúc)."""

    def setUp(self):
        rng = np.random.default_rng(0)
        self.train = rng.normal(size=(500, 4))
        self.inlier = np.zeros((1, 4))
        self.outlier = np.full((1, 4), 8.0)

    def test_outlier_scores_higher(self):
        for name in BASELINES:
            m = make_model(name).fit(self.train)
            s_in = m.decision_function(self.inlier)[0]
            s_out = m.decision_function(self.outlier)[0]
            self.assertGreater(s_out, s_in, name)

    def test_shape_and_batch_equals_single(self):
        X = np.vstack([self.inlier, self.outlier])
        for name in BASELINES:
            m = make_model(name).fit(self.train)
            batch = m.decision_function(X)
            self.assertEqual(batch.shape, (2,))
            single = np.array([m.decision_function(x[None])[0] for x in X])
            np.testing.assert_allclose(batch, single, rtol=1e-9)

    def test_hbos_backend_matches_environment(self):
        """Xác nhận HBOS dùng đúng PyOD khi đã cài, không âm thầm rơi về numpy."""
        model = HBOSBaseline().fit(self.train)
        pyod_available = importlib.util.find_spec("pyod") is not None
        expected = "pyod" if pyod_available else "numpy"
        self.assertEqual(model.backend_, expected)

    def test_hbos_params_match_configured_values(self):
        """self.params phải khớp quy ước của IForest/LOF (self.params là dict)."""
        model = HBOSBaseline(n_bins=7, alpha=0.2, tol=0.3)
        self.assertEqual(model.params, dict(n_bins=7, alpha=0.2, tol=0.3))
        self.assertNotIn("use_pyod", model.params)  # use_pyod tách riêng
        self.assertTrue(model.use_pyod)  # vẫn truy cập được như trước

    def test_lof_records_actual_n_neighbors_used(self):
        small_train = self.train[:5]
        model = make_model("lof", n_neighbors=20).fit(small_train)
        self.assertEqual(model.n_neighbors_used_, 4)  # min(20, 5-1)

    def test_lof_rejects_invalid_neighbors_even_when_train_is_smaller(self):
        for n_neighbors in (100.5, 0, -1, "20", True):
            with self.subTest(n_neighbors=n_neighbors), self.assertRaisesRegex(ValueError, "positive integer"):
                make_model("lof", n_neighbors=n_neighbors).fit(self.train[:5])
        with self.assertRaisesRegex(ValueError, "at least 2 training samples"):
            make_model("lof").fit(self.train[:1])

    def test_hbos_rejects_invalid_matrices_in_both_backends(self):
        invalid = (np.empty((0, 4)), np.empty((3, 0)), np.zeros(4),
                   np.full((2, 4), np.nan), np.full((2, 4), np.inf))
        for use_pyod in (False, True):
            model = HBOSBaseline(use_pyod=use_pyod)
            with self.assertRaisesRegex(RuntimeError, "Call fit"):
                model.decision_function(self.inlier)
            model.fit(self.train)
            for X in invalid:
                with self.subTest(use_pyod=use_pyod, shape=X.shape):
                    with self.assertRaises(ValueError):
                        model.fit(X)
                    with self.assertRaises(ValueError):
                        model.decision_function(X)
            for width in (3, 5):
                with self.assertRaisesRegex(ValueError, "same number of features"):
                    model.decision_function(np.zeros((1, width)))
            self.assertEqual(model.decision_function(self.inlier).shape, (1,))

    def test_hbos_numpy_validates_histogram_parameters(self):
        for params in ({"alpha": 0}, {"alpha": np.nan}, {"tol": -1}, {"tol": np.inf}):
            with self.subTest(params=params), self.assertRaises(ValueError):
                HBOSBaseline(use_pyod=False, **params).fit(self.train)
        model = HBOSBaseline(use_pyod=False, n_bins="auto").fit(np.ones((3, 1)))
        scores = model.decision_function([[1], [100]])
        self.assertTrue(np.isfinite(scores).all())
        self.assertGreater(scores[1], scores[0])

    def test_reproducible(self):
        a = make_model("iforest", random_state=1).fit(self.train).decision_function(self.outlier)
        b = make_model("iforest", random_state=1).fit(self.train).decision_function(self.outlier)
        np.testing.assert_array_equal(a, b)

    def test_baselines_reject_unfitted_and_handle_refit(self):
        for name in BASELINES:
            with self.subTest(name=name):
                model = make_model(name)
                with self.assertRaisesRegex(RuntimeError, "Call fit"):
                    model.decision_function(self.inlier)
                model.fit(self.train).fit(self.train[:, :2])
                with self.assertRaises(ValueError):
                    model.decision_function(self.inlier)
                with self.assertRaises(ValueError):
                    model.decision_function(np.array([[0 + 1j, 0]]))
                fresh = make_model(name).fit(self.train[:, :2])
                np.testing.assert_array_equal(model.decision_function(self.outlier[:, :2]),
                                              fresh.decision_function(self.outlier[:, :2]))

    def test_numpy_hbos_edge_tolerance_and_subnormal_alpha(self):
        model = HBOSBaseline(use_pyod=False, n_bins=[0, 1, 10]).fit([[0.2], [0.4], [5.0]])
        within, outside = model.decision_function([[12], [15]])
        self.assertLess(within, outside)
        smallest = np.nextafter(0.0, 1.0)
        model = HBOSBaseline(use_pyod=False, alpha=smallest).fit([[1], [2]])
        self.assertAlmostEqual(model.decision_function([[100]])[0], -np.log(smallest))
        with self.assertRaisesRegex(ValueError, "positive bin widths"):
            HBOSBaseline(use_pyod=False, n_bins=[0, 1, 1]).fit([[0.5], [1]])


if __name__ == "__main__":
    unittest.main()

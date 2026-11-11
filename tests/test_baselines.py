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

    def test_reproducible(self):
        a = make_model("iforest", random_state=1).fit(self.train).decision_function(self.outlier)
        b = make_model("iforest", random_state=1).fit(self.train).decision_function(self.outlier)
        np.testing.assert_array_equal(a, b)


if __name__ == "__main__":
    unittest.main()
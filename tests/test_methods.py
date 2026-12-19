import unittest
import numpy as np
from numpy.testing import assert_allclose as close
from ecod_lab.models import ECODPaper, ECODBackground, ECODBackgroundPCA
from ecod_lab.models.ecod_background import normalize
from ecod_lab.data.preprocessing import preprocess
from ecod_lab.data.datasets import validate_arrays, read_ai4i_csv, AI4I_FEATURES
from experiments.benchmark import score_batch, metrics, detect, subsets, CORE, MODELS


class Tails(unittest.TestCase):
    def test_hand(self):
        for model in (ECODPaper(), ECODBackground()):
            model.fit(np.arange(1, 6)[:, None])
            close(model.left_probabilities_.ravel(), np.arange(1, 6) / 5)
            close(model.right_probabilities_.ravel(), np.arange(5, 0, -1) / 5)
            close(-np.log(model.right_probabilities_[-1]), np.log(5))
            self.assertEqual(model.skewness_[0], 0)
            model.fit([[1], [2], [2], [4], [5]])
            close(model.left_probabilities_[1:3], 0.6)
            close(model.right_probabilities_[1:3], 0.8)

    def test_bruteforce(self):
        for n in [1, 2, 7, 100]:
            X = np.random.default_rng(n).integers(-2, 4, (n, 7)).astype(float)
            p = ECODPaper().fit(X)
            l = (X[:, None] <= X).mean(axis=0)
            r = (X[:, None] >= X).mean(axis=0)
            close(p.left_probabilities_, l)
            close(p.right_probabilities_, r)
            self.assertTrue((np.minimum(l, r) >= 1 / n).all())
            if n > 2:
                z = X - X.mean(axis=0)
                skew = (z**3).mean(axis=0) / X.std(axis=0, ddof=1) ** 3
                close(p.skewness_, skew, atol=1e-14)
            L, R = -np.log(l), -np.log(r)
            expected = np.maximum.reduce(
                [L.sum(1), R.sum(1), np.where(p.skewness_ < 0, L, R).sum(1)]
            )
            close(p.decision_scores_, expected)
            close(p.contributions_.sum(1), expected)
            self.assertTrue(np.isfinite(expected).all())

    def test_max_of_sums(self):
        X = np.array([[1, 5], [2, 4], [3, 3], [4, 2], [5, 1]])
        p = ECODPaper().fit(X)
        close(p.decision_scores_[0], np.log(5))
        close(p.skewness_, 0)
        self.assertLess(p.decision_scores_[0], 2 * np.log(5))
        close(ECODBackground().fit(X).seed_scores_[2], -4 * np.log(0.6))
        p.fit([[0, 0], [1, 5], [5, 6]])
        close(np.sign(p.skewness_), [1, -1])
        close(p.decision_scores_[1], -2 * np.log(2 / 3))

    def test_extremes(self):
        for x in [1e308, 1e-310]:
            p = ECODPaper().fit([[-x], [0], [x], [x]])
            self.assertTrue(np.isfinite(p.skewness_).all() and p.skewness_[0] < 0)
        for m in (ECODPaper(), ECODBackground(), ECODBackgroundPCA()):
            for x in [np.nan, np.inf, -np.inf]:
                with self.assertRaises(ValueError):
                    m.fit([[1], [x]])
            with self.assertRaises(TypeError):
                m.fit([[0], [1]], [1, 0])

    def test_weights(self):
        X = np.random.default_rng(44).exponential(size=(50, 3))
        b = ECODBackground().fit(X)
        L, R = b.left_scores_, b.right_scores_
        seed = np.maximum(L, R).sum(1)
        close(seed, b.seed_scores_)
        A = seed >= np.quantile(seed, 0.9)
        close(A, b.suspect_mask_)
        close(~A, b.background_mask_)
        u, v = [a[A].mean(0) / a[~A].mean(0) for a in (L, R)]
        close(b.weights_left_, u / (u + v))
        close(b.weights_left_ + b.weights_right_, 1)
        self.assertTrue(((0 <= b.weights_left_) & (b.weights_left_ <= 1)).all())
        close(b.contributions_.sum(1), b.decision_scores_)
        a = ECODBackground(weighting="suspect").fit(X)
        close(a.weights_left_, L[A].mean(0) / (L[A] + R[A]).mean(0))
        close(
            ECODBackground(weighting="equal").fit(X).decision_scores_,
            (L + R).sum(1) / 2,
        )

    def test_zero_and_ties(self):
        for n in (1, 5, 30):
            b = ECODBackground().fit(np.ones((n, 2)))
            close(b.weights_left_, 0.5)
            close(b.decision_scores_, 0)
            self.assertEqual(b.group_counts_["A"], n)
        b = ECODBackground().fit([[0]] * 16 + [[1]] * 4)
        self.assertEqual(b.group_counts_, {"A": 4, "N": 16})
        close(b.weights_right_, 1)
        close(ECODBackground().fit([[0]] * 9 + [[1]]).weights_left_, 0.5)
        close(normalize(np.array([0, 0, 1]), np.array([0, 1, 0])), [0.5, 0, 1])
        with self.assertRaises(ValueError):
            normalize(np.array([np.nan]), np.array([1]))

    def test_permutation(self):
        X = np.random.default_rng(12).normal(size=(60, 5))
        for name in CORE:
            s = detect(X, name)[0]
            close(s, detect(X[::-1], name)[0][::-1])
            close(s, detect(X[:, ::-1], name)[0])
            if name in ("Background", "PCA-only", "Fusion"):
                close(s, detect(-X, name)[0])

    def test_pca(self):
        X = np.random.default_rng(1).normal(size=(60, 2))
        X = np.c_[X, X[:, 0] + 1e-7 * X[:, 1], np.ones(60)]
        X[-1] = X[0]
        p = ECODBackgroundPCA().fit(X)
        self.assertEqual(p.n_components_, 2)
        self.assertIsNot(p.original_model_, p.pca_model_)
        Z = (X - p.pca_.mean_) @ p.pca_.components_[:2].T / p.pca_scales_
        close(Z.std(0, ddof=1), 1)
        close(p.pca_scores_, ECODBackground().fit(Z.round(12)).decision_scores_)
        close(
            p.decision_scores_, 0.5 * p.original_scores_ / 4 + 0.5 * p.pca_scores_ / 2
        )
        close(ECODBackgroundPCA(True).fit(X).decision_scores_, p.pca_scores_ / 2)
        close(p.decision_scores_[0], p.decision_scores_[-1])
        self.assertEqual(ECODBackgroundPCA().fit(X[:, :2] * [1, 1e-9]).n_components_, 2)
        self.assertEqual(ECODBackgroundPCA().fit(X.T).n_components_, 3)
        with self.assertRaises(ValueError):
            p.fit(np.ones((5, 3)))


class Integration(unittest.TestCase):
    def test_input(self):
        Z, cols = preprocess([[1, 3], [np.nan, 3], [5, 3]])
        close(cols, [0])
        close(Z[1], 0)
        with self.assertRaises(ValueError):
            validate_arrays(Z, [1, 0, 0.5], "bad")
        raw = (
            ",".join((*AI4I_FEATURES, "Type", "Machine failure", "TWF"))
            + "\n1,2,3,4,5,L,1,1"
        ).encode()
        X, y, _ = read_ai4i_csv(raw)
        close(X, [[1, 2, 3, 4, 5]])
        close(y, [1])

    def test_metrics(self):
        y = np.array([1, 0, 1, 0])
        m = metrics(y, np.array([3, 2, 2, 1]))
        close(m["ap"], (1 + 2 / 3) / 2)
        close(m["auc"], 0.875)
        for seed, idx in subsets(np.tile(y, 10)):
            self.assertEqual(len(set(idx)), 16)
        with self.assertRaises(ValueError):
            metrics(y, np.ones(3))

    def test_batch_orientation(self):
        X = np.random.default_rng(7).normal(size=(200, 3))
        X[-1] = 20
        bank, info = score_batch(X, True)
        self.assertEqual({m["model"] for m in info.values()}, set(MODELS))
        self.assertEqual(len(info), 23)
        for k in info:
            self.assertEqual(bank[k].shape, (200,))
            if info[k]["model"] in ("PyOD", "LOF", "HBOS", "IForest", "Paper"):
                self.assertEqual(bank[k].argmax(), 199, k)
        Z, _ = preprocess(X)
        projection = ECODBackgroundPCA().fit(Z)
        close(bank["PCA-only"], projection.pca_scores_ / projection.n_components_)
        close(bank["Fusion"], 0.5 * (bank["Background"] / 3 + bank["PCA-only"]))
        from pyod.models.ecod import ECOD
        from unittest.mock import patch

        original = ECOD.decision_function
        sizes = []

        def spy(self, X):
            sizes.append((len(X), hasattr(self, "X_train")))
            return original(self, X)

        with patch.object(ECOD, "decision_function", spy):
            detect(X, "PyOD")
        self.assertEqual(sizes, [(200, False)])


class Contracts(unittest.TestCase):
    def test_zero_skew_goes_right(self):
        X = np.array([[1, 0], [2, 4], [3, 3], [4, 4], [5, 4]], float)
        p = ECODPaper().fit(X)
        self.assertEqual(p.skewness_[0], 0)
        self.assertLess(p.skewness_[1], 0)
        mixed = -np.log(p.right_probabilities_[:, 0]) - np.log(
            p.left_probabilities_[:, 1]
        )
        expected = np.maximum.reduce(
            [
                mixed,
                -np.log(p.left_probabilities_).sum(1),
                -np.log(p.right_probabilities_).sum(1),
            ]
        )
        close(p.decision_scores_, expected)
        # Reorder the second column to put both selected extremes in one row.
        X[:, 1] = X[::-1, 1].copy()
        close(p.fit(X).decision_scores_[-1], 2 * np.log(5))

    def test_tiny_background_and_multiplicity(self):
        X = np.array([[0], [1], [2], [3], [4]])
        b = ECODBackground(0.2).fit(X)
        self.assertLess(b.group_counts_["N"], 3)
        close(b.weights_left_, 0.5)
        before = ECODPaper().fit(X).left_probabilities_
        after = ECODPaper().fit(np.vstack([X, [[0]]])).left_probabilities_
        close(before[0], 0.2)
        close(after[0], 1 / 3)

    def test_baselines_match_library_outputs(self):
        from sklearn.neighbors import LocalOutlierFactor
        from sklearn.ensemble import IsolationForest
        from pyod.models.hbos import HBOS
        from pyod.models.ecod import ECOD

        X = np.random.default_rng(9).normal(size=(60, 4))
        close(detect(X, "PyOD")[0], ECOD().fit(X).decision_scores_)
        close(
            detect(X, "LOF")[0],
            -LocalOutlierFactor(novelty=False).fit(X).negative_outlier_factor_,
        )
        close(
            detect(X, "IForest", 5)[0],
            -IsolationForest(random_state=5).fit(X).score_samples(X),
        )
        close(detect(X, "HBOS")[0], HBOS().fit(X).decision_scores_)

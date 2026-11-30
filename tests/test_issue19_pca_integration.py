import unittest

import numpy as np

from ecod_lab.models.ecod_background import ECODBackground
from ecod_lab.models.ecod_background_pca import ECODBackgroundPCA


class Issue19PCAIntegrationTests(unittest.TestCase):
    def test_both_methods_use_same_train_and_query(self):
        rng = np.random.default_rng(19019)
        covariance = np.array([[1.0, 0.95], [0.95, 1.0]])
        X_train = rng.multivariate_normal([0, 0], covariance, size=500)
        X_query = rng.multivariate_normal([0, 0], covariance, size=100)

        baseline = ECODBackground(reference_mode="train").fit(X_train)
        pca = ECODBackgroundPCA().fit(X_train)

        baseline_scores = baseline.decision_function(X_query)
        details = pca.explain(X_query)

        self.assertEqual(len(baseline_scores), len(X_query))
        self.assertEqual(len(details["scores"]), len(X_query))
        self.assertTrue(np.isfinite(baseline_scores).all())
        self.assertTrue(np.isfinite(details["scores"]).all())

        np.testing.assert_allclose(
            details["scores"],
            0.5 * details["original_normalized"]
            + 0.5 * details["pca_normalized"],
            rtol=0,
            atol=1e-12,
        )

        # Query scoring must not alter either fitted train reference.
        before = pca.pca_.components_.copy()
        pca.decision_function(X_query[:1])
        np.testing.assert_array_equal(before, pca.pca_.components_)


if __name__ == "__main__":
    unittest.main()

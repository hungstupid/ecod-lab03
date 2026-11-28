"""Check the worked two-feature example documented in docs/ecod-background-pca.md."""

import math
import numpy as np

from ecod_lab.models import ECODBackgroundPCA


X = np.array([[-3, -2], [2, 3], [-0.5, 0.5], [-1, -1],
              [3, 2], [0.5, -0.5], [1, 1], [-2, -3]], dtype=float)
query = np.array([[2, -2]], dtype=float)
model = ECODBackgroundPCA().fit(X)
details = model.explain(query)

expected_original = math.log(27 / 8)
expected_pca = math.log(3 / 2) + math.log(3)
expected_score = (expected_original + expected_pca) / 4
np.testing.assert_allclose(model.original_model_.weights_left_, [0.5, 0.5], rtol=0, atol=1e-12)
np.testing.assert_allclose(model.pca_model_.weights_left_, [0.5, 0.5], rtol=0, atol=1e-12)
np.testing.assert_allclose(details["original_scores"], [expected_original], rtol=0, atol=1e-12)
np.testing.assert_allclose(details["pca_scores"], [expected_pca], rtol=0, atol=1e-12)
np.testing.assert_allclose(details["scores"], [expected_score], rtol=0, atol=1e-12)
print(f"original_score = {details['original_scores'][0]:.12f}")
print(f"pca_score = {details['pca_scores'][0]:.12f}")
print(f"combined_score = {details['scores'][0]:.12f}")
print("worked example: PASS")

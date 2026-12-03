import unittest
from unittest.mock import patch

import numpy as np

from experiments.issue20_benchmark import (
    PCA_MODEL, PCA_REVISION, PCA_SHA256, configuration, factory_pins, pca_input_status,
    validate_components, validate_raw,
)
from experiments.issue20_handoff import compare_scores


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


    def test_restored_factory_rejects_mismatched_source_hash(self):
        cfg = configuration("main6")
        with patch("experiments.issue20_benchmark.sha256_source_file", return_value=PCA_SHA256):
            self.assertEqual(factory_pins(cfg, frozen=True)[PCA_MODEL]["git_revision"], PCA_REVISION)
        with patch("experiments.issue20_benchmark.sha256_source_file", return_value="0" * 64):
            with self.assertRaisesRegex(ValueError, "Checkout PCA differs"):
                factory_pins(cfg, frozen=True)
            pin = factory_pins(cfg)[PCA_MODEL]
            self.assertIsNone(pin["git_revision"])
            self.assertEqual(pin["sha256"], "0" * 64)
            self.assertEqual(pca_input_status(pin), "current-pca-checkout")

    def test_revision_comparison_counts_rank_and_tie_changes(self):
        same = {
            "row_indices": np.array([57, 31, 42]), "y_true": np.array([0, 1, 0]),
            "X_validation": np.zeros((3, 2)), "original_scores": np.zeros(3),
            "d": np.array(2), "r": np.array(1),
        }
        old = {**same, "scores": np.array([1., 1., .5]), "pca_scores": np.array([2., 2., 1.])}
        new = {**same, "scores": np.array([1., 1. + 1e-14, .5]),
               "pca_scores": np.array([2., 2. + 2e-14, 1.])}
        verdict = compare_scores(old, new)
        self.assertEqual(verdict["score_changed_rows"], 1)
        self.assertEqual(verdict["score_changed_rows_above_1e_12"], 0)
        self.assertEqual(verdict["tie_size_changed_rows"], 2)
        self.assertEqual(verdict["any_rank_changed_rows"], 2)
        self.assertEqual(verdict["anomaly_rank_changed_rows"], 1)
        self.assertEqual(verdict["max_abs_rank_shift"], .5)


if __name__ == "__main__":
    unittest.main()

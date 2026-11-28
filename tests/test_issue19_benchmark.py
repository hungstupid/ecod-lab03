import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

import numpy as np

from experiments.issue19_benchmark import (
    load_config, matrix_for, run_one, validate_components, validate_raw,
)
from experiments.issue20_verify import check_pca_state

ROOT = Path(__file__).resolve().parents[1]


class Issue19BenchmarkConfigTests(unittest.TestCase):
    def test_main6_matrix(self):
        cfg = load_config(ROOT / "experiments/issue19-pca-main6.json")
        self.assertEqual(len(matrix_for(cfg)), 180)
        self.assertEqual(len(cfg["models"]), 6)

    def test_extended30_matrix(self):
        cfg = load_config(ROOT / "experiments/issue19-pca-extended30.json")
        self.assertEqual(len(matrix_for(cfg)), 900)
        self.assertEqual(len(cfg["datasets"]), 30)
        self.assertEqual(len(cfg["models"]), 3)

    def test_pca_factory_and_score_direction(self):
        for suite in ("main6", "extended30"):
            cfg = load_config(ROOT / f"experiments/issue19-pca-{suite}.json")
            pca = next(m for m in cfg["models"] if m["name"] == "ecod-background-pca")
            self.assertEqual(
                pca["factory"],
                "ecod_lab.models.ecod_background_pca:ECODBackgroundPCA",
            )
            self.assertEqual(pca["score_direction"], "higher")
            self.assertEqual(pca["parameters"], {})


    def test_pca_artifact_round_trip_and_row_order(self):
        cfg = load_config(ROOT / "experiments/issue19-pca-main6.json")
        spec = next(m for m in cfg["models"] if m["name"] == "ecod-background-pca")
        rng = np.random.default_rng(42)
        train = rng.normal(size=(23, 4))
        validation = rng.normal(size=(6, 4))
        labels = np.array([0, 1, 0, 0, 0, 1])
        row_ids = np.array([92, 20, 53, 72, 18, 61])
        train_ids = np.arange(len(train)) + 101
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / "run"
            meta = run_one(spec, train, validation, labels, row_ids, train_ids, 0, output, {})
            self.assertEqual(meta["status"], "complete", meta.get("error"))
            check_pca_state(output, meta, train, train_ids)
            with np.load(output / "validation_scores.npz", allow_pickle=False) as raw:
                self.assertEqual(validate_raw(raw, row_ids, labels, validation), meta["metrics"])
                validate_components(raw, 6, 4, 4)
                with self.assertRaises(AssertionError):
                    validate_raw(raw, row_ids[::-1], labels, validation)
                wrong = dict(raw)
                wrong["pca_normalized_scores"] = wrong["pca_normalized_scores"] + 1
                with self.assertRaises(AssertionError):
                    validate_components(wrong, 6, 4, 4)


if __name__ == "__main__":
    unittest.main()

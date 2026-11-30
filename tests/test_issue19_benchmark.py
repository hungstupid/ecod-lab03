import unittest
from pathlib import Path

from experiments.issue19_benchmark import load_config, matrix_for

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


if __name__ == "__main__":
    unittest.main()

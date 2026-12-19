import unittest
import numpy as np
import pandas as pd
from experiments.demo_evaluation import explain
from experiments.verify_reproduction_scores import independent
from experiments.benchmark import OUT, metrics
from experiments.snapshots import simulate


class Evidence(unittest.TestCase):
    def test_demo(self):
        X, _ = simulate("ties", 4)
        s, w = explain(pd.DataFrame(X))
        self.assertTrue(s.Fusion.is_monotonic_decreasing)
        np.testing.assert_allclose(s.filter(like="_term_").sum(axis=1), s.Fusion)
        np.testing.assert_allclose(w.left + w.right, 1)

    def test_score_archive(self):
        records = pd.read_csv(OUT / "runs.csv")
        self.assertEqual(len(records), 2369)
        for name in ("ai4i", "odds-breastw", "rotation-3"):
            with np.load(OUT / (name + ".npz")) as z:
                for row in records[records.file == name + ".npz"].itertuples():
                    idx = (
                        slice(None)
                        if row.scope == "full"
                        else z["idx" + str(int(row.subset))]
                    )
                    y, s = z["y"][idx], z[row.key][idx]
                    np.testing.assert_allclose(independent(y, s), [row.ap, row.auc])
                    np.testing.assert_allclose(
                        list(metrics(y, s).values()), [row.ap, row.auc]
                    )

    def test_rotation(self):
        X, y = simulate("break", 0)
        for i in range(10):
            Z, labels = simulate("rotation", i)
            np.testing.assert_array_equal(y, labels)
            np.testing.assert_allclose((Z**2).sum(1), (X**2).sum(1))

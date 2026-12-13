"""Isolate reranking effects of duplicates by examining the same first 1000 rows."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from ecod_lab.data.preprocessing import preprocess
from ecod_lab.models import ECODBackground
from ecod_lab.evaluation.metrics import independent
from .snapshots import simulate


def diagnose(root):
    rows = []
    for seed in range(10):
        models = []
        for name in ["right", "duplicates"]:
            X, y = simulate(name, seed)
            b = ECODBackground().fit(preprocess(X)[0])
            with np.load(root / f"{name}-{seed}.npz") as raw:
                np.testing.assert_allclose(
                    b.decision_scores_, raw["Background"], rtol=1e-12
                )
                np.testing.assert_array_equal(b.suspect_mask_, raw["ABackground"])
            models.append(b)
        old, new = models
        n = len(old.seed_scores_)
        rows.append(
            dict(
                seed=seed,
                changed_group=np.mean(old.suspect_mask_ != new.suspect_mask_[:n]),
                abs_weight_change=np.abs(old.weights_left_ - new.weights_left_).mean(),
                abs_left_probability_change=np.abs(
                    old.left_probabilities_ - new.left_probabilities_[:n]
                ).mean(),
                original_ap=independent(y[:n], old.decision_scores_)[0],
                reranked_ap=independent(y[:n], new.decision_scores_[:n])[0],
                repeated_ap=independent(y, new.decision_scores_)[0],
            )
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=Path("artifacts/transductive"))
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    frame = diagnose(args.root)
    file = args.root / "tables/multiplicity.csv"
    if args.check:
        pd.testing.assert_frame_equal(frame, pd.read_csv(file))
    else:
        frame.to_csv(file, index=False)
    print(frame.mean())

"""Explain a complete numeric CSV (header, features only), or an AI4I snapshot."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from ecod_lab.models import ECODBackgroundPCA, ECODPaper
from ecod_lab.data.preprocessing import preprocess
from ecod_lab.data.datasets import AI4I_FEATURES
from .snapshots import load


def explain(frame):
    Z, kept = preprocess(frame.to_numpy(dtype=float))
    model = ECODBackgroundPCA().fit(Z)
    original, pc = model.original_model_, model.pca_model_
    scores = pd.DataFrame(
        dict(
            row=np.arange(len(Z)),
            Paper=ECODPaper().fit(Z).decision_scores_,
            Background=model.original_scores_,
            PCA=model.pca_scores_ / model.n_components_,
            Fusion=model.decision_scores_,
        )
    )
    weights = []
    for label, branch, names in [
        ("raw", original, frame.columns[kept]),
        ("PC", pc, [f"PC{i + 1}" for i in range(model.n_components_)]),
    ]:
        scores[label + "_group"] = np.where(branch.suspect_mask_, "A", "N")
        scores[label + "_seed"] = branch.seed_scores_
        c = branch.contributions_
        scores[label + "_top"] = np.asarray(names)[c.argmax(axis=1)]
        scores[label + "_max"] = c.max(axis=1)
        scores = pd.concat(
            [
                scores,
                pd.DataFrame(
                    0.5 * c / len(names),
                    columns=[label + "_term_" + str(n) for n in names],
                ),
            ],
            axis=1,
        )
        weights.append(
            pd.DataFrame(
                dict(
                    branch=label,
                    feature=names,
                    left=branch.weights_left_,
                    right=branch.weights_right_,
                )
            )
        )
    return scores.sort_values("Fusion", ascending=False, kind="stable"), pd.concat(
        weights
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--top", type=int, default=5)
    args = p.parse_args()
    frame = (
        pd.read_csv(args.csv)
        if args.csv
        else pd.DataFrame(load("ai4i", download=True)[0], columns=AI4I_FEATURES)
    )
    scores, weights = explain(frame)
    args.output.mkdir(parents=True, exist_ok=False)
    scores.to_csv(args.output / "scores.csv", index=False)
    weights.to_csv(args.output / "weights.csv", index=False)
    print("Full batch. Recompute all rows after adding observations.")
    print(
        scores[
            [
                "row",
                "Paper",
                "Background",
                "PCA",
                "Fusion",
                "raw_group",
                "PC_group",
                "raw_top",
                "PC_top",
            ]
        ]
        .head(args.top)
        .round(4)
        .to_string(index=False)
    )
    print(weights.round(4).to_string(index=False))

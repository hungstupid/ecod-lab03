"""Published cell values, not fitted targets. arXiv 2201.00382v3 Tables IV and V."""

import pandas as pd
from .snapshots import R1

# Order: ECOD, Isolation Forest, LOF, HBOS. Each pair is (ROC-AUC, AP).
PUBLISHED = {
    "odds-breastw": [(0.994, 0.988), (0.987, 0.972), (0.470, 0.322), (0.983, 0.953)],
    "odds-cardio": [(0.897, 0.579), (0.923, 0.576), (0.574, 0.163), (0.835, 0.460)],
    "odds-ionosphere": [(0.831, 0.719), (0.847, 0.789), (0.875, 0.821), (0.561, 0.366)],
    "odds-mammography": [
        (0.894, 0.429),
        (0.860, 0.233),
        (0.729, 0.118),
        (0.834, 0.122),
    ],
    "odds-satimage-2": [(0.985, 0.860), (0.995, 0.929), (0.458, 0.027), (0.980, 0.758)],
}


def comparison(runs):
    rows = []
    for name in R1:
        for model, index in zip(
            ["Paper", "PyOD", "IForest", "LOF", "HBOS"], [0, 0, 1, 2, 3]
        ):
            part = runs[(runs.dataset == name) & (runs.model == model)]
            full = part[part.scope == "full"]
            sampled = part[part.scope == "R2"].groupby("subset")[["ap", "auc"]].mean()
            row = dict(
                dataset=name,
                model=model,
                n=int(full.n.iloc[0]),
                subset_n=int(part.evaluated_sample_count.min()),
            )
            for metric, paper in zip(("auc", "ap"), PUBLISHED[name][index]):
                row["paper_" + metric] = paper
                for phase, data in [("R1", full), ("R2", sampled)]:
                    col = phase + "_" + metric
                    row[col] = data[metric].mean()
                    row[col + "_sd"] = data[metric].std()
                    row[col + "_delta"] = row[col] - paper
            rows.append(row)
    return pd.DataFrame(rows)

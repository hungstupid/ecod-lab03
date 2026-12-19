"""Dataset means before suite means. No sampling trial acts as a dataset."""

import argparse
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from .benchmark import OUT, MODELS
from .snapshots import REAL, SUITES
from .reproduce_table4 import comparison

PAIRS = [
    ("Equal", "Paper"),
    ("A-only", "Equal"),
    ("Background", "A-only"),
    ("Background", "Equal"),
    ("Background", "Paper"),
    ("Background", "PyOD"),
    ("PCA-only", "Background"),
    ("Fusion", "Background"),
]


def tables(root):
    raw = pd.read_csv(root / "runs.csv")
    full = raw[raw.scope == "full"]
    real = full[full.dataset.isin(REAL)]
    main = real[real.q.isna() | (real.q == 0.90)]
    stats = (
        main.groupby(["dataset", "model"])
        .agg(
            ap=("ap", "mean"),
            auc=("auc", "mean"),
            ap_sd=("ap", "std"),
            auc_sd=("auc", "std"),
            prep_s=("prep_s", "mean"),
            model_s=("model_s", "mean"),
            total_s=("total_s", "mean"),
        )
        .reset_index()
    )
    result = {"reproduction": comparison(raw), "scores": stats}
    sim = full[full.trial.notna()]
    result["synthetic"] = (
        sim.groupby(["dataset", "model"])[["ap", "auc"]]
        .agg(["mean", "std"])
        .set_axis(["ap", "ap_sd", "auc", "auc_sd"], axis=1)
        .reset_index()
    )
    bg = real[real.model == "Background"].copy()
    bg["share"] = bg.group / bg.n
    bg["purity"] = bg.positives_A / bg.group
    bg["miss"] = bg.positives_N / bg.anomalies
    bg["prevalence"] = bg.anomalies / bg.n
    bg["skew_abs"] = np.nan
    from .snapshots import load
    from ecod_lab.models.ecod_paper import tails
    from ecod_lab.data.preprocessing import preprocess

    for name in REAL:
        X = load(name)[0]
        Z, _ = preprocess(X)
        bg.loc[bg.dataset == name, "skew_abs"] = np.abs(tails(Z)[2]).mean()
    result["groups"] = bg[
        [
            "dataset",
            "q",
            "n",
            "features",
            "d",
            "anomalies",
            "prevalence",
            "duplicates",
            "missing",
            "group",
            "share",
            "purity",
            "miss",
            "zero_denominators",
            "polarization",
            "fallback",
            "tie_fraction",
            "mean_abs_corr",
            "skew_abs",
            "ap",
            "auc",
        ]
    ]
    macro = []
    pairs = []
    loo = []
    changes = []
    sensitivity = []
    associations = []
    for suite, names in SUITES.items():
        part = stats[stats.dataset.isin(names)]
        for q, a in bg[bg.dataset.isin(names)].groupby("q"):
            sensitivity.append(
                dict(
                    suite=suite,
                    q=q,
                    **a[
                        ["ap", "auc", "share", "purity", "miss", "polarization"]
                    ].mean(),
                )
            )
        for metric in ["ap", "auc"]:
            wide = part.pivot(index="dataset", columns="model", values=metric).loc[
                list(names), list(MODELS)
            ]
            result[suite + "-" + metric] = wide.reset_index()
            ranks = wide.rank(axis=1, ascending=False)
            for m in MODELS:
                timing = part[part.model == m]
                macro.append(
                    dict(
                        suite=suite,
                        metric=metric,
                        model=m,
                        mean=wide[m].mean(),
                        median=wide[m].median(),
                        rank=ranks[m].mean(),
                        median_total_ms=1000 * timing.total_s.median(),
                    )
                )
            for m, b in PAIRS:
                diff = wide[m] - wide[b]
                label = dict(suite=suite, metric=metric, model=m, vs=b)
                tie = diff.abs() <= 1e-12
                pairs.append(
                    dict(
                        **label,
                        mean=diff.mean(),
                        median=diff.median(),
                        wins=(diff > 1e-12).sum(),
                        ties=tie.sum(),
                        losses=(diff < -1e-12).sum(),
                        best=diff.idxmax(),
                        high=diff.max(),
                        worst=diff.idxmin(),
                        low=diff.min(),
                        without_sat=diff.drop(
                            "odds-satimage-2", errors="ignore"
                        ).mean(),
                    )
                )
                for k, v in diff.items():
                    loo.append(dict(**label, excluded=k, mean=diff.drop(k).mean()))
                    changes.append(dict(**label, dataset=k, delta=v))
                if suite == "Extended30" and metric == "ap":
                    a = bg[bg.q == 0.9].set_index("dataset").loc[list(names)]
                    for col in [
                        "n",
                        "d",
                        "prevalence",
                        "share",
                        "duplicates",
                        "tie_fraction",
                        "mean_abs_corr",
                        "skew_abs",
                        "purity",
                        "miss",
                        "polarization",
                    ]:
                        associations.append(
                            dict(
                                **label,
                                attribute=col,
                                rho=spearmanr(diff, a[col]).statistic,
                            )
                        )
    result.update(
        macro=pd.DataFrame(macro),
        paired=pd.DataFrame(pairs),
        leave_one_out=pd.DataFrame(loo),
        deltas=pd.DataFrame(changes),
        sensitivity=pd.DataFrame(sensitivity),
        associations=pd.DataFrame(associations),
    )
    return result


def export(root=OUT, dest=None, check=False):
    dest = dest or root / "tables"
    dest.mkdir(exist_ok=True)
    for name, frame in tables(root).items():
        file = dest / (name + ".csv")
        payload = frame.to_csv(index=False, float_format="%.12g", lineterminator="\n")
        if check:
            if file.read_text() != payload:
                raise ValueError(f"Mismatch in {name}")
        else:
            file.write_text(payload)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=type(OUT), default=OUT)
    export(p.parse_args().root)

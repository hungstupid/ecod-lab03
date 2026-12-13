"""Run one full-data study. Labels enter metrics only after the score bank closes."""

import argparse
from pathlib import Path
import platform
import json
from importlib.metadata import version
import subprocess
from time import perf_counter

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import StratifiedShuffleSplit
from threadpoolctl import threadpool_limits

from ecod_lab.data.preprocessing import preprocess
from ecod_lab.data.datasets import sha256_file
from ecod_lab.data.benchmark import array_hash
from ecod_lab.models import ECODPaper, ECODBackground, ECODBackgroundPCA
from ecod_lab.models.baselines import baseline
from .snapshots import REAL, R1, SCENARIOS, simulate, load

CORE = ("Paper", "Equal", "A-only", "Background", "PCA-only", "Fusion", "PyOD")
MODELS = (*CORE, "HBOS", "LOF", "IForest")
REPRO = ("Paper", "PyOD", "HBOS", "LOF", "IForest")
QUANTILES = (0.80, 0.85, 0.90, 0.95, 0.975)
SEEDS = range(10)
OUT = Path("artifacts/transductive")


def jobs(real):
    for model in MODELS if real else CORE:
        for seed in SEEDS if model == "IForest" else [None]:
            for q in QUANTILES if real and model == "Background" else [0.9]:
                key = model
                if seed is not None:
                    key += str(seed)
                if q != 0.9:
                    key += str(q)
                yield key, model, seed, q


def detect(X, model, seed=None, q=0.9):
    if model == "Paper":
        obj = ECODPaper()
    elif model in ("PCA-only", "Fusion"):
        obj = ECODBackgroundPCA(pca_only=model == "PCA-only")
    elif model in ("Equal", "A-only", "Background"):
        obj = ECODBackground(
            q, {"Equal": "equal", "A-only": "suspect", "Background": "contrast"}[model]
        )
    else:
        return baseline(model, X, seed), None
    return obj.fit(X).decision_scores_, obj


def metrics(y, s):
    if s.shape != y.shape or not np.isfinite(s).all() or set(np.unique(y)) != {0, 1}:
        raise ValueError("Invalid ranking or labels")
    return dict(ap=average_precision_score(y, s), auc=roc_auc_score(y, s))


def subsets(y):
    for seed in SEEDS:
        sampler = StratifiedShuffleSplit(n_splits=1, test_size=0.4, random_state=seed)
        yield seed, next(sampler.split(np.zeros(len(y)), y))[1]


def cases(download=False):
    for name in REAL:
        yield name, None, *load(name, download=download)
    for scenario in SCENARIOS:
        for i in SEEDS:
            X, y = simulate(scenario, i)
            yield (
                scenario,
                i,
                X,
                y,
                np.arange(len(X)),
                array_hash(X, y),
                "experiments/snapshots.py",
            )


def score_batch(X, real):
    start = perf_counter()
    Z, keep = preprocess(X)
    prep = perf_counter() - start
    bank = {}
    metadata = {}
    for key, model, seed, q in jobs(real):
        start = perf_counter()
        scores, obj = detect(Z, model, seed, q)
        elapsed = perf_counter() - start
        if scores.shape != (len(Z),) or not np.isfinite(scores).all():
            raise ValueError(key)
        bank[key] = scores
        info = metadata[key] = dict(
            model=model,
            seed=seed,
            q=q if model in ("Background", "A-only", "Fusion", "PCA-only") else None,
            prep_s=prep,
            model_s=elapsed,
            total_s=prep + elapsed,
            d=len(keep),
        )
        if model == "Background":
            bank["A" + key] = obj.suspect_mask_
            info.update(
                group=int(obj.suspect_mask_.sum()),
                fallback=bool(obj.weight_fallback_),
                polarization=np.abs(obj.weights_left_ - 0.5).mean(),
                zero_denominators=sum(int((v == 0).sum()) for v in obj.means_N_)
                if obj.means_N_
                else None,
            )
        if model in ("PCA-only", "Fusion"):
            info["rank"] = obj.n_components_
        del obj
    return bank, metadata


def run_case(root, name, i, X, y, ids, digest, url):
    bank, meta = score_batch(X, i is None)
    n = len(y)
    filename = name + ("" if i is None else f"-{i}") + ".npz"
    bank.update(y=y, ids=ids)
    if name in R1:
        for k, idx in subsets(y):
            bank[f"idx{k}"] = idx
    with (root / filename).open("xb") as stream:
        np.savez_compressed(stream, **bank)
    common = dict(
        dataset=name,
        trial=i,
        source=url,
        source_sha256=digest,
        content_sha256=array_hash(X, y, ids),
        file=filename,
        sha256=sha256_file(root / filename),
        n=n,
        features=X.shape[1],
        anomalies=int(y.sum()),
        reference_size=n,
        scored_sample_count=n,
        status="ok",
        protocol="transductive",
    )
    inventory = {}
    if i is None:
        pairs = np.corrcoef(X[:, np.ptp(X, axis=0) > 0].T)
        inventory = dict(
            duplicates=n - len(np.unique(X, axis=0)),
            missing=int(np.isnan(X).sum()),
            tie_fraction=1 - np.mean([len(np.unique(col)) for col in X.T]) / n,
            mean_abs_corr=np.abs(pairs[np.triu_indices(len(pairs), 1)]).mean(),
        )
    for key, row in meta.items():
        score = bank[key]
        if row["model"] == "Background":
            mask = bank["A" + key]
            row["positives_A"] = int(y[mask].sum())
            row["positives_N"] = int(y[~mask].sum())
        record = dict(**common, **row, **inventory, key=key)
        yield dict(
            **record, **metrics(y, score), scope="full", evaluated_sample_count=n
        )
        if name in R1 and row["model"] in REPRO:
            for k in SEEDS:
                idx = bank[f"idx{k}"]
                yield dict(
                    **record,
                    **metrics(y[idx], score[idx]),
                    scope="R2",
                    subset=k,
                    evaluated_sample_count=len(idx),
                )


def run(root, download):
    root.mkdir(parents=True, exist_ok=False)
    revision = (
        subprocess.run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True
        ).stdout.strip()
        or "source archive"
    )
    env = dict(
        revision=revision,
        python=platform.python_version(),
        system=platform.platform(),
        threads=1,
        packages={
            p: version(p)
            for p in [
                "numpy",
                "scipy",
                "pyod",
                "scikit-learn",
                "pandas",
                "numba",
                "threadpoolctl",
            ]
        },
        params=dict(
            IForest="100 trees, auto sample size, seeds 0..9",
            LOF="20 neighbors, novelty=False",
            HBOS="10 bins, alpha=.1, tol=.5",
            PyOD="ECOD n_jobs=1",
            PCA="full, rank cutoff, 12 decimals, equal fusion",
            Background="linear quantile, min A=2, min N=3",
            preprocessing="median, remove constants, z-score",
        ),
    )
    (root / "environment.json").write_text(json.dumps(env, indent=2) + "\n")
    with threadpool_limits(limits=1):
        warmup = np.random.default_rng(42).normal(size=(64, 4))
        for model in MODELS:
            detect(warmup, model, 0)
        records = []
        for case in cases(download):
            print(*case[:2], flush=True)
            records.extend(run_case(root, *case))
    pd.DataFrame(records).to_csv(root / "runs.csv", index=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    run(args.output, args.download)

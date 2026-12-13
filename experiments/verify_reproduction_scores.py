"""Check source snapshots, complete run grid and each metric from raw scores."""

import argparse
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from .benchmark import OUT, cases, jobs, subsets, REPRO
from .snapshots import R1
from .analyze import export
from ecod_lab.data.datasets import sha256_file
from ecod_lab.data.benchmark import array_hash


def independent(y, s):
    """AP at complete tie blocks and Mann-Whitney AUC with midranks."""
    if s.shape != y.shape or not np.isfinite(s).all():
        raise ValueError("Invalid scores")
    order = np.argsort(-s)
    ends = np.r_[np.flatnonzero(np.diff(s[order])), len(s) - 1]
    positives = y.sum()
    tp = np.cumsum(y[order])[ends]
    ap = np.dot(np.diff(np.r_[0, tp]), tp / (ends + 1)) / positives
    auc = (rankdata(s)[y == 1].sum() - positives * (positives + 1) / 2) / (
        positives * (len(y) - positives)
    )
    return ap, auc


def verify(root=OUT, download=False):
    df = pd.read_csv(root / "runs.csv")
    env = json.loads((root / "environment.json").read_text())
    if not all(
        env.get(k) for k in ["revision", "params", "python", "packages", "system"]
    ):
        raise ValueError("Incomplete provenance")
    unique = ["file", "key", "scope", "subset"]
    if (
        df.duplicated(unique).any()
        or not (df.status.eq("ok") & df.protocol.eq("transductive")).all()
    ):
        raise ValueError("Duplicate or invalid records")
    if (
        not np.isfinite(df[["model_s", "prep_s", "total_s"]]).all().all()
        or (df.model_s <= 0).any()
    ):
        raise ValueError("Invalid times")
    np.testing.assert_allclose(df.total_s, df.model_s + df.prep_s)
    files = set()
    for name, i, X, y, ids, digest, url in cases(download):
        filename = name + ("" if i is None else f"-{i}") + ".npz"
        files.add(filename)
        path = root / filename
        part = df[df.file == filename]
        for col, val in dict(
            dataset=name,
            source=url,
            n=len(y),
            features=X.shape[1],
            anomalies=y.sum(),
            source_sha256=digest,
            content_sha256=array_hash(X, y, ids),
            sha256=sha256_file(path),
            reference_size=len(y),
            scored_sample_count=len(y),
        ).items():
            if not part[col].eq(val).all():
                raise ValueError((name, col))
        expected = {}
        with np.load(path, allow_pickle=False) as z:
            np.testing.assert_array_equal(ids, z["ids"])
            np.testing.assert_array_equal(y, z["y"])
            idxs = dict(subsets(y)) if name in R1 else {}
            for j, idx in idxs.items():
                np.testing.assert_array_equal(idx, z[f"idx{j}"])
            keys = {"ids", "y", *(f"idx{j}" for j in idxs)}
            for key, model, seed, q in jobs(i is None):
                keys.add(key)
                if model == "Background":
                    keys.add("A" + key)
                expected[key, "full", -1] = (model, seed, q, slice(None))
                if model in REPRO:
                    for j, idx in idxs.items():
                        expected[key, "R2", j] = (model, seed, q, idx)
            if set(z.files) != keys or len(expected) != len(part):
                raise ValueError(filename)
            for r in part.itertuples():
                model, seed, q, idx = expected.pop(
                    (r.key, r.scope, -1 if pd.isna(r.subset) else r.subset)
                )
                if r.model != model or r.evaluated_sample_count != len(y[idx]):
                    raise ValueError((name, model))
                for value, want in [
                    (r.seed, seed),
                    (r.trial, i),
                    (
                        r.q,
                        q
                        if model in ("Background", "A-only", "Fusion", "PCA-only")
                        else None,
                    ),
                ]:
                    if (None if pd.isna(value) else value) != want:
                        raise ValueError((name, r.key, value, want))
                if model == "Background":
                    A = z["A" + r.key]
                    np.testing.assert_array_equal(
                        [r.group, r.positives_A, r.positives_N],
                        [A.sum(), y[A].sum(), y[~A].sum()],
                    )
                np.testing.assert_allclose(
                    independent(y[idx], z[r.key][idx]),
                    [r.ap, r.auc],
                    rtol=0,
                    atol=1e-12,
                )
    if set(df.file) != files or {p.name for p in root.glob("*.npz")} != files:
        raise ValueError("Unexpected files")
    export(root, check=True)
    print(
        f"Verified {len(files)} raw files, {len(df)} metric pairs and derived CSV tables."
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=OUT)
    p.add_argument("--download", action="store_true")
    args = p.parse_args()
    verify(args.root, args.download)

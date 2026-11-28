"""Two fixed, train-only extensions to ECODBackground evaluated on Main6 validation.

From the repo root: python results/week3-research/pilot.py
Requires the published Main6 validation archives extracted under --official and
--historical and the six local data/raw files plus the existing data/splits.
"""
import argparse
import csv
import json
import platform
import sys
from collections import defaultdict
from pathlib import Path
from time import perf_counter

import numpy as np
import scipy
import sklearn
from sklearn.decomposition import PCA
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from ecod_lab.data.datasets import load_dataset, sha256_file
from ecod_lab.data.preprocessing import make_preprocessor
from ecod_lab.evaluation.metrics import ranking_metrics
from ecod_lab.models.ecod_background import ECODBackground

ARCHIVES = ROOT / "results/week2-phuc-review/unpacked"
OFFICIAL = ARCHIVES / "official/week2-background-main6-20261122"
HISTORICAL = ARCHIVES / "historical/week2-main6-v2"
MIN_CORRELATION = 0.70


def nearest_tail_pairs(train):
    """Select disjoint pairs by descending absolute train Pearson correlation."""
    if train.shape[1] < 2:
        return []
    corr = np.corrcoef(train, rowvar=False)
    j, k = np.triu_indices(train.shape[1], 1)
    candidates = sorted(
        ((int(a), int(b), float(corr[a, b])) for a, b in zip(j, k)
         if abs(corr[a, b]) >= MIN_CORRELATION),
        key=lambda row: (-abs(row[2]), row[0], row[1]),
    )
    used = set()
    pairs = []
    for a, b, rho in candidates:
        if a not in used and b not in used:
            pairs.append((a, b, rho))
            used.update((a, b))
    return pairs


def pair_scores(train, query):
    pairs = nearest_tail_pairs(train)
    if not pairs:
        return None, []
    terms = []
    for a, b, rho in pairs:
        sign = np.sign(rho)
        reference = np.sort(np.round(np.abs(train[:, a] - sign * train[:, b]), 12))
        residual = np.round(np.abs(query[:, a] - sign * query[:, b]), 12)
        n = len(reference)
        count_ge = n - np.searchsorted(reference, residual, side="left")
        terms.append(-np.log((1 + count_ge) / (1 + n)))
    return np.mean(terms, axis=0), pairs


def weight_controls(model, parts):
    # Matches ECODRatio and ECODNeutral from the archived fa3afd4 runner.
    neutral = np.full(model.n_features_in_, .5)
    a_weight = neutral
    if not model.weight_fallback_:
        left = model.mean_left_A_ + model._EPSILON
        right = model.mean_right_A_ + model._EPSILON
        a_weight = left / (left + right)
    return {name: (parts["left_scores"] * w + parts["right_scores"] * (1 - w)).sum(axis=1)
            for name, w in [("a_only", a_weight), ("neutral", neutral)]}


def random_axes(train, query, rank):
    # One fixed rotation per input dimension, chosen without the data or labels.
    rng = np.random.default_rng(20261122)
    d = train.shape[1]
    basis, upper = np.linalg.qr(rng.normal(size=(d, d)))
    basis = (basis * np.where(np.diag(upper) < 0, -1, 1))[:, :rank]
    mean = np.mean(train, axis=0)
    projected = (train - mean) @ basis
    scales = np.std(projected, axis=0, ddof=1)
    keep = scales > np.finfo(float).eps * max(train.shape) * scales.max()
    x = np.round(projected[:, keep] / scales[keep], 12)
    z = np.round(((query - mean) @ basis[:, keep]) / scales[keep], 12)
    return ECODBackground().fit(x).decision_function(z) / x.shape[1]


def score_views(train, query):
    """Both alternatives receive the same unchanged base score and a 50% block."""
    start = perf_counter()
    original_model = ECODBackground(reference_mode="train").fit(train)
    original_parts = original_model.explain(query)
    base = original_parts["scores"]
    base_seconds = perf_counter() - start
    d = train.shape[1]
    base_per_axis = base / d

    start = perf_counter()
    pair, pairs = pair_scores(train, query)
    with_pairs = base.copy() if pair is None else (base_per_axis + pair) / 2
    pair_seconds = perf_counter() - start

    start = perf_counter()
    pca = PCA(svd_solver="full").fit(train)
    threshold = pca.singular_values_[0] * max(train.shape) * np.finfo(float).eps
    keep = pca.singular_values_ > threshold
    # Standardize retained axes and round only at numerical precision so ties
    # do not depend on BLAS batching. Keep small, non-null variance axes.
    scales = pca.singular_values_[keep] / np.sqrt(len(train) - 1)
    pc_train = np.round(pca.transform(train)[:, keep] / scales, 12)
    pc_query = np.round(pca.transform(query)[:, keep] / scales, 12)
    pc_model = ECODBackground(reference_mode="train").fit(pc_train)
    pc_parts = pc_model.explain(pc_query)
    pc = pc_parts["scores"]
    pc_per_axis = pc / len(scales)
    with_pca = (base_per_axis + pc_per_axis) / 2
    pca_seconds = perf_counter() - start
    scores = {"background": base, "background_pairs": with_pairs,
              "background_pca": with_pca, "pca_view_only": pc_per_axis}
    if pair is not None:
        scores["pairs_view_only"] = pair
    # These attribution controls were added after examining the two initial
    # candidates. None changes their formula or enters their runtime.
    original_controls = weight_controls(original_model, original_parts)
    for key, pc_scores in weight_controls(pc_model, pc_parts).items():
        scores[key] = original_controls[key]
        scores[key + "_pca"] = (original_controls[key] / d + pc_scores / len(scales)) / 2
    scores["background_random"] = (base_per_axis + random_axes(train, query, len(scales))) / 2
    timings = {"background": base_seconds, "background_pairs": base_seconds + pair_seconds,
               "background_pca": base_seconds + pca_seconds}
    return scores, pairs, int(keep.sum()), timings


def archived(root, model, name, seed, ids, labels):
    folder = root / name / f"seed_{seed}" / model
    path = folder / "validation_scores.npz"
    meta = json.loads((folder / "run.json").read_text(encoding="utf-8"))
    if (meta["split"] != "validation" or meta["test_scored"]
            or sha256_file(path) != meta["scores_sha256"]):
        raise ValueError(f"Unexpected source or hash at {path}")
    with np.load(path, allow_pickle=False) as values:
        np.testing.assert_array_equal(ids, values["row_indices"])
        np.testing.assert_array_equal(labels, values["y_true"])
        return values["scores"].copy(), meta


def synthetic_check():
    # Both classes use exactly the same marginal values, paired differently.
    rng = np.random.default_rng(20261122)
    train_x = rng.normal(size=2000)
    train = np.column_stack([train_x, train_x + rng.normal(0, .12, len(train_x))])
    x = rng.normal(size=1000)
    y = x + rng.normal(0, .12, len(x))
    query = np.vstack([np.column_stack([x, y]), np.column_stack([x, y[rng.permutation(len(y))]])])
    labels = np.repeat([0, 1], len(x))
    prep = make_preprocessor()
    scores, pairs, _, _ = score_views(prep.fit_transform(train), prep.transform(query))
    result = {name: ranking_metrics(labels, values) for name, values in scores.items()}
    # Orthogonal train columns must yield the identical base for the pair variant.
    orthogonal = np.array([[-1, -1], [-1, 1], [1, -1], [1, 1]], dtype=float)
    control, used, _, _ = score_views(orthogonal, query[:25])
    np.testing.assert_array_equal(control["background_pairs"], control["background"])
    if used or len(pairs) != 1:
        raise AssertionError("Unexpected pair selection in the two mechanism checks")
    return result


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run(args):
    cfg = json.loads((ROOT / "experiments/week2-background-main6.json").read_text())
    rows = []
    fold_records = []
    args.output.mkdir(parents=True, exist_ok=True)
    for entry in cfg["datasets"]:
        name = entry["id"]
        data = load_dataset(name, ROOT / "data/raw")
        for seed in cfg["seeds"]:
            split_path = ROOT / "data/splits" / name / f"seed_{seed}.npz"
            with (np.load(split_path, allow_pickle=False) as split,
                  np.load(args.official / "splits" / name / split_path.name, allow_pickle=False) as orig):
                train_ids, ids = split["train"], split["validation"]
                np.testing.assert_array_equal(train_ids, orig["train"])
                np.testing.assert_array_equal(ids, orig["validation"])
            prep = make_preprocessor()
            train = prep.fit_transform(data.X[train_ids])
            query = prep.transform(data.X[ids])
            scores, pairs, axes, timings = score_views(train, query)
            labels = data.y[ids]
            base, meta = archived(args.official, "ecod-background-train", name, seed, ids, labels)
            np.testing.assert_allclose(scores["background"], base, rtol=1e-12, atol=1e-12)
            if meta["source_sha256"] != data.source_sha256:
                raise ValueError("Different source data")
            archived_metrics = ranking_metrics(labels, base)
            local_metrics = ranking_metrics(labels, scores["background"])
            for key in archived_metrics:
                np.testing.assert_allclose(local_metrics[key], archived_metrics[key], atol=1e-12, rtol=0)
            for label, folder, method in [("a_only", args.historical, "ecod-ratio-A"),
                                          ("neutral", args.historical, "ecod-neutral"),
                                          ("ecod_paper", args.official, "ecod-paper"),
                                          ("isolation_forest", args.official, "isolation-forest")]:
                values, other_meta = archived(folder, method, name, seed, ids, labels)
                if other_meta["split_content_sha256"] != meta["split_content_sha256"]:
                    raise ValueError("Control split differs from reference")
                if label in scores:
                    np.testing.assert_allclose(scores[label], values, rtol=1e-12, atol=1e-12)
                    np.testing.assert_allclose(list(ranking_metrics(labels, scores[label]).values()),
                                               list(ranking_metrics(labels, values).values()),
                                               rtol=0, atol=1e-12)
                scores[label] = values
            features = np.array(data.feature_names)[prep["nonconstant"].get_support()]
            fold_records.append({
                "dataset": name, "seed": seed, "n_train": len(train_ids),
                "n_validation": len(labels), "validation_positives": int(labels.sum()),
                "source_sha256": data.source_sha256, "split_content_sha256": meta["split_content_sha256"],
                "baseline_score_max_abs_diff": float(np.max(np.abs(scores["background"] - base))),
                "n_features": len(features), "n_pc": axes,
                "pairs": [[str(features[a]), str(features[b]), corr] for a, b, corr in pairs],
            })
            for method, values in scores.items():
                rows.append({"dataset": name, "seed": seed, "method": method,
                             **ranking_metrics(labels, values),
                             "fit_score_seconds_local": timings.get(method, "")})
            score_dir = args.output / "scores" / name
            score_dir.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(score_dir / f"seed_{seed}.npz", row_ids=ids, labels=labels, **scores)

    groups = defaultdict(list)
    for row in rows:
        groups[row["dataset"], row["method"]].append(row)
    grouped = []
    for (name, method), members in groups.items():
        averages = {"dataset": name, "method": method, "n_seeds": len(members)}
        for metric in ["ap", "roc_auc"]:
            values = [r[metric] for r in members]
            averages[metric] = np.mean(values)
            averages[metric + "_sd"] = np.std(values, ddof=1)
        grouped.append(averages)
    write_csv(args.output / "per-split.csv", rows)
    write_csv(args.output / "per-dataset.csv", grouped)
    evidence = {"sklearn": sklearn.__version__, "numpy": np.__version__, "scipy": scipy.__version__,
                "python": platform.python_version(), "platform": platform.platform(),
                "single_thread": True, "source_sha256": sha256_file(__file__),
                "pair_min_abs_pearson": MIN_CORRELATION, "mixture_each_block": .5,
                "attribution_controls_added_after_initial_pilot": ["a_only_pca", "neutral_pca", "background_random"],
                "random_rotation_seed": 20261122,
                "phase": "exploratory, Main6 validation only", "synthetic": synthetic_check(),
                "folds": fold_records}
    (args.output / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    for method in ["ecod_paper", "isolation_forest", "a_only", "background", "background_pairs",
                   "background_pca", "pca_view_only", "a_only_pca", "neutral", "neutral_pca",
                   "background_random"]:
        selection = [r for r in grouped if r["method"] == method]
        print(f"{method:20s} macro AP {np.mean([r['ap'] for r in selection]):.6f}"
              f"   macro AUC {np.mean([r['roc_auc'] for r in selection]):.6f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--official", type=Path, default=OFFICIAL)
    parser.add_argument("--historical", type=Path, default=HISTORICAL)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent)
    with threadpool_limits(limits=1):
        run(parser.parse_args())

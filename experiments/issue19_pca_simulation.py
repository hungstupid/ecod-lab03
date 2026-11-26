"""Issue #19: reproducible two-column PCA mechanism simulation.

This is a mechanism illustration, not a benchmark result.
Both detectors use the exact same train and test arrays for each seed.
Higher scores indicate more anomalous samples.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np
import sklearn
from sklearn.metrics import average_precision_score, roc_auc_score

from ecod_lab.models.ecod_background import ECODBackground
from ecod_lab.models.ecod_background_pca import ECODBackgroundPCA


SCENARIOS = ("dependence_break", "one_column_shift")
METHODS = ("ecod-background", "ecod-background-pca")


def make_correlated_samples(
    rng: np.random.Generator,
    n_samples: int,
    rho: float,
) -> np.ndarray:
    """Draw standard bivariate Gaussian samples with correlation rho."""
    covariance = np.array([[1.0, rho], [rho, 1.0]], dtype=float)
    return rng.multivariate_normal(np.zeros(2), covariance, size=n_samples)


def permute_second_column(
    X: np.ndarray,
    rng: np.random.Generator,
) -> np.ndarray:
    """Permute column 2 while preserving both columns' marginal values."""
    X = np.asarray(X, dtype=float)
    if X.ndim != 2 or X.shape[1] != 2:
        raise ValueError("X must have exactly two columns.")
    if len(X) < 2:
        raise ValueError("At least two rows are required for permutation.")

    result = X.copy()
    order = rng.permutation(len(result))
    # Avoid the trivial identity permutation.
    if np.array_equal(order, np.arange(len(result))):
        order = np.roll(order, 1)
    result[:, 1] = X[order, 1]
    return result


def make_scenario_data(
    rng: np.random.Generator,
    scenario: str,
    n_normal: int,
    n_anomaly: int,
    rho: float,
    shift: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Create normal and anomalous samples for one scenario."""
    if scenario not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario}")
    if n_normal < 2 or n_anomaly < 2:
        raise ValueError("n_normal and n_anomaly must both be at least 2.")

    normal = make_correlated_samples(rng, n_normal, rho)
    anomaly_source = make_correlated_samples(rng, n_anomaly, rho)

    if scenario == "dependence_break":
        # The anomaly group's second-column values are preserved exactly;
        # only their pairing with column 1 is changed.
        anomaly = permute_second_column(anomaly_source, rng)
    else:
        anomaly = anomaly_source.copy()
        anomaly[:, 0] += shift

    X = np.vstack((normal, anomaly))
    y = np.concatenate((
        np.zeros(n_normal, dtype=np.int8),
        np.ones(n_anomaly, dtype=np.int8),
    ))

    # Shuffle rows once; both methods receive this identical ordering.
    order = rng.permutation(len(y))
    return X[order], y[order]


def evaluate_seed(
    seed: int,
    scenario: str,
    n_train: int,
    n_normal: int,
    n_anomaly: int,
    rho: float,
    shift: float,
) -> tuple[list[dict], list[dict]]:
    """Fit both methods on identical training data and score identical queries."""
    rng = np.random.default_rng(seed)
    X_train = make_correlated_samples(rng, n_train, rho)
    X_test, y_test = make_scenario_data(
        rng, scenario, n_normal, n_anomaly, rho, shift
    )

    baseline = ECODBackground(reference_mode="train").fit(X_train)
    pca_model = ECODBackgroundPCA().fit(X_train)

    # Both methods see the exact same X_train and X_test.
    baseline_scores = np.asarray(
        baseline.decision_function(X_test), dtype=float
    ).reshape(-1)
    pca_details = pca_model.explain(X_test)
    pca_scores = np.asarray(pca_details["scores"], dtype=float).reshape(-1)

    if not (
        len(baseline_scores) == len(pca_scores) == len(y_test)
        and np.isfinite(baseline_scores).all()
        and np.isfinite(pca_scores).all()
    ):
        raise RuntimeError(f"Invalid score output for seed={seed}, {scenario=}.")

    summary_rows = []
    sample_rows = []

    method_outputs = (
        ("ecod-background", baseline_scores, None),
        ("ecod-background-pca", pca_scores, pca_details),
    )

    for method, scores, details in method_outputs:
        summary_rows.append({
            "scenario": scenario,
            "seed": seed,
            "method": method,
            "average_precision": float(average_precision_score(y_test, scores)),
            "roc_auc": float(roc_auc_score(y_test, scores)),
            "n_train": n_train,
            "n_normal": n_normal,
            "n_anomaly": n_anomaly,
            "rho": rho,
            "one_column_shift": shift if scenario == "one_column_shift" else "",
            "n_pca_components": (
                pca_model.n_components_ if details is not None else ""
            ),
        })

        for i, (label, score) in enumerate(zip(y_test, scores)):
            row = {
                "scenario": scenario,
                "seed": seed,
                "method": method,
                "row_index": i,
                "label": int(label),
                "score": float(score),
                "original_normalized_score": "",
                "pca_normalized_score": "",
            }
            if details is not None:
                row["original_normalized_score"] = float(
                    details["original_normalized"][i]
                )
                row["pca_normalized_score"] = float(
                    details["pca_normalized"][i]
                )
            sample_rows.append(row)

    return summary_rows, sample_rows


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"No rows to write: {path}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def parse_seeds(value: str) -> list[int]:
    try:
        seeds = [int(part.strip()) for part in value.split(",") if part.strip()]
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Seeds must be comma-separated integers.") from exc
    if not seeds or len(set(seeds)) != len(seeds):
        raise argparse.ArgumentTypeError("Provide unique, non-empty seeds.")
    return seeds


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=parse_seeds, default=parse_seeds("0,1,2,3,4,5,6,7,8,9"))
    parser.add_argument("--n-train", type=int, default=1000)
    parser.add_argument("--n-normal", type=int, default=450)
    parser.add_argument("--n-anomaly", type=int, default=50)
    parser.add_argument("--rho", type=float, default=0.95)
    parser.add_argument("--shift", type=float, default=5.0)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results/issue19-pca-simulation"),
    )
    args = parser.parse_args()

    if args.n_train < 3:
        parser.error("--n-train must be at least 3.")
    if not -0.999 < args.rho < 0.999:
        parser.error("--rho must be strictly between -0.999 and 0.999.")
    if args.shift <= 0:
        parser.error("--shift must be positive.")

    summary_rows: list[dict] = []
    sample_rows: list[dict] = []

    for scenario in SCENARIOS:
        for seed in args.seeds:
            summary, samples = evaluate_seed(
                seed=seed,
                scenario=scenario,
                n_train=args.n_train,
                n_normal=args.n_normal,
                n_anomaly=args.n_anomaly,
                rho=args.rho,
                shift=args.shift,
            )
            summary_rows.extend(summary)
            sample_rows.extend(samples)

    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "summary.csv", summary_rows)
    write_csv(args.output / "sample_scores.csv", sample_rows)

    metadata = {
        "purpose": "mechanism illustration; not a benchmark",
        "scenarios": {
            "dependence_break": (
                "Permute column 2 within the anomaly group; its marginal "
                "values are preserved while pairings with column 1 change."
            ),
            "one_column_shift": (
                "Shift column 1 of anomaly samples by the configured amount."
            ),
        },
        "methods": list(METHODS),
        "score_direction": "higher_is_more_anomalous",
        "reference_mode": "train",
        "same_train_and_test_arrays_per_seed_and_scenario": True,
        "seeds": args.seeds,
        "n_train": args.n_train,
        "n_normal": args.n_normal,
        "n_anomaly": args.n_anomaly,
        "rho": args.rho,
        "one_column_shift": args.shift,
        "numpy_version": np.__version__,
        "scikit_learn_version": sklearn.__version__,
        "outputs": ["summary.csv", "sample_scores.csv"],
    }
    (args.output / "metadata.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"Runs: {len(summary_rows)}")
    print(f"Summary: {args.output / 'summary.csv'}")
    print(f"Per-sample scores: {args.output / 'sample_scores.csv'}")
    print(f"Metadata: {args.output / 'metadata.json'}")
    print("Scope: mechanism illustration only; not a benchmark.")


if __name__ == "__main__":
    main()

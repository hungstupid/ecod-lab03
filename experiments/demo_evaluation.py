"""Offline synthetic demonstration of member 4's handoff, NOT a benchmark.

No final test is generated or scored. Deliberate tail inliers and central
anomalies demonstrate the distinction between ranking and semantic labels.
"""

import argparse
import platform
from pathlib import Path
from time import perf_counter

import matplotlib
import numpy as np
import scipy
import sklearn

from ecod_lab.evaluation.artifacts import file_sha256, git_state, write_run
from ecod_lab.models import ECODPaper
from ecod_lab.models.baselines import make_model


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results/demo-raw"))
    args = parser.parse_args(argv)
    script = Path(__file__).resolve()
    state = git_state(script.parents[1])
    source = state["git_commit"] or f"sha256:{file_sha256(script)}"
    if state["worktree_dirty"]:
        source += "+dirty"
    for seed in range(5):
        rng = np.random.default_rng(seed)
        train = rng.normal(size=(300, 2))
        # Same validation rows and labels for all four methods for this seed.
        validation = np.vstack([rng.normal(scale=0.5, size=(60, 2)),
                                [[8, 8], [-8, -8], [9, 9], [-9, -9], [0, 0], [0.1, 0.1]]])
        y = np.array([0] * 60 + [1, 1, 0, 0, 1, 1])
        for name in ("ecod", "iforest", "lof", "hbos"):
            model = ECODPaper() if name == "ecod" else make_model(name, **(
                {"random_state": seed} if name == "iforest" else {"use_pyod": False} if name == "hbos" else {}))
            start = perf_counter()
            model.fit(train)
            fit_seconds = perf_counter() - start
            start = perf_counter()
            scores = model.decision_function(validation)
            score_seconds = perf_counter() - start
            # Fixed quantile rule chosen before viewing validation labels.
            threshold = float(np.quantile(model.decision_function(train), 0.9))
            metadata = {
                "schema_version": 1, "is_demo": True, "dataset": "synthetic-demo",
                "dataset_source": "experiments/demo_evaluation.py; generated demonstration",
                "model": name, "seed": seed, "split": "validation", "protocol": "fixed_train",
                "split_id": f"synthetic-demo-v1-seed-{seed}", "score_direction": "higher",
                "source_commit": source,
                "backend": getattr(model, "backend_", "numpy" if name == "ecod" else "sklearn"),
                "params": getattr(model, "params", {}), "preprocessing": "none; numeric synthetic features",
                "hardware": platform.platform() + " / " + platform.machine(),
                "versions": {"python": platform.python_version(), "numpy": np.__version__,
                             "scipy": scipy.__version__, "sklearn": sklearn.__version__, "matplotlib": matplotlib.__version__},
                "fit_seconds": fit_seconds, "score_seconds": score_seconds,
                "threshold": threshold, "threshold_source": "train",
                "threshold_rule": "quantile(train_scores, 0.90); score >= threshold",
            }
            write_run(args.output / name / str(seed), metadata,
                      [f"seed{seed}-row{i}" for i in range(len(y))], y, scores,
                      features={"x__feature_1": validation[:, 0], "x__feature_2": validation[:, 1]})
    print(f"Wrote 20 SYNTHETIC DEMO validation runs to {args.output}")


if __name__ == "__main__":
    main()

"""Run the frozen HTRU2/PageBlocks evaluation and retain row-level scores."""

import argparse
import csv
import json
from hashlib import sha256
from pathlib import Path
from time import perf_counter
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
from sklearn.model_selection import train_test_split

from ecod_lab.data.benchmark import array_hash
from ecod_lab.data.datasets import sha256_file, sha256_source_file
from ecod_lab.data.preprocessing import make_preprocessor, preprocessing_state
from ecod_lab.evaluation.metrics import ranking_metrics
from ecod_lab.models import ECODBackground, ECODBackgroundPCA, ECODPaper
from experiments.run_validation import environment


ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "experiments/week4-pca-plan.json"
PLAN_SHA256 = "27bdc2097ef12a46f2f628a7425f1737ce90bf5e653e2670241e7947e6a657f9"
METHODS = ("paper", "background", "pca", "pca_only")


def load_split(entry, partition, data_dir, download):
    path = data_dir / entry["file"]
    if not path.exists() and download:
        with urlopen(entry["source_url"], timeout=90) as response:
            payload = response.read()
        if sha256(payload).hexdigest() != entry["sha256"]:
            raise ValueError(f"{entry['id']}: source checksum differs")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(payload)
    if sha256_file(path) != entry["sha256"]:
        raise ValueError(f"{entry['id']}: source checksum differs")
    if "member" in entry:
        with ZipFile(path) as archive:
            member = archive.read(entry["member"])
        if sha256(member).hexdigest() != entry["member_sha256"]:
            raise ValueError(f"{entry['id']}: CSV checksum differs")
        table = np.loadtxt(member.decode("ascii").splitlines(), delimiter=",")
        X, y = table[:, :-1], table[:, -1]
    else:
        with np.load(path, allow_pickle=False) as dataset:
            X, y = dataset["X"], dataset["y"].reshape(-1)
    if (list(X.shape) != entry["shape"] or not np.isfinite(X).all()
            or np.any(np.ptp(X, axis=0) == 0) or y.shape != (len(X),)
            or not np.isin(y, (0, 1)).all() or y.sum() != entry["positives"]
            or len(np.unique(X, axis=0)) != len(X)):
        raise ValueError(f"{entry['id']}: invalid snapshot contents")
    y = y.astype(np.int64)
    rows = np.arange(len(y), dtype=np.int64)
    train, evaluation = train_test_split(
        rows, test_size=partition["evaluation_fraction"],
        random_state=partition["random_state"], stratify=y,
    )
    train, evaluation = np.sort(train), np.sort(evaluation)
    if (array_hash(X, y, rows) != entry["content_sha256"]
            or array_hash(train, evaluation) != entry["split_sha256"]
            or np.intersect1d(train, evaluation).size
            or len(np.union1d(train, evaluation)) != len(rows)
            or any(len(np.unique(y[part])) != 2 for part in (train, evaluation))):
        raise ValueError(f"{entry['id']}: dataset or split differs from the plan")
    return X, y, train, evaluation


def evaluate(X, train, evaluation, plan):
    preprocess = make_preprocessor()
    X_train = preprocess.fit_transform(X[train])
    X_eval = preprocess.transform(X[evaluation])
    models = {
        "paper": ECODPaper(),
        "background": ECODBackground(**plan["models"]["comparison"]["parameters"]),
        "pca": ECODBackgroundPCA(**plan["models"]["candidate"]["parameters"]),
    }
    timings, scores = {}, {}
    for name, model in models.items():
        start = perf_counter()
        model.fit(X_train)
        fitted = perf_counter()
        details = model.explain(X_eval) if name == "pca" else None
        scores[name] = details["scores"] if details is not None else model.decision_function(X_eval)
        timings[name] = {"fit_seconds": fitted - start, "score_seconds": perf_counter() - fitted}
    pca = models["pca"]
    np.testing.assert_allclose(details["original_scores"], scores["background"], rtol=0, atol=1e-12)
    scores["pca_only"] = details["pca_normalized"]
    state = {
        "preprocessing": preprocessing_state(preprocess),
        "n_features": pca.n_features_in_, "pca_rank": pca.n_components_,
        "pca_threshold": pca.rank_threshold_, "pca_scales": pca.pca_scales_.tolist(),
        "pca_components": pca.components_.tolist(), "pca_mean": pca.pca_.mean_.tolist(),
        "original_weights_left": pca.original_model_.weights_left_.tolist(),
        "pca_weights_left": pca.pca_model_.weights_left_.tolist(),
        "original_group_counts": pca.original_model_.group_counts_,
        "pca_group_counts": pca.pca_model_.group_counts_,
        "seconds": timings,
    }
    return scores, state


def run(data_dir, output, download):
    if sha256_source_file(PLAN) != PLAN_SHA256:
        raise ValueError("Week 4 plan differs from its frozen contents")
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    lock = json.loads((ROOT / "experiments/week2-lock.json").read_text(encoding="utf-8"))
    actual = environment()
    if actual["packages"] != lock["environment"]["packages"]:
        raise ValueError("Use the dependencies in requirements-week2.lock without optional PyOD")
    paths = [Path(__file__).relative_to(ROOT), Path("experiments/run_validation.py"),
             Path("src/ecod_lab/data/benchmark.py")]
    models = Path("src/ecod_lab/models")
    pins = {path.as_posix(): lock["code_hashes"][path.as_posix()] for path in (
        models / "ecod_paper.py", models / "ecod_background.py",
        Path("src/ecod_lab/data/preprocessing.py"), Path("src/ecod_lab/evaluation/metrics.py"),
    )}
    pins[(models / "ecod_background_pca.py").as_posix()] = plan["models"]["candidate"]["source_sha256"]
    for path, digest in pins.items():
        if sha256_source_file(ROOT / path) != digest:
            raise ValueError(f"Frozen Week 4 source differs: {path}")
    provenance = {
        "plan_sha256_lf": PLAN_SHA256, "environment": actual,
        "source_hashes_lf": {**pins, **{path.as_posix(): sha256_source_file(ROOT / path) for path in paths}},
        "datasets": {}, "confirmation": {},
    }
    datasets = [(entry, load_split(entry, plan["partition"], data_dir, download))
                for entry in plan["datasets"]]
    output.mkdir(parents=True, exist_ok=False)
    rows, gains, score_paths = [], [], []
    for entry, (X, y, train, evaluation) in datasets:
        name = entry["id"]
        labels = y[evaluation]
        scores, state = evaluate(X, train, evaluation, plan)
        scores_path = output / f"{name}-scores.csv"
        score_paths.append(scores_path)
        with scores_path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(("row_id", "y_true", *METHODS))
            writer.writerows(zip(evaluation, labels, *(scores[key] for key in METHODS)))
        metrics = {key: ranking_metrics(labels, values) for key, values in scores.items()}
        rows.extend({"dataset": name, "method": key, **metrics[key]} for key in METHODS)
        gains.append(metrics["pca"][plan["primary_metric"]] - metrics["background"][plan["primary_metric"]])
        provenance["datasets"][name] = {
            "snapshot": entry, "n_train": len(train), "n_eval": len(evaluation),
            "train_positives": int(y[train].sum()), "eval_positives": int(labels.sum()),
            "train_ids": "Complement of row_id in the score file, in increasing source order",
            **state,
        }
    mean_gain = float(np.mean(gains))
    minimum = plan["min_mean_ap_gain"]
    provenance["confirmation"] = {
        "delta_ap": dict(zip(provenance["datasets"], gains)),
        "mean_delta_ap": mean_gain, "min_mean_delta_ap": minimum,
        "passes": all(gain > 0 for gain in gains) and mean_gain >= minimum,
    }
    summary = output / "summary.csv"
    with summary.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    metadata = output / "provenance.json"
    metadata.write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    (output / "SHA256SUMS").write_text(
        "".join(f"{sha256_file(path)}  {path.name}\n" for path in (*score_paths, summary, metadata)),
        encoding="utf-8",
    )
    print(json.dumps(provenance["confirmation"], indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data/week4"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    run(args.data_dir, args.output, args.download)

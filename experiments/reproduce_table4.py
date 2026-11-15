"""Đánh giá tương đương Bảng 4 (ROC-AUC) của paper ECOD (arXiv:2201.00382v3).

Thiết kế: chỉ dùng phần dữ liệu NGOÀI test cố định (train + validation của
các lần chia hiện có); mỗi lần chia ngẫu nhiên có phân tầng 60% train /
40% đánh giá; 10 lần; tham số mặc định; không chọn gì theo kết quả.
Script này KHÔNG đọc hay chấm điểm test cố định (seed 2026).
Không phải tái hiện y hệt paper: xem bảng khác biệt trong docs.
"""
import argparse
import csv
import importlib
import json
import platform
import subprocess
import time
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

# Phần dữ liệu ngoài test cố định = 80% số dòng (test 20%, seed 2026 theo protocol nhóm).
POOL_FRACTION = 0.8
DATASETS = ["breastw", "cardio", "ionosphere", "mammography", "satimage-2"]

# Bảng 4 paper ECOD, ROC-AUC: chấm trên 40% test, trung bình 10 lần chạy.
PAPER_ROC = {
    "breastw": {"ECOD": 0.994, "IForest": 0.987, "HBOS": 0.983, "LOF": 0.47},
    "cardio": {"ECOD": 0.897, "IForest": 0.923, "HBOS": 0.835, "LOF": 0.574},
    "ionosphere": {"ECOD": 0.831, "IForest": 0.847, "HBOS": 0.561, "LOF": 0.875},
    "mammography": {"ECOD": 0.894, "IForest": 0.86, "HBOS": 0.834, "LOF": 0.729},
    "satimage-2": {"ECOD": 0.985, "IForest": 0.995, "HBOS": 0.98, "LOF": 0.458},
}
PAPER_COLUMN = {"ecod-paper": "ECOD", "ecod-pyod": "ECOD",
                "isolation-forest": "IForest", "hbos": "HBOS", "lof": "LOF"}

MODELS = [
    {"name": "ecod-paper", "factory": "ecod_lab.models:ECODPaper",
     "parameters": {}, "seed_parameter": None},
    {"name": "ecod-pyod", "factory": "pyod.models.ecod:ECOD",
     "parameters": {}, "seed_parameter": None},
    {"name": "isolation-forest", "factory": "ecod_lab.models.baselines:IForestBaseline",
     "parameters": {"n_estimators": 100, "max_samples": "auto"},
     "seed_parameter": "random_state"},
    {"name": "lof", "factory": "ecod_lab.models.baselines:LOFBaseline",
     "parameters": {"n_neighbors": 20}, "seed_parameter": None},
    {"name": "hbos", "factory": "ecod_lab.models.baselines:HBOSBaseline",
     "parameters": {"n_bins": 10, "alpha": 0.1, "tol": 0.5, "use_pyod": True},
     "seed_parameter": None},
]

CSV_FIELDS = ["dataset", "trial", "model", "status", "roc_auc", "fit_seconds",
              "score_seconds", "n_train", "n_eval", "n_anomaly_eval", "backend",
              "effective_parameters", "error"]


def load_callable(spec):
    module_name, attribute = spec.split(":", 1)
    return getattr(importlib.import_module(module_name), attribute)


def split_trial(y_pool, trial, train_fraction):
    """Chia phân tầng trong pool; seed = số thứ tự lần chạy."""
    return train_test_split(np.arange(len(y_pool)), train_size=train_fraction,
                            stratify=y_pool, random_state=trial)


def run_dataset(name, X, y, pool, models, trials, train_fraction,
                make_preprocessor, out_dir):
    records = []
    X_pool, y_pool = X[pool], y[pool]
    for trial in range(trials):
        train_idx, eval_idx = split_trial(y_pool, trial, train_fraction)
        X_train, X_eval, y_eval = X_pool[train_idx], X_pool[eval_idx], y_pool[eval_idx]
        if make_preprocessor is not None:
            preprocess = make_preprocessor()  # chỉ fit trên train
            X_train = preprocess.fit_transform(X_train)
            X_eval = preprocess.transform(X_eval)
        for cfg in models:
            record = {"dataset": name, "trial": trial, "model": cfg["name"],
                      "status": "error", "n_train": len(train_idx),
                      "n_eval": len(eval_idx), "n_anomaly_eval": int(y_eval.sum())}
            try:
                params = dict(cfg["parameters"])
                if cfg.get("seed_parameter"):
                    params[cfg["seed_parameter"]] = trial
                record["effective_parameters"] = json.dumps(params, sort_keys=True)
                model = load_callable(cfg["factory"])(**params)
                start = time.perf_counter()
                model.fit(X_train.copy())  # không có nhãn, không có dòng đánh giá
                record["fit_seconds"] = time.perf_counter() - start
                start = time.perf_counter()
                scores = np.asarray(model.decision_function(X_eval.copy()), dtype=np.float64)
                record["score_seconds"] = time.perf_counter() - start
                if scores.shape != (len(eval_idx),) or not np.isfinite(scores).all():
                    raise ValueError("decision_function phải trả một điểm hữu hạn cho mỗi dòng")
                record["roc_auc"] = float(roc_auc_score(y_eval, scores))
                record["backend"] = getattr(model, "backend_", "")
                directory = Path(out_dir) / "scores" / name / f"trial_{trial}"
                directory.mkdir(parents=True, exist_ok=True)
                np.savez_compressed(directory / f"{cfg['name']}.npz", scores=scores,
                                    y_true=y_eval, row_indices=pool[eval_idx])
                record["status"] = "ok"
            except Exception as exc:
                record["error"] = f"{type(exc).__name__}: {exc}"
            records.append(record)
    return records


def summarise(records):
    groups = {}
    for r in records:
        if r["status"] == "ok":
            groups.setdefault((r["dataset"], r["model"]), []).append(r["roc_auc"])
    return {key: (float(np.mean(v)), float(np.std(v, ddof=1)) if len(v) > 1 else float("nan"), len(v))
            for key, v in groups.items()}


def comparison_markdown(summary, trials, train_fraction):
    lines = [
        "# Đối chiếu tương đương với Bảng 4 của paper ECOD (ROC-AUC)", "",
        "- Paper: chấm trên 40% test, trung bình 10 lần chạy (arXiv:2201.00382v3, Bảng 4).",
        f"- Nhóm: {trials} lần chia phân tầng {int(train_fraction * 100)}/{int(round((1 - train_fraction) * 100))} "
        f"trong phần dữ liệu ngoài test cố định (pool = {POOL_FRACTION:.0%} số dòng, nên train ≈ "
        f"{train_fraction * POOL_FRACTION:.0%} và đánh giá ≈ {(1 - train_fraction) * POOL_FRACTION:.0%} "
        "tổng số dòng); tham số mặc định; trung bình ± độ lệch chuẩn mẫu.",
        "- Δ = nhóm − paper, chỉ để mô tả, không phải kiểm định thống kê.",
        "- Hai bên khác protocol (tập chấm, tiền xử lý, cách chia); xem phần giới hạn trong báo cáo.", "",
        "| Dataset | Mô hình | Paper | Nhóm (TB ± std) | Δ | Số lần |",
        "|---|---|---:|---:|---:|---:|"]
    for (dataset, model), (mean, std, count) in sorted(summary.items()):
        paper = PAPER_ROC.get(dataset, {}).get(PAPER_COLUMN.get(model, ""))
        paper_text = f"{paper:.3f}" if paper is not None else "n/a"
        delta = f"{mean - paper:+.3f}" if paper is not None else "n/a"
        std_text = f"{std:.3f}" if std == std else "n/a"
        lines.append(f"| {dataset} | {model} | {paper_text} | {mean:.3f} ± {std_text} | {delta} | {count} |")
    return "\n".join(lines) + "\n"


def versions():
    out = {"python": platform.python_version()}
    for name in ("numpy", "scipy", "scikit-learn", "pyod"):
        try:
            out[name] = version(name)
        except PackageNotFoundError:
            out[name] = None
    return out


def git_state(root):
    try:
        head = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
        dirty = bool(subprocess.check_output(["git", "-C", str(root), "status", "--porcelain"], text=True).strip())
        return {"git_commit": head, "worktree_dirty": dirty}
    except Exception:
        return {"git_commit": None, "worktree_dirty": None}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--datasets", nargs="+", choices=DATASETS, default=DATASETS)
    parser.add_argument("--models", nargs="+", help="Tập con tên mô hình trong MODELS")
    parser.add_argument("--trials", type=int, default=10)
    parser.add_argument("--train-fraction", type=float, default=0.6)
    parser.add_argument("--preprocess", choices=["repo", "none"], default="repo",
                        help="repo = bộ tiền xử lý của nhóm (fit trên train); none = dữ liệu thô")
    parser.add_argument("--output", type=Path, required=True, help="Thư mục MỚI")
    args = parser.parse_args(argv)

    from ecod_lab.data.datasets import load_dataset
    from ecod_lab.data.preprocessing import make_preprocessor
    from ecod_lab.data.splits import SPLIT_SEEDS, load_split

    models = [m for m in MODELS if not args.models or m["name"] in args.models]
    args.output.mkdir(parents=True, exist_ok=False)
    records, pools = [], {}
    for name in args.datasets:
        dataset = load_dataset(name, args.data_dir / "raw")
        pool_sets = []
        for seed in SPLIT_SEEDS:
            split, _ = load_split(dataset, args.data_dir / "splits", seed)
            pool_sets.append(np.sort(np.concatenate([split["train"], split["validation"]])))
            if "test" in split and np.intersect1d(pool_sets[-1], split["test"]).size:
                raise RuntimeError("pool giao với test cố định")
        if any(not np.array_equal(pool_sets[0], p) for p in pool_sets[1:]):
            raise RuntimeError("pool khác nhau giữa các lần chia: test không cố định như giả định")
        pool = pool_sets[0]
        pools[name] = int(len(pool))
        records += run_dataset(name, dataset.X, dataset.y, pool, models, args.trials,
                               args.train_fraction,
                               make_preprocessor if args.preprocess == "repo" else None,
                               args.output)
    with open(args.output / "trials.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(records)
    summary = summarise(records)
    (args.output / "comparison.md").write_text(
        comparison_markdown(summary, args.trials, args.train_fraction), encoding="utf-8")
    root = Path(__file__).resolve().parents[1]
    (args.output / "run.json").write_text(json.dumps({
        "protocol": "equivalent_to_paper_table4_pool_only", "test_scored": False,
        "args": {k: str(v) for k, v in vars(args).items()}, "pool_sizes": pools,
        "models": models, "environment": versions(), "code": git_state(root)}, indent=2) + "\n",
        encoding="utf-8")
    errors = [r for r in records if r["status"] != "ok"]
    print(json.dumps({"output": str(args.output), "runs": len(records), "errors": len(errors),
                      "test_scored": False}))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())

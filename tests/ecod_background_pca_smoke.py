"""Run one Extended30 validation split without scoring the held-out test."""

import argparse
import json
from pathlib import Path
import sys
import time
import tracemalloc

import numpy as np
import sklearn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))
from week2 import fold  # noqa: E402
from ecod_lab.data.benchmark import load_entry  # noqa: E402
from ecod_lab.data.preprocessing import make_preprocessor  # noqa: E402
from ecod_lab.models import ECODBackgroundPCA  # noqa: E402


def windows_peak_working_set_mb():
    """Peak process working set on Windows; unavailable on other platforms."""
    if sys.platform != "win32":
        return None
    import ctypes
    from ctypes import wintypes

    class ProcessMemoryCounters(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [
            (name, ctypes.c_size_t) for name in (
                "PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
                "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage",
                "PagefileUsage", "PeakPagefileUsage")]

    counters = ProcessMemoryCounters()
    counters.cb = ctypes.sizeof(counters)
    get_process = ctypes.windll.kernel32.GetCurrentProcess
    get_process.restype = wintypes.HANDLE
    get_memory = ctypes.windll.psapi.GetProcessMemoryInfo
    get_memory.argtypes = [wintypes.HANDLE, ctypes.POINTER(ProcessMemoryCounters), wintypes.DWORD]
    if not get_memory(get_process(), ctypes.byref(counters), counters.cb):
        return None
    return counters.PeakWorkingSetSize / (1024 ** 2)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--dataset", default="odds-arrhythmia")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "experiments/extended30-manifest.json").read_text(encoding="utf-8"))
    entry = next((item for item in manifest["datasets"] if item["id"] == args.dataset), None)
    if entry is None:
        parser.error("dataset is not an Extended30 entry")
    dataset, ids = load_entry(entry, args.data_dir, download=args.download)
    split = fold(entry, dataset, ids, args.seed, args.data_dir)
    tracemalloc.start()
    start = time.perf_counter()
    preprocessor = make_preprocessor()
    train = preprocessor.fit_transform(dataset.X[split["train"]])
    validation = preprocessor.transform(dataset.X[split["validation"]])
    preprocessing_seconds = time.perf_counter() - start
    start = time.perf_counter()
    model = ECODBackgroundPCA().fit(train)
    fit_seconds = time.perf_counter() - start
    start = time.perf_counter()
    scores = model.decision_function(validation)
    score_seconds = time.perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    if scores.shape != (len(validation),) or not np.isfinite(scores).all():
        raise RuntimeError("Invalid validation scores")
    print(json.dumps({
        "dataset": args.dataset, "source_shape": list(dataset.X.shape), "seed": args.seed,
        "train_shape_after_preprocessing": list(train.shape), "validation_rows": len(validation),
        "test_scored": False, "pca_solver": "full", "retained_axes": model.n_components_,
        "rank_threshold": model.rank_threshold_, "round_decimals": 12,
        "reference_mode": "train", "branch_weights": [0.5, 0.5],
        "preprocessing_seconds": preprocessing_seconds, "fit_seconds": fit_seconds,
        "score_seconds": score_seconds, "python_traced_peak_mb": peak / (1024 ** 2),
        "windows_process_peak_working_set_mb": windows_peak_working_set_mb(),
        "numpy": np.__version__, "scikit_learn": sklearn.__version__,
        "python": sys.version.split()[0], "source_sha256": dataset.source_sha256,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

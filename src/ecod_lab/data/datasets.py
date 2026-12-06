"""Pinned public data sources; labels are never appended to detector inputs."""

import csv
from dataclasses import dataclass
import hashlib
import io
from pathlib import Path
import urllib.request
import zipfile

import numpy as np
from scipy.io import loadmat


PYOD_DATA = (
    "https://raw.githubusercontent.com/yzhao062/pyod/"
    "bd110115c680d29561dd7e05d8f4b7af4f3512f7/notebooks/data/"
)
ADBENCH_DATA = (
    "https://raw.githubusercontent.com/Minqi824/ADBench/"
    "3dac8221081e190f157d78e93bfa8867f90d0965/adbench/datasets/Classical/"
)
AI4I_FEATURES = (
    "Air temperature [K]", "Process temperature [K]", "Rotational speed [rpm]",
    "Torque [Nm]", "Tool wear [min]",
)
# Names, dimensions and anomaly counts refer to these exact source artifacts.
SOURCES = {
    "breastw": {
        "url": ADBENCH_DATA + "4_breastw.npz", "filename": "breastw.npz",
        "sha256": "4f37ce07dbc25ddad8178fdc6d664ab46d2d0000ee28c2787c3c7ff3c03ef9f6",
        "shape": (683, 9), "anomalies": 239,
    },
    "cardio": {
        "url": PYOD_DATA + "cardio.mat", "filename": "cardio.mat",
        "sha256": "5e568b6a73711012c481fa6cc984ab9c68e9a4fa44d6aeb3b43efa381c3f695b",
        "shape": (1831, 21), "anomalies": 176,
    },
    "mammography": {
        "url": ADBENCH_DATA + "23_mammography.npz", "filename": "mammography.npz",
        "sha256": "a0308ac9712d78321073b1c2dc98dc37665c0f35c1cc33019416fe8f8d7de7ea",
        "shape": (11183, 6), "anomalies": 260,
    },
    "satimage-2": {
        "url": PYOD_DATA + "satimage-2.mat", "filename": "satimage-2.mat",
        "sha256": "95c37a07cea2cb201f6900d14f521510e10b6b2f0074c06ac46d3157440ec67b",
        "shape": (5803, 36), "anomalies": 71,
    },
    "ionosphere": {
        "url": PYOD_DATA + "ionosphere.mat", "filename": "ionosphere.mat",
        "sha256": "8ac5dfa6f47db4acdfe10615489b7f7dd015d79d5b381ce641e72baca3cfefb0",
        "shape": (351, 33), "anomalies": 126,
    },
    "ai4i": {
        "url": "https://archive.ics.uci.edu/static/public/601/ai4i+2020+predictive+maintenance+dataset.zip",
        "filename": "ai4i.zip",
        "sha256": "f601f14294bcf190f9d720676b7f0aea46a26cde9ab8ebc7b4f8174d9d26b252",
        "shape": (10000, 5), "anomalies": 339,
    },
}


@dataclass(frozen=True)
class Dataset:
    name: str
    X: np.ndarray
    y: np.ndarray
    feature_names: tuple[str, ...]
    source_sha256: str

    def summary(self):
        missing = np.isnan(self.X).sum(axis=0)
        # Inventory only: feature selection for experiments is fit on train.
        constant = [j for j in range(self.X.shape[1])
                    if len(np.unique(self.X[~np.isnan(self.X[:, j]), j])) == 1]
        return {
            "dataset": self.name, "source": SOURCES[self.name],
            "n_rows": len(self.y), "n_features": self.X.shape[1],
            "feature_names": list(self.feature_names),
            "label_counts": {str(k): int(np.sum(self.y == k)) for k in (0, 1)},
            "anomaly_fraction": float(self.y.mean()),
            "missing_per_feature": missing.tolist(),
            "constant_feature_indices": constant,
            "row_index": "zero-based source row order; no sorting, filtering or resampling",
        }


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sha256_source_file(path):
    """Hash Python source after canonicalizing CRLF and CR to LF."""
    source = Path(path).read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(source).hexdigest()


def download_dataset(name, raw_dir):
    """Download only a registered HTTPS artifact and verify its pinned digest."""
    source = SOURCES[name]
    path = Path(raw_dir) / source["filename"]
    if path.exists():
        if sha256_file(path) != source["sha256"]:
            raise ValueError(f"{path}: checksum mismatch; existing file left untouched")
        return path
    with urllib.request.urlopen(source["url"], timeout=60) as response:
        content = response.read(64 * 1024 * 1024 + 1)
    if hashlib.sha256(content).hexdigest() != source["sha256"]:
        raise ValueError(f"{name}: downloaded artifact does not match pinned SHA-256")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as output:
        output.write(content)
    return path


def read_ai4i_csv(content):
    """Explicit allowlist: excludes IDs, Type and all failure-cause targets."""
    rows = list(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))))
    X = np.array([[float(row[column]) for column in AI4I_FEATURES]
                  for row in rows], dtype=np.float64)
    y = np.array([int(row["Machine failure"]) for row in rows])
    return X, y, AI4I_FEATURES


def validate_arrays(X, y, name):
    """Validate source arrays before label casting, preserving missing features."""
    X, y = np.asarray(X), np.asarray(y)
    if np.iscomplexobj(X):
        raise ValueError(f"{name}: complex features are unsupported")
    X = X.astype(np.float64, copy=False)
    if X.ndim != 2 or not X.size or np.isinf(X).any():
        raise ValueError(f"{name}: expected a nonempty feature matrix without infinity")
    if y.ndim == 2 and 1 in y.shape:
        y = y.reshape(-1)
    if y.shape != (len(X),) or y.dtype.kind not in "biuf" or not np.isin(y, (0, 1)).all():
        raise ValueError(f"{name}: expected exactly one binary label per row")
    return X, y.astype(np.int64)


def load_dataset(name, raw_dir):
    source = SOURCES[name]
    path = Path(raw_dir) / source["filename"]
    if sha256_file(path) != source["sha256"]:
        raise ValueError(f"{path}: checksum mismatch")
    if name == "ai4i":
        with zipfile.ZipFile(path) as archive:
            X, y, features = read_ai4i_csv(archive.read("ai4i2020.csv"))
    else:
        if path.suffix == ".npz":
            with np.load(path, allow_pickle=False) as arrays:
                X, y = arrays["X"].copy(), arrays["y"].copy()
        else:
            arrays = loadmat(path)
            X, y = arrays["X"], arrays["y"]
    X, y = validate_arrays(X, y, name)
    if X.shape != source["shape"]:
        raise ValueError(f"{name}: unexpected feature matrix dimensions")
    if name != "ai4i":
        features = tuple(f"feature_{j}" for j in range(X.shape[1]))
    if np.sum(y == 1) != source["anomalies"]:
        raise ValueError(f"{name}: unexpected anomaly count")
    return Dataset(name, X, y, features, source["sha256"])

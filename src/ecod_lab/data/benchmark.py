"""Pinned Table-I entry loader; keeps published versions distinct and visible."""

import hashlib
import io
from pathlib import Path
import tarfile
import urllib.request

import numpy as np
from scipy.io import arff, loadmat

from .datasets import Dataset, load_dataset, sha256_file


def array_hash(*arrays):
    digest = hashlib.sha256()
    for array in arrays:
        array = np.asarray(array)
        canonical = array.astype("<f8" if array.dtype.kind == "f" else "<i8")
        digest.update(str(canonical.shape).encode() + b"\0" + canonical.tobytes())
    return digest.hexdigest()


def artifact(source, root, download=False):
    path = Path(root) / "extended/raw" / source["filename"]
    if not path.exists() and download:
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(source["url"], timeout=90) as response:
            content = response.read()
        if hashlib.sha256(content).hexdigest() != source["sha256"]:
            raise ValueError("Downloaded source checksum differs")
        with path.open("xb") as output:
            output.write(content)
    if sha256_file(path) != source["sha256"]:
        raise ValueError(f"Source checksum differs: {path}")
    return path


def load_entry(entry, root, download=False):
    file_format = entry["format"]
    if file_format not in {"week1", "arff_tar", "mat", "npz"}:
        raise ValueError(f"{entry['id']}: unsupported format {file_format!r}")
    if file_format == "week1":
        data = load_dataset(entry["base_name"], Path(root) / "raw")
        X, y, features = data.X, data.y, data.feature_names
        source_hash = data.source_sha256
    else:
        path = artifact(entry["source"], root, download)
        source_hash = entry["source"]["sha256"]
        if file_format == "arff_tar":
            cache = Path(root) / "extended/raw/members" / (entry["id"] + ".arff")
            if cache.exists():
                content = cache.read_bytes()
            else:
                with tarfile.open(path) as archive:
                    content = archive.extractfile(entry["member"]).read()
            source_hash = hashlib.sha256(content).hexdigest()
            if source_hash != entry["member_sha256"]:
                raise ValueError("ARFF member checksum differs")
            if not cache.exists():
                cache.parent.mkdir(parents=True, exist_ok=True)
                cache.write_bytes(content)
            records, _ = arff.loadarff(io.StringIO(content.decode("utf-8")))
            target = next(name for name in records.dtype.names if name.lower() == "outlier")
            features = tuple(name for name in records.dtype.names if name.lower() not in ("id", "outlier"))
            X = np.column_stack([records[name].astype(float) for name in features])
            labels = records[target].astype(str)
            if not np.isin(labels, ["yes", "no"]).all():
                raise ValueError("Unexpected ARFF outlier labels")
            y = (labels == "yes").astype(int)
        else:
            if file_format == "mat":
                arrays = loadmat(path)
                X, y = arrays["X"], arrays["y"]
            else:
                with np.load(path, allow_pickle=False) as arrays:
                    X, y = arrays["X"], arrays["y"]
    y = np.asarray(y)
    if y.ndim == 2 and 1 in y.shape:
        y = y.reshape(-1)
    if np.iscomplexobj(X):
        raise ValueError(f"{entry['id']}: complex features are unsupported")
    X = np.asarray(X, dtype=float)
    if X.ndim != 2 or not X.size or np.isinf(X).any():
        raise ValueError(f"{entry['id']}: expected a nonempty feature matrix without infinity")
    if y.shape != (len(X),) or y.dtype.kind not in "biuf" or not np.isin(y, [0, 1]).all():
        raise ValueError(f"{entry['id']}: expected exactly one binary label per row")
    y = y.astype(np.int64)
    if file_format in {"mat", "npz"}:
        features = tuple(f"feature_{j}" for j in range(X.shape[1]))
    ids = np.arange(len(y), dtype=np.int64)
    if "source_shape" in entry and list(X.shape) != entry["source_shape"]:
        raise ValueError("Original source dimensions differ")
    selection = entry.get("sampling", {})
    if selection.get("max_rows") and len(y) > selection["max_rows"]:
        positions = np.sort(np.random.default_rng(selection["seed"]).choice(
            len(y), selection["max_rows"], replace=False))
        X, y, ids = X[positions], y[positions], ids[positions]
    if "shape" in entry and list(X.shape) != entry["shape"]:
        raise ValueError("Pinned dataset dimensions differ")
    if "anomalies" in entry and int(y.sum()) != entry["anomalies"]:
        raise ValueError("Pinned label counts differ")
    if "content_sha256" in entry and array_hash(X, y, ids) != entry["content_sha256"]:
        raise ValueError("Prepared data content differs")
    return Dataset(entry["id"], X, y, features, source_hash), ids

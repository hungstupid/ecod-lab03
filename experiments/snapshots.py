"""The units of comparison are snapshots. Five belong to both suites."""

from pathlib import Path
import json
import hashlib
from zipfile import ZipFile
import numpy as np
from ecod_lab.data.datasets import (
    SOURCES,
    load_dataset,
    download_dataset,
    validate_arrays,
)
from ecod_lab.data.benchmark import load_entry, array_hash, artifact

HERE = Path(__file__).parent
EXT = {
    a["id"]: a
    for a in json.loads((HERE / "extended30-manifest.json").read_text())["datasets"]
}
EXTRA = {a["id"]: a for a in json.loads((HERE / "additional.json").read_text())}
R1 = tuple(k for k, a in EXT.items() if a["format"] == "week1")
MAIN = (*R1, "ai4i")
SUITES = {"Main6": MAIN, "Extended30": tuple(EXT), "Additional": tuple(EXTRA)}
REAL = (*EXT, "ai4i", *EXTRA)


def load(name, root=Path("data"), download=False):
    if name in EXTRA:
        a = EXTRA[name]
        path = artifact(
            dict(url=a["source_url"], filename=a["file"], sha256=a["sha256"]),
            root,
            download,
        )
        if "member" in a:
            with ZipFile(path) as z:
                raw = z.read(a["member"])
            if hashlib.sha256(raw).hexdigest() != a["member_sha256"]:
                raise ValueError("HTRU2 checksum")
            table = np.loadtxt(raw.decode("ascii").splitlines(), delimiter=",")
            X, y = table[:, :-1], table[:, -1]
        else:
            with np.load(path, allow_pickle=False) as z:
                X, y = z["X"], z["y"]
        X, y = validate_arrays(X, y, name)
        ids = np.arange(len(y))
        if (
            array_hash(X, y, ids) != a["content_sha256"]
            or list(X.shape) != a["shape"]
            or y.sum() != a["positives"]
        ):
            raise ValueError(name)
        return X, y, ids, a["sha256"], a["source_url"]
    base = EXT[name].get("base_name") if name in EXT else name
    if base and download:
        download_dataset(base, root / "raw")
    if name in EXT:
        data, ids = load_entry(EXT[name], root, download)
    else:
        data = load_dataset(base, root / "raw")
        ids = np.arange(len(data.X))
    url = SOURCES[base]["url"] if base else EXT[name]["source"]["url"]
    return data.X, data.y, ids, data.source_sha256, url


SCENARIOS = (
    "left",
    "right",
    "both",
    "correlated",
    "break",
    "gaussian",
    "skew",
    "ties",
    "duplicates",
    "small",
    "wide",
    "many",
    "rotation",
)


def simulate(scenario, seed):
    """Matched designs. Rotation trials vary only the orthogonal matrix."""
    rng = np.random.default_rng(0 if scenario == "rotation" else seed)
    n = 100 if scenario == "small" else 1000
    d = 20 if scenario == "wide" else 2
    m = int(n * (0.25 if scenario == "many" else 0.05))
    X = rng.normal(size=(n, d))
    y = np.zeros(n, dtype=int)
    y[:m] = 1
    if scenario in ("correlated", "break", "rotation"):
        X[:, 1] = 0.98 * X[:, 0] + np.sqrt(1 - 0.98**2) * X[:, 1]
    if scenario in ("break", "rotation"):
        X[:m, 1] = rng.permutation(X[:m, 1])
    elif scenario != "gaussian":
        shift = np.full(m, -3.0 if scenario == "left" else 3.0)
        if scenario == "both":
            shift[::2] *= -1
        X[:m, 0] += shift
    if scenario == "skew":
        X = np.exp(X)
    if scenario == "ties":
        X = np.round(X)
    if scenario == "duplicates":
        # Repeat the same preselected source positions. Evaluate original rows too.
        repeat = np.random.default_rng(seed + 100).choice(n, 100, replace=False)
        X = np.vstack((X, X[repeat], X[repeat]))
        y = np.r_[y, y[repeat], y[repeat]]
    if scenario == "rotation":
        q, r = np.linalg.qr(np.random.default_rng(1000 + seed).normal(size=(d, d)))
        q *= np.sign(np.diag(r))
        q[:, 0] *= np.linalg.det(q)
        X = X @ q
    return X, y

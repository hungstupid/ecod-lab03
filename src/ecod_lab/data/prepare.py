"""CLI: download, audit and save reproducible row partitions (no model calls)."""

import argparse
from importlib.metadata import version
import json
from pathlib import Path
import platform

from .datasets import SOURCES, download_dataset, load_dataset
from .splits import save_splits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datasets", nargs="+", choices=SOURCES, default=list(SOURCES))
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    versions = {name: version(name) for name in ("numpy", "scipy", "scikit-learn")}
    for name in args.datasets:
        if args.download:
            download_dataset(name, args.data_dir / "raw")
        dataset = load_dataset(name, args.data_dir / "raw")
        manifest = save_splits(dataset, args.data_dir / "splits")
        summary = dataset.summary()
        summary["preparation_environment"] = {"python": platform.python_version(), **versions}
        directory = args.data_dir / "metadata"
        directory.mkdir(parents=True, exist_ok=True)
        (directory / f"{name}.json").write_text(json.dumps(summary, indent=2) + "\n")
        counts = manifest["files"]["0"]["counts"]
        print(f"{name}: {dataset.X.shape}; train/validation/test={counts}; 5 splits saved")


if __name__ == "__main__":
    main()

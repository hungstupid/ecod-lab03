"""Import Khang Hy's reported table with explicit rounded-data provenance.

This never treats the teammate's Markdown as raw per-trial score artifacts.
"""

import argparse
import hashlib
import json
import re
from pathlib import Path

from .report import tex_escape, write_csv

DATASETS = {"breastw", "cardio", "ionosphere", "mammography", "satimage-2"}
MODELS = {"ecod-paper", "ecod-pyod", "hbos", "isolation-forest", "lof"}


def parse_author_raw_check(source):
    """Read the author's verification claim, never mark it as our raw audit."""
    section = source.partition("## 7. Kiểm chứng raw score artifacts")[2]
    if not section:
        return None
    trials = re.search(r"Số lượt được kiểm tra:\s*(\d+)", section)
    delta = re.search(r"Sai lệch ROC-AUC[^\n]*?:\s*`([0-9.eE+-]+)`", section)
    issues = re.search(r"Số vấn đề phát hiện:\s*(\d+)", section)
    if trials is None or delta is None or issues is None:
        raise ValueError("Incomplete author-reported raw verification section.")
    return {"reported_trials": int(trials[1]), "reported_max_auc_difference": float(delta[1]),
            "reported_issues": int(issues[1]), "claim_source": "PR #9 source document, section 7",
            "independently_verified_by_phuc": False}


def parse_reported_table(source):
    rows, seen = [], set()
    for line in source.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 6 or cells[0] not in DATASETS or cells[1] not in MODELS:
            continue
        match = re.fullmatch(r"(\d+\.\d{3})\s*±\s*(\d+\.\d{3})", cells[3])
        if match is None:
            raise ValueError("Expected the handoff's three-decimal mean ± sample SD.")
        dataset, model = cells[:2]
        key = dataset, model
        if key in seen:
            raise ValueError(f"Duplicate reported row: {key}")
        seen.add(key)
        paper, mean, std, delta = map(float, (cells[2], match[1], match[2], cells[4]))
        if not (0 <= paper <= 1 and 0 <= mean <= 1 and 0 <= std <= 1) or int(cells[5]) != 10:
            raise ValueError(f"Invalid metric/trial count: {key}")
        if abs(mean - paper - delta) > 0.001001:
            raise ValueError(f"Inconsistent rounded delta: {key}")
        rows.append({"dataset": dataset, "model": model, "paper_roc_auc": paper,
                     "reported_mean": mean, "reported_sample_sd": std,
                     "reported_delta": delta, "trials": 10, "precision_decimals": 3,
                     "protocol": "equivalent_to_paper_table4_pool_only", "raw_trials_verified_by_phuc": False})
    if seen != {(d, m) for d in DATASETS for m in MODELS}:
        raise ValueError("Expected exactly 25 reported rows (5 datasets x 5 models).")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    content = args.source.read_bytes()
    rows = parse_reported_table(content.decode("utf-8"))
    raw_check = parse_author_raw_check(content.decode("utf-8"))
    if args.output.exists() and any(args.output.iterdir()):
        parser.error("Use an empty output directory.")
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "reported-comparison.csv", rows)
    latex = ["% Reported by Khang Hy; rounded values, not independently recomputed from raw trials.",
             r"\begin{tabular}{llrrr}", r"\hline",
             r"Dataset & Implementation & Paper AUC & Reported AUC & SD \\", r"\hline"]
    for row in rows:
        latex.append(f"{tex_escape(row['dataset'])} & {tex_escape(row['model'])} & "
                     f"{row['paper_roc_auc']:.3f} & {row['reported_mean']:.3f} & {row['reported_sample_sd']:.3f}" + r" \\")
    latex.extend([r"\hline", r"\end{tabular}"])
    (args.output / "reported-comparison.tex").write_text("\n".join(latex) + "\n", encoding="utf-8", newline="\n")
    provenance = {"source_revision": args.revision, "source_sha256": hashlib.sha256(content).hexdigest(),
                  "source_path": str(args.source), "reported_trials": 250, "reported_rows": 25,
                  "precision_decimals": 3, "raw_trials_verified_by_phuc": False,
                  "source_pr": "https://github.com/hungstupid/ecod-lab03/pull/9",
                  "protocol": "48% train / 32% evaluation / 20% locked test; 10 trials on 80% pool",
                  "hbos_backend_reported_by_author": "pyod",
                  "author_reported_raw_check": raw_check}
    (args.output / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("Imported 25 author-reported rows; raw reproduction trials are not independently verified.")


if __name__ == "__main__":
    main()

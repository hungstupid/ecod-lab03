"""Verify Khang Hy's summary against trial CSV, separately from a raw-score audit."""

import argparse
import csv
import hashlib
import io
import json
import math
import re
import statistics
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


def verify_trial_csv(source, reported_rows):
    """Reaggregate saved trial AUCs; this does not calculate AUC from scores."""
    reader = csv.DictReader(io.StringIO(source))
    required = {"dataset", "model", "trial", "status", "roc_auc", "fit_seconds",
                "score_seconds", "n_train", "n_eval", "n_anomaly_eval", "error"}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError("Missing required trial CSV columns.")
    expected = {(d, m) for d in DATASETS for m in MODELS}
    groups = {key: {} for key in expected}
    counts = {}
    for row in reader:
        key = row["dataset"], row["model"]
        if None in row or any(row[name] is None for name in required):
            raise ValueError("Malformed trial CSV row.")
        if key not in expected or row["status"] != "ok" or row["error"].strip():
            raise ValueError("Unexpected group or unsuccessful trial.")
        trial = int(row["trial"])
        if str(trial) != row["trial"] or trial not in range(10) or trial in groups[key]:
            raise ValueError("Invalid or duplicate trial ID.")
        auc = float(row["roc_auc"])
        if not math.isfinite(auc) or not 0 <= auc <= 1:
            raise ValueError("Invalid trial ROC-AUC.")
        for name in ("fit_seconds", "score_seconds"):
            value = float(row[name])
            if not math.isfinite(value) or value < 0:
                raise ValueError("Invalid trial runtime.")
        sizes = tuple(int(row[name]) for name in ("n_train", "n_eval", "n_anomaly_eval"))
        if sizes[0] <= 0 or not 0 < sizes[2] < sizes[1]:
            raise ValueError("Invalid trial sample counts.")
        split = key[0], trial
        if counts.setdefault(split, sizes) != sizes:
            raise ValueError("Sample counts differ across models for the same split.")
        groups[key][trial] = auc
    if any(set(group) != set(range(10)) for group in groups.values()):
        raise ValueError("Expected exactly 250 trials: 25 groups x trial IDs 0..9.")
    if len(reported_rows) != 25 or {(r["dataset"], r["model"]) for r in reported_rows} != expected:
        raise ValueError("Expected 25 unique reported table rows.")
    verified = []
    for reported in reported_rows:
        values = list(groups[reported["dataset"], reported["model"]].values())
        mean, sd = statistics.mean(values), statistics.stdev(values)
        delta = mean - reported["paper_roc_auc"]
        for name, value in (("reported_mean", mean), ("reported_sample_sd", sd),
                            ("reported_delta", delta)):
            if abs(reported[name] - value) > 0.000500001:
                raise ValueError(f"Reported table disagrees with trial CSV: {reported['dataset']}/{reported['model']}/{name}")
        verified.append({**reported, "csv_mean": mean, "csv_sample_sd": sd,
                         "csv_delta": delta, "table_verified_from_csv_by_phuc": True})
    return verified


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--trials", type=Path, required=True)
    parser.add_argument("--checksum", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    content = args.source.read_bytes()
    trials = args.trials.read_bytes()
    checksum = args.checksum.read_bytes()
    expected = re.fullmatch(r"([0-9a-f]{64})\s+trials\.csv\s*", checksum.decode("utf-8"))
    if expected is None or hashlib.sha256(trials).hexdigest() != expected[1]:
        parser.error("Trial CSV does not match the handed-off SHA256SUMS.")
    rows = verify_trial_csv(trials.decode("utf-8"), parse_reported_table(content.decode("utf-8")))
    raw_check = parse_author_raw_check(content.decode("utf-8"))
    if args.output.exists() and any(args.output.iterdir()):
        parser.error("Use an empty output directory.")
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "reported-comparison.csv", rows)
    latex = ["% Computed from Khang Hy's trial CSV; raw-score ROC-AUC not independently verified by Phuc.",
             r"\begin{tabular}{llrrr}", r"\hline",
             r"Dataset & Implementation & Paper AUC & CSV mean & SD \\", r"\hline"]
    for row in rows:
        latex.append(f"{tex_escape(row['dataset'])} & {tex_escape(row['model'])} & "
                     f"{row['paper_roc_auc']:.3f} & {row['csv_mean']:.3f} & {row['csv_sample_sd']:.3f}" + r" \\")
    latex.extend([r"\hline", r"\end{tabular}"])
    (args.output / "reported-comparison.tex").write_text("\n".join(latex) + "\n", encoding="utf-8", newline="\n")
    provenance = {"source_revision": args.revision, "source_sha256": hashlib.sha256(content).hexdigest(),
                  "source_path": str(args.source), "reported_trials": 250, "reported_rows": 25,
                  "raw_trials_verified_by_phuc": False,
                  "source_pr": "https://github.com/hungstupid/ecod-lab03/pull/9",
                  "protocol": "48% train / 32% evaluation / 20% locked test; 10 trials on 80% pool",
                  "hbos_backend_reported_by_author": "pyod",
                  "trial_csv_path": str(args.trials), "trial_csv_sha256": expected[1],
                  "trial_csv_checksum_verified": True,
                  "raw_score_auc_verified_by_phuc": False,
                  "checksum_source_sha256": hashlib.sha256(checksum).hexdigest(),
                  "table_verified_from_csv_by_phuc": True, "verified_groups": len(rows),
                  "csv_trials_verified": 250, "csv_aggregation_ddof": 1,
                  "csv_aggregation_full_precision_retained": True,
                  "precision_decimals": {"source_markdown_and_display": 3, "csv_aggregates": "unrounded floats"},
                  "verification_scope": "Recompute mean/sample SD/delta from saved trial AUCs; not ROC-AUC from raw scores.",
                  "author_reported_raw_check": raw_check}
    (args.output / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("Verified 25 table groups against 250 CSV trials and SHA-256; raw-score AUC is not independently verified.")


if __name__ == "__main__":
    main()

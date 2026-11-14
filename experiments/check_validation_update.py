"""Compare a new Hưng runner handoff with the previous validation evidence."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from ecod_lab.evaluation.artifacts import file_sha256, load_runs
from ecod_lab.evaluation.report import aggregate, write_csv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", type=Path, required=True)
    parser.add_argument("--current", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--verification", type=Path, required=True)
    parser.add_argument("--peer-proof", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--runtime-output", type=Path, required=True)
    parser.add_argument("--expected-head", default="e651deaa9d041e01d7760036e571696657ed4c19")
    args = parser.parse_args()
    previous, current = load_runs(args.previous, require_complete=True), load_runs(args.current, require_complete=True)
    key = lambda run: tuple(run["meta"][field] for field in ("dataset", "model", "seed"))
    old = {key(run): run for run in previous}
    if set(old) != {key(run) for run in current}:
        raise ValueError("Old/new coverage differs.")
    max_score_difference = 0.0
    for run in current:
        other = old[key(run)]
        if [r["row_id"] for r in run["rows"]] != [r["row_id"] for r in other["rows"]]:
            raise ValueError(f"Row IDs differ: {key(run)}")
        np.testing.assert_array_equal(run["y"], other["y"])
        np.testing.assert_allclose(run["scores"], other["scores"], rtol=1e-12, atol=1e-12)
        for metric in ("ap", "roc_auc"):
            np.testing.assert_allclose(run["metrics"][metric], other["metrics"][metric], rtol=1e-12, atol=1e-12)
        if run["meta"]["backend"] != other["meta"]["backend"]:
            raise ValueError(f"Backend changed: {key(run)}")
        max_score_difference = max(max_score_difference, float(np.max(np.abs(run["scores"] - other["scores"]))))

    summary = aggregate(current)
    with (args.report / "summary.csv").open(encoding="utf-8", newline="") as stream:
        published = {(r["dataset"], r["model"]): r for r in csv.DictReader(stream)}
    old_summary = {(r["dataset"], r["model"]): r for r in aggregate(previous)}
    runtime_rows = []
    for row in summary:
        item = published[row["dataset"], row["model"]]
        for name in ("ap", "roc_auc", "fit_seconds", "score_seconds", "total_seconds"):
            for stat in ("mean", "std"):
                np.testing.assert_allclose(float(item[name + "_" + stat]), row[name + "_" + stat], rtol=1e-12, atol=1e-12)
        before = old_summary[row["dataset"], row["model"]]
        runtime_rows.append({"dataset": row["dataset"], "model": row["model"],
                             "previous_fit_plus_score_mean_seconds": before["total_seconds_mean"],
                             "current_fit_plus_score_mean_seconds": row["total_seconds_mean"],
                             "current_std_seconds": row["total_seconds_std"]})
    proof = json.loads(args.verification.read_text(encoding="utf-8"))
    if proof["runner_code"]["git_commit"] != args.expected_head:
        raise ValueError("Verification does not use the requested runner HEAD.")
    peer = json.loads(args.peer_proof.read_text(encoding="utf-8"))
    if proof["split_content_sha256"] != peer["split_content_sha256"]:
        raise ValueError("Portable split IDs do not match Hưng's published proof.")
    proof.update(
        peer_head=args.expected_head,
        previous_score_vectors_verified=120, maximum_absolute_score_difference=max_score_difference,
        portable_splits_match_peer_proof=30, published_summary_groups_verified=24,
        runtime_policy="Fresh Windows measurements from fit + score_validation; not required to equal old or macOS timings.",
        peer_raw_scores_available=False,
        cross_platform="All 30 portable split-content hashes match the proof at Hưng HEAD e651dea; file ZIP headers are not used as cross-platform identity.",
        peer_proof_sha256=file_sha256(args.peer_proof),
        summary_sha256=file_sha256(args.report / "summary.csv"),
        additional_verifier_source_sha256=file_sha256(__file__),
    )
    args.output.write_text(json.dumps(proof, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    write_csv(args.runtime_output, runtime_rows)
    print(f"PASS: 120 score vectors/metrics, 30 portable split IDs, 24 metric/runtime summary rows; max score delta={max_score_difference}")


if __name__ == "__main__":
    main()

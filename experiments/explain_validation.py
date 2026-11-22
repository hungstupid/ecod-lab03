"""Audit and explain real ECOD seed-0 cases using Hưng's data/split modules.

Requires the data handoff from issue #3; never transforms or scores final test.
"""

import argparse
import json
from pathlib import Path

import numpy as np

from ecod_lab.evaluation.artifacts import DATASETS, load_runs, file_sha256
from ecod_lab.evaluation.explanations import explain_ecod
from ecod_lab.evaluation.report import select_examples
from ecod_lab.models import ECODPaper


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    from ecod_lab.data.datasets import load_dataset
    from ecod_lab.data.preprocessing import make_preprocessor
    from ecod_lab.data.splits import load_split, split_content_sha256

    if args.output.exists() and any(args.output.iterdir()):
        parser.error("Use an empty output directory.")
    runs = load_runs(args.input, require_complete=True)
    records, hashes = [], {}
    lines = ["# ECOD — phân tích validation thật, seed 0", "",
             "Chọn seed 0 trước khi xem kết quả, không chọn seed tốt nhất. Nhãn 1 = bất thường.",
             "Ngưỡng phân vị 95% điểm train chỉ dùng mô tả TP/FP/FN; AP/AUC không cần ngưỡng.",
             "Đóng góp theo nhánh có tổng lớn nhất, không lấy max riêng từng cột.",
             "Các giá trị x dưới đây ở đơn vị gốc; đóng góp tính trên đặc trưng sau tiền xử lý train.", ""]
    for name in DATASETS:
        run = next(r for r in runs if r["meta"]["dataset"] == name and r["meta"]["model"] == "ecod" and r["meta"]["seed"] == 0)
        dataset = load_dataset(name, args.data_dir / "raw")
        split, split_hash = load_split(dataset, args.data_dir / "splits", 0)
        if split_hash != run["meta"]["split_id"]:
            raise ValueError(f"{name}: split hash differs.")
        content_hash = split_content_sha256(split)
        recorded_content_hash = run["meta"].get("split_content_sha256")
        if recorded_content_hash is not None and recorded_content_hash != content_hash:
            raise ValueError(f"{name}: split content hash differs.")
        ids = np.array([int(row["row_id"]) for row in run["rows"]])
        if not np.array_equal(ids, split["validation"]) or not np.array_equal(run["y"], dataset.y[ids]):
            raise ValueError(f"{name}: source row IDs or labels differ.")
        prep = make_preprocessor()
        train = prep.fit_transform(dataset.X[split["train"]])
        query = prep.transform(dataset.X[ids])
        model = ECODPaper().fit(train)
        if not np.allclose(model.decision_function(query), run["scores"], rtol=1e-12, atol=1e-12):
            raise ValueError(f"{name}: recomputed scores differ from raw artifact.")
        threshold = float(np.quantile(model.decision_function(train), 0.95))
        if not np.isclose(threshold, run["meta"]["threshold"], rtol=1e-12, atol=1e-12):
            raise ValueError(f"{name}: training threshold differs.")
        chosen, status = select_examples(run)
        # preprocessing_state records original indices retained by the filter.
        kept = run["meta"]["preprocessing_state"]["kept_feature_indices"]
        lines += [f"## {name}", "", status, "",
                  f"AP={run['metrics']['ap']:.6f}, ROC-AUC={run['metrics']['roc_auc']:.6f}, train threshold={threshold:.6f}.", "",
                  "| Case | Original row | Label | Score | Winning branch | Top feature contributions (original x; -log tail) |",
                  "|---|---:|---:|---:|---|---|"]
        for case in chosen:
            row_id = int(case["row_id"])
            position = int(np.flatnonzero(ids == row_id)[0])
            explanation = explain_ecod(model, query[position:position + 1])
            top = np.argsort(-explanation["contributions"][0], kind="stable")[:5]
            feature_records = [{"name": dataset.feature_names[kept[j]], "original_column": int(kept[j]),
                                "raw_value": float(dataset.X[row_id, kept[j]]),
                                "scaled_value": float(query[position, j]),
                                "contribution": float(explanation["contributions"][0, j]),
                                "left_tail": float(explanation["left_tail"][0, j]),
                                "right_tail": float(explanation["right_tail"][0, j])} for j in range(query.shape[1])]
            top_text = "; ".join(f"{feature_records[j]['name']}: x={feature_records[j]['raw_value']:.4g}; {feature_records[j]['contribution']:.4f}" for j in top)
            branch = str(explanation["branch"][0])
            lines.append(f"| {case['category']} | {row_id} | {case['y_true']} | {case['anomaly_score']:.6f} | {branch} | {top_text} |")
            records.append({**case, "branch": branch, "feature_explanation": feature_records,
                            "score_recomputed_matches": True, "split_sha256": split_hash,
                            "split_content_sha256": content_hash,
                            "artifact": str(run["path"])})
        hashes.update(run["input_hashes"])
        split_path = args.data_dir / "splits" / name / "seed_0.npz"
        hashes[str(split_path)] = file_sha256(split_path)
        lines.append("")
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "cases.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8", newline="\n")
    (args.output / "cases.json").write_text(json.dumps({"cases": records, "input_sha256": hashes}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Explained {len(records)} real validation cases; source labels, split hashes and scores verified.")


if __name__ == "__main__":
    main()

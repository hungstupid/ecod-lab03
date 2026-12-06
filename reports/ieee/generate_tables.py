"""Build the Vietnamese IEEE tables from the preserved research artifacts."""

import argparse
import csv
import json
from collections import defaultdict
from itertools import groupby
from math import isclose
from pathlib import Path
from statistics import mean, stdev


ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "reports"
WEEK4 = REPORTS / "week4"
OUTPUT = Path(__file__).resolve().parent / "generated" / "tables.tex"
PCA_BRANCHES = OUTPUT.with_name("pca-branches.json")
PAPER = "ecod-paper"
BACKGROUND = "ecod-background-train"
MAIN6 = (
    ("breastw", "Breastw", "ADBench"),
    ("cardio", "Cardio", "ODDS"),
    ("mammography", "Mammography", "ADBench"),
    ("satimage-2", "Satimage-2", "ODDS"),
    ("ionosphere", "Ionosphere", "ODDS"),
    ("ai4i", "AI4I", "UCI"),
)
EXTERNAL = (("htru2", "HTRU2", "UCI", (2074,)),
            ("page-blocks", "PageBlocks", "ADBench", (4369, 4925)))
EXTERNAL_METHODS = (("paper", "Paper"), ("background", "Nền"),
                    ("pca", "Ghép 50/50"), ("pca_only", "Chỉ PCA"))


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def decimal(value, places=5, *, signed=False):
    pattern = f"+.{places}f" if signed else f".{places}f"
    return format(value, pattern).replace(".", r"{,}")


def metric(value, places=5, *, signed=False):
    return rf"\({decimal(value, places, signed=signed)}\)"


def spread(samples, places=5, *, stacked=False):
    center, deviation = decimal(mean(samples), places), decimal(stdev(samples), places)
    if stacked:
        return rf"\shortstack[r]{{\({center}\)\\\(\pm {deviation}\)}}"
    return rf"\({center}\pm {deviation}\)"


def count(value):
    grouped = format(value, ",d").replace(",", r"\,")
    return rf"\({grouped}\)"


def require_close(actual, expected, context):
    if not isclose(actual, expected, abs_tol=1e-12, rel_tol=0):
        raise ValueError(f"{context}: {actual} != {expected}")


def table(name, label, caption, alignment, header, rows, *, wide=False):
    environment = "table*" if wide else "table"
    formatted = [r"\midrule" if row is None else " & ".join(row) + r" \\" for row in rows]
    return "\n".join([
        rf"\newcommand{{\{name}}}{{%",
        rf"\begin{{{environment}}}[!t]",
        rf"\caption{{{caption}}}",
        rf"\label{{tab:{label}}}",
        r"\centering",
        r"\footnotesize",
        r"\setlength{\tabcolsep}{3.5pt}",
        rf"\begin{{tabular}}{{@{{}}{alignment}@{{}}}}",
        r"\toprule",
        " & ".join(header) + r" \\",
        r"\midrule",
        *formatted,
        r"\bottomrule",
        r"\end{tabular}",
        rf"\end{{{environment}}}%",
        "}",
    ])


def dataset_table():
    inventory = read_json(REPORTS / "audit/data-inventory.json")["datasets"]
    main = {row["entry"]: row for row in inventory if row["suite"] == "main6"}
    external = read_json(ROOT / "experiments/week4-pca-plan.json")["datasets"]
    external = {row["id"]: row for row in external}
    rows = []
    for key, label, source in MAIN6:
        n, d = main[key]["shape"]
        positives = main[key]["labels"]["anomaly"]
        rows.append((label, source, count(n), count(d), count(positives), metric(100 * positives / n, 2)))
    rows.append(None)
    for key, label, source, _ in EXTERNAL:
        n, d = external[key]["shape"]
        positives = external[key]["positives"]
        rows.append((label, source, count(n), count(d), count(positives), metric(100 * positives / n, 2)))
    return table("DatasetTable", "datasets",
                 "Quy mô các bộ trong Main6 (trên) và hai bộ ngoài (dưới). Số đặc trưng tính trên đầu vào đã chọn, trước khi tiền xử lý từng lượt.",
                 "llrrrr", ("Dữ liệu", "Nguồn", "Mẫu", "Chiều", "Dương", r"\% dương"), rows)


def reproduction_table():
    records = read_csv(ROOT / "artifacts/reproduction-table4/trials.csv")
    trials = defaultdict(dict)
    for row in records:
        key = row["dataset"], row["model"]
        trial = int(row["trial"])
        if row["status"] != "ok" or trial in trials[key]:
            raise ValueError(f"Invalid reproduction trial: {key}, {trial}")
        trials[key][trial] = float(row["roc_auc"])
    references = read_csv(REPORTS / "reproduction-table4/reported-comparison.csv")
    references = {(row["dataset"], row["model"]): row for row in references}
    datasets = [(key, label) for key, label, _ in MAIN6 if key != "ai4i"]
    models = (PAPER, "ecod-pyod", "isolation-forest", "lof", "hbos")
    expected = {(key, model) for key, _ in datasets for model in models}
    if trials.keys() != expected or references.keys() != expected or len(records) != 250:
        raise ValueError("Reproduction table requires all 25 groups and 250 trials")
    rows = []
    for key, label in datasets:
        group, paper = [], []
        for model in models:
            values = trials[key, model]
            stored = references[key, model]
            if set(values) != set(range(10)):
                raise ValueError(f"Missing reproduction trials for {key}/{model}")
            scores = list(values.values())
            require_close(mean(scores), float(stored["csv_mean"]), key)
            require_close(stdev(scores), float(stored["csv_sample_sd"]), key)
            group.append(spread(scores, 3))
            paper.append(metric(float(stored["paper_roc_auc"]), 3))
        rows.extend(((label, "Nhóm", *group), ("", "Bài gốc", *paper)))
    return table("ReproductionTable", "reproduction",
                 "Đối chiếu ROC-AUC với Bảng IV. Mỗi cặp dòng gồm kết quả nhóm (trung bình và độ lệch chuẩn mẫu của mười lượt) và trung bình công bố. Hai cột ECOD dùng chung mốc ECOD của bài gốc.",
                 "llrrrrr", ("Dữ liệu", "Nguồn", "ECODPaper", "ECOD PyOD", "Isolation Forest", "LOF", "HBOS PyOD"), rows,
                 wide=True)


def background_table(audit):
    rows = []
    phases = (("validation_main6", "Main6 xác thực"), ("heldout_main6", "Main6 kiểm tra"),
              ("validation_extended30", "Extended30 xác thực"), ("heldout_extended30", "Extended30 kiểm tra"))
    for phase, label in phases:
        macro = audit[phase]["macro"]
        paired = audit[phase]["paired"][f"{BACKGROUND} - {PAPER}"]
        for name, display in (("ap", "AP"), ("roc_auc", "AUC")):
            paper, background = macro[PAPER][name], macro[BACKGROUND][name]
            delta = paired[name]["macro"]
            require_close(background - paper, delta, phase)
            rows.append((label if name == "ap" else "", display, metric(paper),
                         metric(background), metric(delta, signed=True)))
    return table("BackgroundTable", "background",
                 "Trung bình macro của ECODPaper và ECODBackground. AUC là ROC-AUC và độ chênh tính theo Nền trừ Paper.",
                 "llrrr", ("Bộ và tập chấm", "Chỉ số", "Paper", "Nền", r"\(\Delta\)"), rows)


def ablation_table(mechanisms):
    by_model = defaultdict(lambda: defaultdict(list))
    for row in mechanisms:
        if row["protocol"] == "background_ablation":
            by_model[row["model"]][row["dataset"]].append(float(row["ap"]))
    rows = []
    models = (("paper", "ECODPaper"), ("smoothed_paper", "Chỉ làm trơn"),
              ("smoothed_fixed", r"Làm trơn, trọng số \(0{,}5\)"),
              ("smoothed_learned", "Làm trơn, học trọng số A/N"))
    for model, label in models:
        entries = by_model[model]
        all_scores = [mean(values) for values in entries.values()]
        without_satimage = [mean(values) for key, values in entries.items() if key != "satimage-2"]
        if len(entries) != 6 or any(len(values) != 5 for values in entries.values()):
            raise ValueError(f"Incomplete Background ablation: {model}")
        rows.append((label, metric(mean(all_scores)), metric(mean(without_satimage))))
    return table("AblationTable", "ablation", "Loại bỏ thành phần trên cùng 30 lần chia xác thực của Main6.",
                 "lrr", ("Biến thể", "AP macro", r"\shortstack{AP macro\\(bỏ Satimage-2)}"), rows)


def pca_table(audit, branch_audit):
    data = read_json(PCA_BRANCHES)
    provenance = read_json(REPORTS / "week3/provenance.json")["suites"]
    rows = []
    for suite, label in (("main6", "Main6"), ("extended30", "Extended30")):
        phase = f"pca_validation_{suite}"
        source = data["suites"][suite]
        for field in ("runs", "run_manifest_sha256", "verification_sha256"):
            if source[field] != provenance[suite][field]:
                raise ValueError(f"PCA branch source differs for {suite}/{field}")
        branches = source["branch_analysis"]["macro"]
        for name, display in (("ap", "AP"), ("roc_auc", "AUC")):
            original = branches["original_only"][name]
            projected = branches["pca_only"][name]
            fused = branches["combined"][name]
            require_close(original, audit[phase]["macro"][BACKGROUND][name], suite)
            require_close(fused, audit[phase]["macro"]["ecod-background-pca"][name], suite)
            if branch_audit is not None:
                recomputed = branch_audit[phase]["branch_analysis"]
                for method, value in (("original_only", original), ("pca_only", projected), ("combined", fused)):
                    require_close(value, recomputed["macro"][method][name], f"{suite}/{method}/{name}")
                outcome = "combined_vs_better_single_branch_ap"
                if source["branch_analysis"][outcome] != recomputed[outcome]:
                    raise ValueError(f"PCA branch outcomes differ for {suite}")
            rows.append((label if name == "ap" else "", display, metric(original), metric(projected),
                         metric(fused), metric(fused - original, signed=True)))
    return table("PCATable", "pca",
                 "Đối chiếu hai nhánh và điểm ghép trên tập xác thực. AUC là ROC-AUC và độ chênh tính theo Ghép trừ Gốc.",
                 "llrrrr", ("Bộ", "Chỉ số", "Gốc", "Chỉ PCA", "Ghép", r"\(\Delta\)"), rows)


def ranking(labels, scores):
    """Return AP, ROC-AUC and average ranks for equal scores."""
    positives = sum(labels)
    negatives = len(labels) - positives
    tp = fp = 0
    ap = auc = 0.0
    ranks = [None] * len(labels)
    order = sorted(range(len(scores)), key=scores.__getitem__, reverse=True)
    for _, group in groupby(order, key=scores.__getitem__):
        members = list(group)
        positive = sum(labels[i] for i in members)
        negative = len(members) - positive
        rank = tp + fp + (len(members) + 1) / 2
        for i in members:
            ranks[i] = rank
        tp += positive
        fp += negative
        ap += positive * tp / (tp + fp)
        auc += positive * (negatives - fp + 0.5 * negative)
    return ap / positives, auc / (positives * negatives), ranks


def external_tables():
    summary = {(row["dataset"], row["method"]): row for row in read_csv(WEEK4 / "summary.csv")}
    provenance = read_json(WEEK4 / "provenance.json")
    results, rank_cases, timings = [], [], []
    for index, (key, label, _, rows_to_check) in enumerate(EXTERNAL):
        data = read_csv(WEEK4 / f"{key}-scores.csv")
        y_true = [int(row["y_true"]) for row in data]
        row_ids = [int(row["row_id"]) for row in data]
        state = provenance["datasets"][key]
        if row_ids != sorted(set(row_ids)) or len(row_ids) != state["n_eval"] or sum(y_true) != state["eval_positives"]:
            raise ValueError(f"External evaluation IDs or labels differ for {key}")
        if index:
            results.append(None)
        metrics, ranks = {}, {}
        scores = {method: [float(row[method]) for row in data] for method, _ in EXTERNAL_METHODS}
        d = state["n_features"]
        for fused, base, branch in zip(scores["pca"], scores["background"], scores["pca_only"]):
            require_close(fused, 0.5 * (base / d + branch), key)
        for model, display in EXTERNAL_METHODS:
            ap, auc, ranks[model] = ranking(y_true, scores[model])
            reference = summary[key, model]
            require_close(ap, float(reference["ap"]), key)
            require_close(auc, float(reference["roc_auc"]), key)
            metrics[model] = ap, auc
            results.append((label if model == "paper" else "", display, metric(ap, 6), metric(auc, 6)))
            if model != "pca_only":
                times = state["seconds"][model]
                timings.append((label if model == "paper" else "", display,
                                metric(times["fit_seconds"] * 1000, 2), metric(times["score_seconds"] * 1000, 2)))
        deltas = [combined - base for combined, base in zip(metrics["pca"], metrics["background"])]
        require_close(deltas[0], provenance["confirmation"]["delta_ap"][key], key)
        results.append(("", r"\(\Delta\) ghép--nền", *(metric(delta, 6, signed=True) for delta in deltas)))
        for row_id in rows_to_check:
            position = row_ids.index(row_id)
            if y_true[position] != 1:
                raise ValueError(f"Expected positive external case: {key}/{row_id}")
            values = (scores["background"][position] / d, scores["pca_only"][position], scores["pca"][position])
            places = [ranks[model][position] for model in ("background", "pca_only", "pca")]
            rank_cases.append((label, "Ngoài", str(row_id), *format_rank_case(values, places)))
    external = table("ExternalTable", "external",
                     r"Đánh giá ngoài trên một lần chia phân tầng cho mỗi bộ, seed 2026. \(\Delta\) so sánh điểm ghép với ECODBackground.",
                     "llrr", ("Dữ liệu", "Mô hình", "AP", "ROC-AUC"), results)
    timing = table("TimingTable", "timing",
                   "Thời gian của một lượt đánh giá ngoài (ms), đo riêng huấn luyện và chấm điểm, ngoài chi phí tiền xử lý.",
                   "llrr", ("Dữ liệu", "Mô hình", "Huấn luyện", "Chấm điểm"), timings)
    return external, timing, rank_cases


def format_rank_case(scores, ranks):
    return [*(metric(value, 4) for value in scores),
            *(metric(rank, 0 if rank.is_integer() else 1) for rank in ranks)]


def rank_table(external_cases):
    datasets = {key: label for key, label, _ in MAIN6}
    rows = []
    for row in read_csv(REPORTS / "week3/rank-cases.csv"):
        score_keys = "original_score_per_column", "pca_score_per_axis", "combined_score"
        rank_keys = "background_rank", "pca_rank", "combined_rank"
        goc, pca, ghep = (float(row[key]) for key in score_keys)
        require_close(ghep, 0.5 * (goc + pca), row["dataset"])
        if row["label"] != "1" or row["seed"] != "0":
            raise ValueError("Validation rank examples must be positive rows in seed 0")
        ranks = [float(row[key]) for key in rank_keys]
        rows.append((datasets[row["dataset"]], "Xác thực", row["row_id"], *format_rank_case((goc, pca, ghep), ranks)))
    return table("RankTable", "ranks",
                 "Các mẫu dương có đổi hạng. Số dòng bắt đầu từ 0 trong snapshot. Hai điểm nhánh đã chia theo số chiều. Hạng 1 là điểm cao nhất và các điểm bằng nhau nhận hạng trung bình.",
                 "llrrrrrrr", ("Dữ liệu", "Tập chấm", "Dòng", "Điểm gốc", "Điểm PCA", "Điểm ghép",
                               "Hạng gốc", "Hạng PCA", "Hạng ghép"), [*rows, None, *external_cases], wide=True)


def sensitivity_table(mechanisms):
    week3 = read_csv(REPORTS / "week3/main6-by-entry.csv")
    model_names = dict(zip((PAPER, BACKGROUND, "ecod-background-pca"), ("paper", "background", "pca")))
    baseline = {(row["dataset"], model_names[row["model"]]): float(row["ap_mean"])
                for row in week3 if row["model"] in model_names}
    grouped = defaultdict(list)
    for row in mechanisms:
        if row["protocol"] == "vector_group":
            grouped[row["dataset"], row["model"]].append(float(row["ap"]))
    heldout = defaultdict(list)
    for row in read_csv(REPORTS / "audit/group-holdout-per-run.csv"):
        heldout[row["dataset"], row["partition"], row["model"]].append(float(row["ap"]))
    rows = []
    methods = "paper", "background", "pca"
    for key, label in (("breastw", "Breastw"), ("mammography", "Mammography")):
        rows.extend([
            (label, "Theo dòng", *(metric(baseline[key, model]) for model in methods)),
            ("", "Theo nhóm", *(metric(mean(grouped[key, model])) for model in methods)),
        ])
    rows.append(None)
    for key, label in (("breastw", "Breastw"), ("mammography", "Mammography")):
        for phase, display in (("validation", "Xác thực"), ("test", "Kiểm tra")):
            cells = [spread(heldout[key, phase, model], stacked=True) for model in methods]
            rows.append((label if phase == "validation" else "", display, *cells))
    return table("GroupTable", "groups",
                 "AP qua năm seed. Khối trên so sánh cách chia xác thực trong cùng pool. Khối dưới tách nhóm vector cả ba tập, báo trung bình và độ lệch chuẩn mẫu.",
                 "llrrr", ("Dữ liệu", "Cách chia/tập", "Paper", "Nền", "Ghép"), rows)


def render(branch_audit=None):
    audit = read_json(REPORTS / "audit/score-audit.json")
    mechanisms = read_csv(REPORTS / "audit/mechanism-per-run.csv")
    external, timings, external_ranks = external_tables()
    tables = (dataset_table(), reproduction_table(), background_table(audit), ablation_table(mechanisms),
              pca_table(audit, branch_audit), external, rank_table(external_ranks), sensitivity_table(mechanisms), timings)
    return "% Generated by generate_tables.py from versioned research artifacts.\n\n" + "\n\n".join(tables) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--check", action="store_true", help="Compare with the committed tables without writing")
    parser.add_argument("--branch-audit", type=Path, help="Compare PCA branch statistics with an audit_scores output JSON")
    args = parser.parse_args()
    rendered = render(read_json(args.branch_audit) if args.branch_audit else None).encode("utf-8")
    if args.check:
        if args.output.read_bytes() != rendered:
            parser.error(f"Generated tables differ from {args.output}")
        print(f"Verified nine tables against research artifacts: {args.output}")
        return
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(rendered)


if __name__ == "__main__":
    main()

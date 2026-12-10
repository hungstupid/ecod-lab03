"""Build the IEEE report tables from the preserved research artifacts."""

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
EXTERNAL_METHODS = (("paper", "Paper"), ("background", "Background"),
                    ("pca", "50/50 fusion"), ("pca_only", "PCA only"))


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def decimal(value, places=5, *, signed=False):
    pattern = f"+.{places}f" if signed else f".{places}f"
    return format(value, pattern)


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
                 "Dataset sizes for Main6 (top) and the two external datasets (bottom). Feature counts reflect the selected inputs before preprocessing on individual splits.",
                 "llrrrr", ("Dataset", "Source", "Rows", "Features", "Positives", r"\% Positive"), rows)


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
        rows.extend(((label, "Our runs", *group), ("", "Original paper", *paper)))
    return table("ReproductionTable", "reproduction",
                 "ROC-AUC comparison with Table IV of the ECOD paper. Each pair of rows shows our mean and sample standard deviation across ten runs and the published mean. Both ECOD columns use the same published ECOD value.",
                 "llrrrrr", ("Dataset", "Source", "ECODPaper", "ECOD PyOD", "Isolation Forest", "LOF", "HBOS PyOD"), rows,
                 wide=True)


def background_table(audit):
    rows = []
    phases = (("validation_main6", "Main6 validation"), ("heldout_main6", "Main6 test"),
              ("validation_extended30", "Extended30 validation"), ("heldout_extended30", "Extended30 test"))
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
                 "Macro averages for ECODPaper and ECODBackground. AUC denotes ROC-AUC, and the difference is Background minus Paper.",
                 "llrrr", ("Suite and split", "Metric", "Paper", "Background", r"\(\Delta\)"), rows)


def ablation_table(mechanisms):
    by_model = defaultdict(lambda: defaultdict(list))
    for row in mechanisms:
        if row["protocol"] == "background_ablation":
            by_model[row["model"]][row["dataset"]].append(float(row["ap"]))
    rows = []
    models = (("paper", "ECODPaper"), ("smoothed_paper", "Smoothing only"),
              ("smoothed_fixed", r"Smoothing, equal weights"),
              ("smoothed_learned", "Smoothing, learned A/N weights"))
    for model, label in models:
        entries = by_model[model]
        all_scores = [mean(values) for values in entries.values()]
        without_satimage = [mean(values) for key, values in entries.items() if key != "satimage-2"]
        if len(entries) != 6 or any(len(values) != 5 for values in entries.values()):
            raise ValueError(f"Incomplete Background ablation: {model}")
        rows.append((label, metric(mean(all_scores)), metric(mean(without_satimage))))
    return table("AblationTable", "ablation", "Component ablation on the same 30 Main6 validation splits.",
                 "lrr", ("Variant", "Macro AP", r"\shortstack{Macro AP\\(excl. Satimage-2)}"), rows)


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
                 "Validation results for the individual branches and their fusion. AUC denotes ROC-AUC, and the difference is Fusion minus Original.",
                 "llrrrr", ("Suite", "Metric", "Original", "PCA only", "Fusion", r"\(\Delta\)"), rows)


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
        results.append(("", r"\(\Delta\) fusion--Background", *(metric(delta, 6, signed=True) for delta in deltas)))
        for row_id in rows_to_check:
            position = row_ids.index(row_id)
            if y_true[position] != 1:
                raise ValueError(f"Expected positive external case: {key}/{row_id}")
            values = (scores["background"][position] / d, scores["pca_only"][position], scores["pca"][position])
            places = [ranks[model][position] for model in ("background", "pca_only", "pca")]
            rank_cases.append((label, "External", str(row_id), *format_rank_case(values, places)))
    external = table("ExternalTable", "external",
                     r"External evaluation on one stratified split per dataset at seed 2026. \(\Delta\) is the difference between fusion and ECODBackground.",
                     "llrr", ("Dataset", "Model", "AP", "ROC-AUC"), results)
    timing = table("TimingTable", "timing",
                   "Fit and score times in milliseconds for one external evaluation run per dataset, excluding preprocessing.",
                   "llrr", ("Dataset", "Model", "Fit", "Score"), timings)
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
        original, pca, fused = (float(row[key]) for key in score_keys)
        require_close(fused, 0.5 * (original + pca), row["dataset"])
        if row["label"] != "1" or row["seed"] != "0":
            raise ValueError("Validation rank examples must be positive rows in seed 0")
        ranks = [float(row[key]) for key in rank_keys]
        rows.append((datasets[row["dataset"]], "Validation", row["row_id"], *format_rank_case((original, pca, fused), ranks)))
    return table("RankTable", "ranks",
                 "Rank changes for selected positive rows. Row IDs are zero-based within each snapshot. Branch scores are divided by their respective numbers of dimensions. Rank 1 is the highest score, and tied scores receive their average rank.",
                 "llrrrrrrr", ("Dataset", "Split", "Row", "Original score", "PCA score", "Fused score",
                               "Original rank", "PCA rank", "Fused rank"), [*rows, None, *external_cases], wide=True)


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
            (label, "By row", *(metric(baseline[key, model]) for model in methods)),
            ("", "By group", *(metric(mean(grouped[key, model])) for model in methods)),
        ])
    rows.append(None)
    for key, label in (("breastw", "Breastw"), ("mammography", "Mammography")):
        for phase, display in (("validation", "Validation"), ("test", "Test")):
            cells = [spread(heldout[key, phase, model], stacked=True) for model in methods]
            rows.append((label if phase == "validation" else "", display, *cells))
    return table("GroupTable", "groups",
                 "AP across five seeds. The upper block compares validation splits within the same pool. The lower block separates vector groups across all three splits and gives means and sample standard deviations.",
                 "llrrr", ("Dataset", "Split", "Paper", "Background", "Fusion"), rows)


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
    parser.add_argument("--check", action="store_true", help="Compare with the saved tables without writing")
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

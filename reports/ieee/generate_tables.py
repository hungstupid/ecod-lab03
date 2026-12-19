"""Materialize IEEE tables and the detailed Vietnamese results from verified CSV."""

from pathlib import Path
import argparse
import pandas as pd

HERE = Path(__file__).resolve().parent
T = HERE.parents[1] / "artifacts/transductive/tables"
GEN = HERE / "generated"


def read(name):
    return pd.read_csv(T / f"{name}.csv")


def make(check=False):
    def emit(path, text):
        if check:
            if path.read_text(encoding="utf-8") != text:
                raise ValueError(str(path))
        else:
            path.write_text(text, encoding="utf-8")

    def table(name, head, rows, left=1):
        fmt = "l" * left + "r" * (len(head) - left)
        line = " " + chr(92) * 2 + "\n"
        body = "".join(
            " & ".join(str(s) if isinstance(s, str) else f"{s:.4f}" for s in row) + line
            for row in rows
        )
        emit(
            GEN / f"{name}.tex",
            r"\begin{tabular}{@{}"
            + fmt
            + r"@{}}\toprule"
            + "\n"
            + " & ".join(head)
            + line
            + r"\midrule"
            + "\n"
            + body
            + r"\bottomrule\end{tabular}"
            + "\n",
        )

    macro = read("macro")
    models = macro.model.unique()
    rows = []
    for m in models:
        a = macro[macro.model == m]
        rows.append(
            [
                m,
                *a["mean"].iloc[:4],
                f"{a.iloc[2]['rank']:.2f}",
                f"{a.iloc[2].median_total_ms:.1f}",
            ]
        )
    table("macro", ["Detector", "M-AP", "M-ROC", "E-AP", "E-ROC", "Rank", "ms"], rows)
    p = read("paired")
    x = p[(p.metric == "ap") & (p.suite == "Extended30")]
    table(
        "pairs",
        ["Method", "Base", "Mean", "Median", "W/T/L", "Excl."],
        [
            [
                r.model,
                r.vs,
                r.mean,
                r.median,
                f"{r.wins}/{r.ties}/{r.losses}",
                r.without_sat,
            ]
            for r in x.itertuples()
        ],
        2,
    )
    rep = read("reproduction")
    rows = []
    for r in rep.itertuples():
        rows.append(
            [
                r.dataset[5:],
                r.model,
                r.paper_auc,
                r.R1_auc,
                r.R1_auc_delta,
                r.R2_auc,
                r.R2_auc_sd,
                r.paper_ap,
                r.R1_ap,
                r.R1_ap_delta,
                r.R2_ap,
                r.R2_ap_sd,
            ]
        )
    table(
        "repro",
        [
            "Dataset",
            "Model",
            "IV",
            "R1",
            "$\\Delta$",
            "R2",
            "SD",
            "V",
            "R1",
            "$\\Delta$",
            "R2",
            "SD",
        ],
        rows,
        2,
    )
    for suite in ["Main6", "Extended30", "Additional", "Extended30-auc"]:
        a = read(suite if suite.endswith("auc") else suite + "-ap")
        table(
            suite,
            [
                "Snapshot",
                "Paper",
                "Equal",
                "A-only",
                "A/N",
                "PC",
                "Fusion",
                "PyOD",
                "HBOS",
                "LOF",
                "IF",
            ],
            a.values.tolist(),
        )
    s = read("synthetic").pivot(index="dataset", columns="model", values="ap")
    table(
        "synthetic",
        ["Design", "Paper", "Equal", "A-only", "A/N", "PC", "Fusion"],
        s[list(models[:6])].reset_index().values.tolist(),
    )
    g = read("groups")
    g = g[(g.q == 0.9) & g.dataset.isin(read("Main6-ap").dataset)]
    table(
        "inventory",
        ["Snapshot", "$n$", "$d$", "Pos.", "Extra", "$|A|$", "PPV"],
        [
            [
                r.dataset.replace("odds-", ""),
                str(r.n),
                str(r.d),
                str(r.anomalies),
                str(r.duplicates),
                str(r.group),
                r.purity,
            ]
            for r in g.itertuples()
        ],
    )
    lines = [
        "# Kết quả toàn tập",
        "Mỗi dòng là một snapshot hoặc một thiết kế mô phỏng. A/N là Background, PC là PCA-only. R2 lấy trung bình theo seed rừng trước khi tính độ lệch chuẩn giữa các tập chỉ số. Ô trống nghĩa là không áp dụng. Thời gian trong scores tính bằng giây. Các cột auc là ROC-AUC.",
    ]
    for title, name in (
        [("Tái lập IV và V", "reproduction"), ("Tổng hợp", "macro")]
        + [
            (s + " · " + m, s + "-" + m)
            for s in ["Main6", "Extended30", "Additional"]
            for m in ["ap", "auc"]
        ]
        + [
            ("Ablation và so sánh cặp", "paired"),
            ("Phân vị", "sensitivity"),
            ("Mô phỏng", "synthetic"),
            ("Độ biến thiên Isolation Forest", "scores"),
        ]
    ):
        frame = read(name)
        if name == "scores":
            frame = frame[frame.model == "IForest"]
        if name == "reproduction":
            for m in ["auc", "ap"]:
                cols = ["dataset", "model", "n", "subset_n"] + [
                    c for c in frame if "_" + m in c
                ]
                lines.extend(
                    [
                        "## " + title + " · " + m,
                        frame[cols]
                        .astype(object)
                        .fillna("")
                        .to_markdown(index=False, floatfmt=".5f"),
                    ]
                )
        else:
            lines.extend(
                ["## " + title, frame.to_markdown(index=False, floatfmt=".5f")]
            )
    emit(HERE.parent / "results.md", "\n\n".join(lines) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    make(p.parse_args().check)

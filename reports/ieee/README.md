# ECOD Lab 03 IEEE Research Report · Group 4

The report covers the Table IV comparison, ECODBackground,
component and split sensitivity analyses, and the external PCA
evaluation on HTRU2 and PageBlocks.
[PDF](main.pdf) · [LaTeX](main.tex) · [Authors](authors.md) ·
[Lab 03 rubric review](../audit/ieee-final-review.md).

[Group 4 project demonstration (29:44)](https://drive.google.com/file/d/1F0qQ6wrvb6yq5Pcjudirg4_31UEfnBGS/view?usp=drive_link) · [Week 3 walkthrough (2:34)](https://raw.githubusercontent.com/hungstupid/ecod-lab03/8e6e161e6b44b8c6311b2d94513f0de95736c866/reports/week3/week3-review.mp4).

## Build the PDF

Use TeX Live with IEEEtran, pdfLaTeX, BibTeX, latexmk,
TeX Gyre Termes, PGF/TikZ, booktabs, xurl, and hyperref.
From the project checkout, run the command below. If using the
report sources on their own, run the same LaTeX command from the
directory containing the extracted files. The build uses
`main.tex`, `references.bib`, `sections/`, and `generated/`,
which contains the prebuilt tables and figures.

```bash
ieee_build="$(mktemp -d)"
(
  cd reports/ieee
  LC_ALL=C SOURCE_DATE_EPOCH=1796467337 FORCE_SOURCE_DATE=1 \
    latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$ieee_build" main.tex
)
```

The built PDF is `$ieee_build/main.pdf`. The
`SOURCE_DATE_EPOCH` value is the timestamp of research
record `eace8e8` and keeps the build metadata stable.
For Overleaf, place the four source items in the project
root and select pdfLaTeX.
[Build the historical Week 2 and Week 3 reports](../../docs/history.md#báo-cáo-và-bản-rà).

## Regenerate the Tables and Figures

Run the commands from the repository root. The table generator
uses the Python standard library to read the saved CSV and JSON
files and recomputes the Table IV statistics, fused scores, ranks,
and external evaluation metrics. The figure generator uses NumPy,
scikit-learn, and Matplotlib from `requirements.txt`.
[Table inputs](generate_tables.py) · [Figure inputs](generate_figures.py).

```bash
ieee_generated="$(mktemp -d)"
python reports/ieee/generate_tables.py --check
python reports/ieee/generate_tables.py --output "$ieee_generated/tables.tex"
python reports/ieee/generate_figures.py --output-dir "$ieee_generated"
```

`generated/pca-branches.json` records values derived from the
Week 3 validation scores on both suites, the verifier revision,
and the source archive hashes. After verifying the Week 3 raw
scores, pass `--branch-audit <output>/score-audit.json` to
`generate_tables.py --check` to compare the branch statistics.
Keep regenerated output in a separate directory for comparison
with the saved files. The per-entry Extended30 table in
`sections/results.tex` uses mean paired AP differences across ten
seeds from [paired.csv](../audit/paired.csv). The ECODBackground
minus ECODPaper columns use `validation` and `heldout`,
respectively. The 50/50 PCA fusion minus ECODBackground column
uses `pca_validation`.

## Verify Metrics and Replay the Study

| Task | Evidence and commands |
| --- | --- |
| Install dependencies and run the demo or one AI4I fold | [Repository README](../../README.md#cài-đặt-và-chạy) |
| Verify Main6 and Extended30 validation and held-out results | [Snapshots, labels, and variants](../week2/datasets.md) · [Validation archives](../week2/artifacts.md) · [Held-out archives](../week2/heldout-artifacts.md) · [Verifier revisions](../../docs/reproducibility.md#kiểm-lịch-sử-tuần-2-và-tuần-3) |
| Compare PCA on the same folds | [Source, row IDs, PCA state, and raw scores](../../docs/week3-handoff.md) · [Per-entry tables](../week3/README.md#kết-quả-validation) |
| Check HTRU2 and PageBlocks | [Plan, seed, and source SHA-256 hashes](../../experiments/week4-pca-plan.json) · [Metrics, raw scores, provenance, and two replays](../week4/README.md) |
| Replay the Table IV comparison | [Handoff CSV and LOF limitation](../reproduction-analysis.md) · [PyOD environment and replay commands](../../docs/reproducibility.md#đánh-giá-tương-đương-bảng-iv) |
| Review mechanism tests and grouped-split sensitivity | [Design](../../docs/audit-protocols.md) · [Results and analysis](../audit/experimental-analysis.md) |

Historical archives, configurations, and outputs record their
source revisions. Check the archive hashes before extracting
the files into a fresh working directory. The reproducibility
guide describes the locked environments and how to use the original
sources at `7992bc3`, `7a1ff16`, `511733d`, and `91dce1b`.
Current replays record their own source state and hashes. Before
submission, verify that reviewers can open the source and archive
links with their assigned accounts.

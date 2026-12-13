# Group 4 · IEEE conference report

[PDF](main.pdf) · [Source](main.tex) · [Authors](authors.md) · [Results](../results.md). Build with TeX Live, IEEEtran, TeX Gyre Termes, TikZ, booktabs, xurl and latexmk. Run these commands from the repository root.

```bash
python reports/ieee/generate_tables.py --check
cd reports/ieee
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

The prebuilt figures and tables are sufficient for LaTeX. To regenerate them after [verifying the source data](../../docs/reproducibility.md), run the following from the repository root. The table script also writes reports/results.md. Use a separate checkout for a new experiment to preserve the original evidence.

```bash
python reports/ieee/generate_tables.py
PYTHONPATH=src:. python reports/ieee/generate_figures.py
```

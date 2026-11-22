# IEEE report tuần 2

Bản hiện tại dùng IEEEtran conference, pdfLaTeX và BibTeX. Đọc
[PDF đã build](main.pdf), [nguồn LaTeX](main.tex) và
[đối chiếu tác giả](authors.md). Tuần 1 được giữ tại commit
[91dce1b](https://github.com/hungstupid/ecod-lab03/tree/91dce1bde54edfb4f4c0b7f971c9dbb3b7748fd4/reports/ieee).
Số liệu reproduction xem [báo cáo riêng](../reproduction-analysis.md).

Từ repo root, dùng cùng venv và giải nén raw artifacts tại đúng hai thư mục
mà lock chỉ định. Chuẩn bị dữ liệu theo [hướng dẫn](../../docs/week2-handoff.md).
Sinh bảng, hình và ví dụ, sau đó build PDF:

```bash
PYTHONPATH=src python reports/ieee/generate_week2.py --lock experiments/week2-lock.json
cd reports/ieee
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Generator kiểm checksum của các đầu vào được khóa, đọc mean và sample SD
từ summary đã kiểm, rồi tái tạo feature contributions AI4I từ train và xác
minh với raw scores validation. Các bảng/hình nhỏ đã có sẵn trong repo,
nên có thể build LaTeX trực tiếp, hoặc đưa main.tex, references.bib và
các file week2-*.tex, week2-deltas.pdf lên Overleaf.

Kiểm tra artifacts held-out và sinh lại các bảng test riêng từ thư mục gốc:

```bash
PYTHONPATH=src python reports/week2/verify_confirmed_test.py --input results/week2-background-test-20261122 --latex
```

Fit và score times trong bảng validation là số đo từ lượt chính thức. PDF
trên main gồm validation và held-out. Source archive của release validation
giữ PDF tại revision bàn giao. [Gói held-out](../week2/heldout-artifacts.md).

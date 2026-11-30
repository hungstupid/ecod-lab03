# IEEE report tuần 3

Tuần 3 bổ sung mô hình PCA, hai bảng validation và hai ví dụ đổi hạng.
Phần held-out tuần 2 ở mục riêng. Bảng Main6 và Extended30 sinh từ raw
scores của PR #25. Đọc nguồn và cách tính lại trong [bàn giao](../week3/README.md).
Các file week3-*.tex đã được sinh cùng PDF và cần có khi build hoặc dùng Overleaf.

## Nguồn và hướng dẫn tái sinh số liệu tuần 2

Bản hiện tại dùng IEEEtran conference, pdfLaTeX và BibTeX. Đọc
[PDF đã build](main.pdf), [nguồn LaTeX](main.tex) và
[đối chiếu tác giả](authors.md). Tuần 1 được giữ tại commit
[91dce1b](https://github.com/hungstupid/ecod-lab03/tree/91dce1bde54edfb4f4c0b7f971c9dbb3b7748fd4/reports/ieee).
Số liệu reproduction xem [báo cáo riêng](../reproduction-analysis.md).

Từ repo root, dùng cùng venv và giải nén raw artifacts tại đúng hai thư mục
mà lock chỉ định. Chuẩn bị [dữ liệu và môi trường](../../docs/week2-handoff.md)
rồi tải [gói validation](../week2/artifacts.md) và
[gói held-out](../week2/heldout-artifacts.md) theo đường dẫn trong các lệnh tải.
Sinh bảng và hình cho cả hai giai đoạn trước khi build PDF:

```bash
PYTHONPATH=src python reports/ieee/generate_week2.py --lock experiments/week2-lock.json
PYTHONPATH=src python reports/week2/verify_confirmed_test.py --input results/heldout-audit/week2-background-test-20261122 --latex
(cd reports/ieee && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex)
```

Generator kiểm checksum của các đầu vào được khóa, đọc mean và sample SD
từ summary đã kiểm, rồi tái tạo feature contributions AI4I từ train và xác
minh với raw scores validation. Các bảng/hình nhỏ đã có sẵn trong repo,
nên có thể build LaTeX trực tiếp, hoặc đưa main.tex, references.bib và
các file week2-*.tex, week2-deltas.pdf lên Overleaf.

Phân tích Satimage-2 sắp raw scores giảm dần trong từng seed và kiểm điểm
ở hai phía của hạng 14 trước khi đếm nhãn dương. Để đối chiếu mức ảnh hưởng
lên macro AP, lấy chênh lệch AP giữa hai model từ mean chưa làm tròn cho
từng entry, rồi lấy trung bình đều có và không có entry Satimage-2.
[Validation Main6](../week2/main6-summary.csv) · [Validation Extended30](../week2/extended30-summary.csv) ·
[Held-out Main6](../week2/heldout-main6-summary.csv) · [Held-out Extended30](../week2/heldout-extended30-summary.csv).

Fit và score times trong bảng validation là số đo từ lượt chính thức. PDF
gồm validation tuần 2–3 và held-out tuần 2. Source archive của release validation
giữ PDF tại revision bàn giao. [Gói held-out](../week2/heldout-artifacts.md).

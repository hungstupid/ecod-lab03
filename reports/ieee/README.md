# Báo cáo nghiên cứu IEEE · ECOD Lab03, Nhóm 4

Bản tiếng Việt gồm đối chiếu Bảng IV, đánh giá ECODBackground,
phân tích thành phần và độ nhạy, cùng phép kiểm PCA trên HTRU2
và PageBlocks. [PDF](main.pdf) · [LaTeX](main.tex) ·
[Tác giả](authors.md) · [Nghiệm thu theo đề gốc](../audit/ieee-final-review.md).

## Build bản thảo

Dùng TeX Live với IEEEtran, pdfLaTeX, BibTeX, latexmk, hỗ trợ
tiếng Việt T5 (VNTeX và babel-vietnamese), TeX Gyre Termes,
PGF/TikZ, booktabs, xurl và hyperref. Build từ checkout hoặc
gói source đã giải nén với `main.tex`, `references.bib`, `sections/`
và `generated/`. Bảng và hình đã sinh sẵn, nên build PDF
chỉ cần các tệp nêu trên.

```bash
ieee_build="$(mktemp -d)"
(
  cd reports/ieee
  LC_ALL=C SOURCE_DATE_EPOCH=1796467337 FORCE_SOURCE_DATE=1 \
    latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$ieee_build" main.tex
)
```

PDF build mới nằm trong `$ieee_build/main.pdf`. Mốc
`SOURCE_DATE_EPOCH` là thời gian commit hồ sơ nghiên cứu
`eace8e8`, dùng để giữ metadata ổn định giữa các lần build.
Với Overleaf, đưa bốn mục trên vào thư mục gốc dự án và chọn
pdfLaTeX. [Cách dựng bản IEEE tuần 2 và tuần 3 từ revision gốc](../../docs/history.md#báo-cáo-và-bản-rà).

## Sinh lại bảng và hình

Chạy từ gốc repository. Trình sinh bảng đọc CSV và JSON đã
lưu bằng thư viện chuẩn Python, tính lại thống kê Bảng IV,
điểm ghép, hạng và chỉ số cho hai bộ ngoài. Trình sinh hình dùng
NumPy, scikit-learn và Matplotlib từ `requirements.txt`.
[Inputs của bảng](generate_tables.py) · [Inputs của hình](generate_figures.py).

```bash
ieee_generated="$(mktemp -d)"
python reports/ieee/generate_tables.py --check
python reports/ieee/generate_tables.py --output "$ieee_generated/tables.tex"
python reports/ieee/generate_figures.py --output-dir "$ieee_generated"
```

`generated/pca-branches.json` lưu số liệu dẫn xuất tính từ
raw scores validation của hai suite tuần 3, cùng revision
verifier và hash gói nguồn. Khi đã chạy kiểm raw tuần 3,
thêm `--branch-audit <output>/score-audit.json` vào
`generate_tables.py --check` để đối chiếu số liệu từng nhánh.
Giữ các output dựng lại trong thư mục mới khi so với bản đã lưu.

## Kiểm chỉ số và chạy lại nghiên cứu

| Việc cần làm | Nguồn và lệnh |
| --- | --- |
| Cài dependencies, demo và một fold AI4I | [README gốc](../../README.md#cài-đặt-và-chạy) |
| Main6/Extended30 và kiểm validation, held-out | [Snapshot, nhãn và biến thể](../week2/datasets.md) · [Archive xác thực](../week2/artifacts.md) · [Archive giữ riêng](../week2/heldout-artifacts.md) · [Verifier đúng revision](../../docs/reproducibility.md#kiểm-lịch-sử-tuần-2-và-tuần-3) |
| So sánh PCA trên cùng fold | [Nguồn, mã hàng, PCA state và raw scores](../../docs/week3-handoff.md) · [Bảng theo từng mục](../week3/README.md#kết-quả-validation) |
| HTRU2 và PageBlocks | [Plan, seed và SHA-256 nguồn](../../experiments/week4-pca-plan.json) · [Chỉ số, raw scores, provenance và hai replay](../week4/README.md) |
| Tái lập Bảng IV | [CSV bàn giao và giới hạn LOF](../reproduction-analysis.md) · [Môi trường PyOD và lệnh replay](../../docs/reproducibility.md#đánh-giá-tương-đương-bảng-iv) |
| Cơ chế và độ nhạy khi tách nhóm | [Thiết kế](../../docs/audit-protocols.md) · [Kết quả và phân tích](../audit/experimental-analysis.md) |

Các archive lịch sử, cấu hình và đầu ra mang source revision
riêng. Kiểm checksum sau khi tải rồi giải nén vào thư mục
làm việc mới. Hướng dẫn tái lập ghi rõ môi trường lock và
cách dùng nguồn gốc ở `7992bc3`, `7a1ff16`, `511733d` và
`91dce1b`. Current replay ghi trạng thái và hash source riêng.
Việc truy cập archive draft và source của người chấm cần
được nhóm kiểm tra khi chuẩn bị nộp.

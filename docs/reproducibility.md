# Tái lập và kiểm chứng

Mọi lệnh chạy từ thư mục gốc. Dùng output mới cho mỗi lượt fit. Nhãn `1` biểu thị lớp bất thường và điểm lớn hơn biểu thị mẫu đáng nghi hơn. Với Main6/Extended30, test 20% cố định (seed 2026). Các seed chia riêng development pool thành train/validation. Median, lọc cột hằng, scaler, ECDF, trọng số và PCA đều học từ train. [Cách runner chuyển dữ liệu thành score và metric](week2-handoff.md#luồng-từ-dữ-liệu-đến-bảng).

## Demo và benchmark mới

Dùng [lệnh cài và demo](../README.md#cài-đặt-và-chạy) trên macOS/Linux. Các lệnh sau minh họa PowerShell với CPython 3.12. Audit của branch này chạy trên macOS 14.6.1 arm64. Bằng chứng Windows ở hồ sơ tuần 1 và tuần 3 áp dụng cho revision tương ứng. GitHub Actions chạy unit tests dự kiến trên Linux khi branch được push.

```powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m pip check
$env:PYTHONPATH = "src"
& $py -m unittest discover -s tests -q
& $py -m experiments.demo_evaluation --output results/demo-raw
& $py -m ecod_lab.evaluation.report --input results/demo-raw --output results/demo-report
& $py -m ecod_lab.data.prepare --datasets ai4i --download
& $py -m experiments.issue20_benchmark run --suite main6 --dataset ai4i --seed 0 --output results/ai4i-smoke
& $py -m experiments.issue20_benchmark verify --suite main6 --output results/ai4i-smoke
```

Benchmark mới từ các nguồn công khai. Chạy từ môi trường demo, ghi lại phiên bản và dùng thư mục riêng cho mỗi suite. Tuần 3 gọi runner Issue 20, chạy trọn fold, có đủ điểm hai nhánh. Các lệnh dưới đây fit mới toàn bộ model cho cùng protocol validation. [Manifest Extended30](../experiments/extended30-manifest.json) · [Cache và SHA-256](../data/README.md).

```bash
export PYTHONPATH=src
python -m ecod_lab.data.prepare --download
python -m experiments.issue20_benchmark run --suite main6 --output results/main6-fresh
python -m experiments.issue20_benchmark run --suite extended30 --download --output results/extended30-fresh
python -m experiments.issue20_benchmark verify --suite main6 --output results/main6-fresh
python -m experiments.issue20_benchmark verify --suite extended30 --output results/extended30-fresh
```

Chạy riêng validation tuần 2 mới với `python -m experiments.week2 run --config experiments/week2-background-main6.json --output results/week2-main6-fresh`. Dùng `week2-background-extended30.json` và `--download` cho Extended30. Dùng `python -m experiments.week2 verify --input <thư-mục-mới>` cùng source revision đã chạy. `results/<output>/per_run.csv`, `summary.csv` và điểm theo row ID chứa giá trị thực của lượt chạy mới. So benchmark mới với artifacts cũ ở mức metric và split. Thời gian phụ thuộc môi trường.

## Đánh giá tương đương Bảng IV

[CSV và SHA-256 gốc](../artifacts/reproduction-table4/) chứa 250 AUC đã ghi. Lệnh tạo lại [bảng mean, sample SD và đối chiếu với paper](../reports/reproduction-analysis.md#tạo-lại-bảng-mà-không-chạy-benchmark) chỉ cần CSV. Lượt replay audit dùng checkout `91dce1bde54edfb4f4c0b7f971c9dbb3b7748fd4`, CPython 3.12.6, NumPy 2.5.4, SciPy 1.18.1, scikit-learn 1.9.1 và PyOD 3.6.7 trên macOS. Tạo một môi trường khác với môi trường benchmark NumPy.

```bash
python3.12 -m venv .venv-reproduction
source .venv-reproduction/bin/activate
python -m pip install -r requirements.txt numpy==2.5.4 scipy==1.18.1 scikit-learn==1.9.1 pyod==3.6.7
python -m pip check
export PYTHONPATH=src
python -m ecod_lab.data.prepare --datasets breastw cardio ionosphere mammography satimage-2 --download
python -m experiments.reproduce_table4 --output results/reproduction-replay
python experiments/verify_reproduction_scores.py results/reproduction-replay
```

Để tái lập đúng code của lượt audit, tạo worktree hoặc giải nén snapshot `91dce1b`, rồi chạy hai lệnh reproduction trong cây đó với Python và `--data-dir` trỏ tuyệt đối đến môi trường và cache đã chuẩn bị. Dùng output riêng. Chấm 5 dataset × 5 model × 10 trial trong development pool 80%, stratified 60/40 trong pool, với seed 0–9. 20% test đã khóa nằm ngoài các trial. PyOD ECOD dùng tham chiếu phụ thuộc batch và phép tổng hợp riêng. Paper dùng 60/40 trên tập dữ liệu của tác giả. [Khác biệt protocol, backend và giới hạn LOF](../docs/reproduction-table4.md).

## Kiểm lịch sử tuần 2 và tuần 3

| Artifact | Revision kiểm | Package |
| --- | --- | --- |
| Tuần 2 validation và held-out | `7992bc3d3f6a6aa437b6b8fd0638a1eda356b0a5` | [Validation](../reports/week2/artifacts.md) và [held-out](../reports/week2/heldout-artifacts.md) |
| Tuần 3 validation PCA đã phục hồi | `7a1ff16c09ba3c0bfa68c3fde8b69e0dede0585b` | [Bàn giao và SHA-256](week3-handoff.md#tải-kiểm-chứng-và-dựng-bảng) |
| Mã PCA của tuần 3 và tuần 4 | `f0cb6f2f465fcffabd7ef2cd82d06eab6abddf05` | `ecod_background_pca.py`, SHA-256 LF `a0358b3eb281ba8141bb33a19e7c275ca9470f51ef0980c57a93d0264f40f1c1` |

Dùng CPython 3.14.0 và `pip install -r requirements-week2.lock` trong venv mới. Verifier held-out kiểm cả macOS 14.6.1 arm64 và ba biến luồng `OMP_NUM_THREADS`, `MKL_NUM_THREADS`, `OPENBLAS_NUM_THREADS` đều unset. Để kiểm metric/CSV, dùng `audit_scores` ở cuối trang trên dữ liệu đã giải nén. Giữ các SHA-256 khóa và source snapshots trong `experiments/week2-lock.json` cùng raw releases. Các bản sửa loader và baseline hiện tại có source hash khác. Nhóm có thể tạo worktree chỉ đọc từ các SHA ở trên. Giảng viên có thể giải nén các snapshot nguồn tương ứng và đọc file archive đã tải sẵn.

Chuẩn bị cả hai suite bằng `python -m ecod_lab.data.prepare --download` và `python -m experiments.audit_data --download --output results/data-audit-local`. Nếu macOS báo lỗi xác thực TLS, dùng CA tin cậy hiện có như `export SSL_CERT_FILE=/etc/ssl/cert.pem` rồi thử lại. Chủ repo có thể tải các archive draft bằng `gh release download` theo liên kết bảng. Đối chiếu `shasum -a 256 -c SHA256SUMS` trong từng thư mục tải, giải nén các file `.tar.gz` vào thư mục dữ liệu output mới. Người chấm chỉ cần các file đã được chia sẻ với họ để chạy verifier.

```bash
# Checkouts hoặc ZIP lịch sử dùng chung cache đã chuẩn bị.
# ECOD_DATA là đường dẫn tuyệt đối tới thư mục data.
# ECOD_RAW là đường dẫn tuyệt đối tới thư mục đã giải nén raw releases.
export PYTHONPATH=src
# Trong nguồn 7992bc3
python -m experiments.week2 verify --input "$ECOD_RAW/week2-background-main6-20261122" --data-dir "$ECOD_DATA"
python -m experiments.week2 verify --input "$ECOD_RAW/week2-background-extended30-20261122" --data-dir "$ECOD_DATA"
# Trong nguồn 7a1ff16
python -m experiments.issue20_benchmark verify --suite main6 --output "$ECOD_RAW/week3-pca-fixed-main6" --data-dir "$ECOD_DATA"
python -m experiments.issue20_benchmark verify --suite extended30 --output "$ECOD_RAW/week3-pca-fixed-extended30" --data-dir "$ECOD_DATA"
```

Để kiểm held-out bằng verifier gốc, đặt cache `raw/`, `splits/`, `extended/` dưới `data/` của nguồn `7992bc3`. Đặt hai thư mục validation `week2-background-main6-20261122` và `week2-background-extended30-20261122` dưới `results/` theo chính `output` trong lock. Có thể symlink thư mục trong checkout riêng trên macOS/Linux. Từ gốc nguồn lịch sử, chạy `PYTHONPATH=src python reports/week2/verify_confirmed_test.py --input "$ECOD_RAW/week2-background-test-20261122"`. Verifier đọc lại điểm có sẵn. Lượt audit dùng verifier không kèm `--latex`.

## Tuần 4 và audit bổ sung

Cài `requirements-week2.lock` vào môi trường Python 3.14.0 riêng, không cài PyOD trong venv này. Runner tuần 4 xác minh SHA-256 của plan, snapshot nguồn, nội dung/split và các model được ghim. Tái lập đúng revision ghi kết quả tại `511733d` hoặc chạy runner trên audit branch để kiểm lại score. [Thiết kế đã ghi trước](audit-protocols.md) · [Kết quả và trạng thái](../reports/week4/README.md).

```bash
export PYTHONPATH=src
python -m experiments.week4_pca --download --output results/week4-replay
(cd reports/week4 && shasum -a 256 -c SHA256SUMS)
python -m experiments.audit_scores --output results/week4-verified
python -m experiments.audit_mechanisms --output results/mechanisms-local
```

Đối chiếu độc lập cả raw archive và reproduction replay từ audit branch bằng `python -m experiments.audit_scores --historical "$ECOD_RAW" --reproduction results/reproduction-replay --output results/all-verified`. Bỏ `--historical` hoặc `--reproduction` khi chưa có các gói đó. Sau mỗi phép chấm, script độc lập tính AP và ROC-AUC theo nhóm đồng điểm, đối chiếu độ lệch chuẩn mẫu, macro theo dataset, thời gian lưu trong metadata và từng cặp model. [Số lượt và chi tiết](../reports/audit/score-audit.json).

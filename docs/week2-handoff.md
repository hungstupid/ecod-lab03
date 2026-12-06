# Tuần 2 · ECODBackground

Phạm vi của nhóm gồm ECODPaper, ECODBackground, Isolation Forest, LOF và
HBOS NumPy. Main6 có 6 bộ × 5 seed × 5 model = 150 lượt validation.
Extended30 có 30 entry × 10 seed × 2 bản ECOD = 600 lượt validation.
Kết quả này dùng train làm tham chiếu cố định. Reproduction tuần 1 theo
protocol riêng ở [báo cáo reproduction](../reports/reproduction-analysis.md).

Tài liệu [phương pháp](ecod-background.md), [dữ liệu Main6](../data/README.md),
[ánh xạ 30 entry](../reports/week2/datasets.md), [hồ sơ rà tuần 2 tại `8e6e161`](https://github.com/hungstupid/ecod-lab03/blob/8e6e161e6b44b8c6311b2d94513f0de95736c866/reports/week2/acceptance.md)
và [IEEE report](../reports/ieee/README.md).

## Kiểm chứng từ checkout sạch

Dùng Python 3.14.0 và dependency lock. Verifier held-out đối chiếu cả
hệ điều hành, kiến trúc, phiên bản gói và biến môi trường luồng với
`environment` trong lock. Môi trường đã kiểm là macOS 14.6.1 arm64.
Chạy các lệnh ở repo root.

```bash
gh repo clone hungstupid/ecod-lab03
cd ecod-lab03
git checkout --detach 7992bc3d3f6a6aa437b6b8fd0638a1eda356b0a5
python3.14 -m venv .venv-week2
source .venv-week2/bin/activate
python -m pip install -r requirements-week2.lock
python -m pip check
export PYTHONPATH=src
python -m unittest discover -s tests -q
python -m compileall -q src experiments tests
python tests/ecod_background_example.py
```

PowerShell dùng `$env:PYTHONPATH = "src"` và
`& .\.venv-week2\Scripts\python.exe`. Nếu Python trên macOS báo thiếu CA,
dùng bundle hệ thống có sẵn qua `export SSL_CERT_FILE=/etc/ssl/cert.pem` và
giữ xác minh TLS. Tiếp theo, chuẩn bị dữ liệu Main6 và Extended30 qua
các loader đã ghim. Các lệnh này kiểm hash nguồn, member và nội dung,
đồng thời tạo split Main6.

```bash
python -m ecod_lab.data.prepare --download
python - <<'PYTHON'
from pathlib import Path

from ecod_lab.data.benchmark import load_entry
from experiments.week2 import config

entries = config(Path("experiments/week2-background-extended30.json"))["datasets"]
for entry in entries:
    load_entry(entry, Path("data"), download=True)
print(f"Verified {len(entries)} Extended30 source entries")
PYTHON
```

Tải và giải nén các gói release rồi chạy verifier theo hai hướng dẫn dưới đây.
Source hash chuẩn LF. File dữ liệu và artifacts dùng SHA-256 theo byte.
[Validation](../reports/week2/artifacts.md) · [Held-out](../reports/week2/heldout-artifacts.md).

## Luồng từ dữ liệu đến bảng

| Bước | Điểm vào | Đầu vào và đầu ra |
| --- | --- | --- |
| Nạp dữ liệu | [`load_entry`](../src/ecod_lab/data/benchmark.py) | Entry trong manifest và gói nguồn đã kiểm hash → ma trận số `X`, nhãn riêng `y`, tên cột và ID dòng gốc. |
| Chia tập | [`fold`](../experiments/week2.py), [`validate_split`](../src/ecod_lab/data/splits.py) | Nhãn để stratify, test seed 2026 và seed của lượt chạy → vị trí train, validation và test không giao nhau. Split lưu cả vị trí lẫn ID gốc. |
| Tiền xử lý | [`make_preprocessor`](../src/ecod_lab/data/preprocessing.py) | Học median, lọc cột hằng và chuẩn hóa từ `X_train`. Chỉ transform validation hoặc test với trạng thái đã học. |
| Fit và score | [`run_one`](../experiments/run_validation.py), [models](../src/ecod_lab/models/) | `fit(X_train)` tạo tham chiếu cho ECODPaper và thêm nhóm A/N, trọng số cho ECODBackground. `decision_function(X_query)` trả một điểm hữu hạn mỗi dòng. [Config Main6](../experiments/week2-background-main6.json) khóa tham số và model. |
| Đánh giá | [`ranking_metrics`](../src/ecod_lab/evaluation/metrics.py) | Điểm hướng cao-là-bất-thường và nhãn thật → AP/ROC-AUC. Cutoff minh họa AI4I lấy phân vị 0.95 từ điểm train, dùng riêng để tạo TP/FP/FN/TN cho phần giải thích. |
| Tổng hợp | [`summarize` và `verify`](../experiments/week2.py) | Lưu điểm, nhãn, ID, seed, phiên bản, trạng thái fit và thời gian. Verifier kiểm checksum và tính lại metrics trước khi đối chiếu bảng. |

Imputer điền 0 cho cột toàn thiếu. Bước lọc loại cột hằng sau khi điền
và báo lỗi nếu mọi cột đều hằng. Chuẩn hóa đưa các đơn vị
về cùng thang cho phương pháp dùng khoảng cách như LOF. Kiểm tra tuần 1
giữ đủ số chiều gốc trong cả 30 train folds Main6. [Kết quả kiểm train folds](validation-check.json).

Để theo dõi một lượt chạy trong buổi demo, dùng ví dụ tám dòng với
[`ECODPaper`](ecod-paper.md) và ví dụ tính độc lập cho
[`ECODBackground`](ecod-background-example.md). Hai ví dụ cho thấy bước
`fit` tạo trạng thái gì và `decision_function` dùng lại trạng thái đó ra sao.

## Gói kết quả và khóa

Xem [raw packages và checksum](../reports/week2/artifacts.md). Validation đã
verify đủ 150/150 và 600/600, lỗi 0. Final test cũng verify đủ 150/150 và
600/600. Xem [bảng riêng và gói held-out](../reports/week2/heldout-artifacts.md).

SHA hiện hành: `6b508e119d7ae51be769bfb94e7275bc9297763764bb2edbdf460efea72bc07f`.

Verifier chỉ ghi proof một lần, các lần sau tính lại và đối chiếu. Lock
bàn giao chỉ định đúng đường dẫn hai gói validation. [Lock chính thức](../experiments/week2-lock.json).
Các lệnh sinh bản IEEE hiện hành đọc bảng và JSON đã kiểm. [Nguồn và bảng IEEE](../reports/ieee/README.md).

Hưng xác nhận trực tiếp nhóm đã duyệt SHA đã khóa và không cần đăng
comment. Lượt chạy này xác minh tài khoản admin và đúng SHA qua wrapper
`reports/week2/run_confirmed_test.py`. Wrapper thay bước đọc comment cho
đúng snapshot này. Source và lock của `experiments/week2.py` giữ nguyên.

Verifier held-out kiểm source, manifest, matrix, proof và summary. Runner refit cùng 60%
train, tái lập dự đoán validation và learned state rồi chấm test cố định
20%. Các seed dùng chung một tập test trên từng entry. Kết quả test ở thư
mục riêng.

### Chạy lại validation (tùy chọn)

Dùng thư mục output mới. Lượt chạy lại có timings và metadata mới, tạo một
SHA lock khác với bản bàn giao.

```bash
python experiments/week2.py run --config experiments/week2-background-main6.json --output results/week2-replay-main6 --download
python experiments/week2.py run --config experiments/week2-background-extended30.json --output results/week2-replay-extended30 --download
python experiments/week2.py lock --input results/week2-replay-main6 results/week2-replay-extended30 --output results/week2-lock-replay.json
```

## Lịch sử và phối hợp

Mốc trước tích hợp thuộc PR #16 tại `271ac81` và
[draft release v2 lịch sử](https://github.com/hungstupid/ecod-lab03/releases/tag/untagged-923e0ffff5734bb41e24).
Code, config, lock và artifacts lịch sử giữ tại các revision/release đó.
Phạm vi tuần 2 hiện chỉ nghiên cứu ECODBackground. Các yêu cầu cũ về
đối chứng hướng đã loại bỏ được thay bằng ECODPaper trong benchmark chính.

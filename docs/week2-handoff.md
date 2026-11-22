# Tuần 2 · ECODBackground

Phạm vi của nhóm gồm ECODPaper, ECODBackground, Isolation Forest, LOF và
HBOS NumPy. Main6 có 6 bộ × 5 seed × 5 model = 150 lượt validation.
Extended30 có 30 entry × 10 seed × 2 bản ECOD = 600 lượt validation.
Kết quả này dùng train làm tham chiếu cố định. Reproduction tuần 1 theo
protocol riêng ở [báo cáo reproduction](../reports/reproduction-analysis.md).

Tài liệu [phương pháp](ecod-background.md), [dữ liệu Main6](../data/README.md),
[ánh xạ 30 entry](../reports/week2/datasets.md), [nghiệm thu](../reports/week2/acceptance.md)
và [IEEE report](../reports/ieee/README.md).

## Cài và chạy

Từ checkout Git dùng Python 3.14.0 đã kiểm tra. Chạy ở repo root:

```bash
gh repo clone hungstupid/ecod-lab03
cd ecod-lab03
python3.14 -m venv .venv-week2
source .venv-week2/bin/activate
python -m pip install -r requirements-week2.lock
export PYTHONPATH=src
python -m ecod_lab.data.prepare --download
python -m unittest discover -s tests -q
python -m compileall -q src experiments tests
python tests/ecod_background_example.py
python experiments/week2.py run --config experiments/week2-background-main6.json --output results/week2-background-main6-20261122 --download
python experiments/week2.py run --config experiments/week2-background-extended30.json --output results/week2-background-extended30-20261122 --download
python experiments/week2.py verify --input results/week2-background-main6-20261122
python experiments/week2.py verify --input results/week2-background-extended30-20261122
```

PowerShell dùng `$env:PYTHONPATH = "src"` và
`& .\.venv-week2\Scripts\python.exe`. Nếu Python trên macOS báo thiếu CA,
dùng bundle hệ thống có sẵn qua `export SSL_CERT_FILE=/etc/ssl/cert.pem` và
giữ xác minh TLS. Loader kiểm hash nguồn, member và nội dung; runner sinh
split, run manifest, raw scores, model state, per-run CSV và summary.
Dùng tên output mới khi chạy lại. Source hash chuẩn LF; file dữ liệu và
artifacts dùng SHA-256 theo byte.

## Gói kết quả và khóa

Xem [raw packages và checksum](../reports/week2/artifacts.md). Validation đã
verify đủ 150/150 và 600/600, lỗi 0. Final test cũng verify đủ 150/150 và
600/600. Xem [bảng riêng và gói held-out](../reports/week2/heldout-artifacts.md).

SHA hiện hành: `6b508e119d7ae51be769bfb94e7275bc9297763764bb2edbdf460efea72bc07f`.

### Tạo lock khi chạy lại

```bash
python experiments/week2.py lock --input results/week2-background-main6-20261122 results/week2-background-extended30-20261122 --output results/week2-lock-replay.json
```

Benchmark chạy lại có timings và metadata mới nên tạo SHA lock mới. Lock bàn
giao dùng payload trong [lock chính thức](../experiments/week2-lock.json).
Verifier chỉ ghi proof một lần, các lần sau tính lại và đối chiếu. Khi dùng
gói đã khóa, giải nén đúng đường dẫn trong lock. [Nguồn và bảng IEEE](../reports/ieee/README.md)
hướng dẫn sinh bảng, hình và build PDF. Có thể kiểm bản bàn giao bằng hai
lệnh `verify` ở trên sau khi tải dữ liệu và giải nén gói tại `results/`.

Hưng xác nhận trực tiếp nhóm đã duyệt SHA đã khóa và không cần đăng
comment. Lượt chạy này xác minh tài khoản admin và đúng SHA qua wrapper
`reports/week2/run_confirmed_test.py`. Wrapper thay bước đọc comment cho
đúng snapshot này. Source và lock của `experiments/week2.py` giữ nguyên.

Kiểm lại kết quả đã đóng gói bằng:

```bash
python reports/week2/verify_confirmed_test.py --input results/week2-background-test-20261122
```

Guard kiểm source, manifest, matrix, proof và summary. Runner refit cùng 60%
train, tái lập dự đoán validation và learned state rồi chấm test cố định
20%. Các seed dùng chung một tập test trên từng entry. Kết quả test ở thư
mục riêng.

## Lịch sử và phối hợp

Mốc trước tích hợp thuộc PR #16 tại `271ac81` và
[draft release v2 lịch sử](https://github.com/hungstupid/ecod-lab03/releases/tag/untagged-923e0ffff5734bb41e24).
Code, config, lock và artifacts lịch sử giữ tại các revision/release đó.
Phạm vi tuần 2 hiện chỉ nghiên cứu ECODBackground. Các yêu cầu cũ về
đối chứng hướng đã loại bỏ được thay bằng ECODPaper trong benchmark chính.

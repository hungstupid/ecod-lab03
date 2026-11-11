# Cài và chạy phần Hưng

Chạy từ gốc repository. Cần Python và dependency trong `requirements.txt`.
Đã kiểm tra trên macOS, Python **3.14.0**, NumPy **2.3.5**, SciPy **1.18.1**,
scikit-learn **1.9.1**; ghi lại phiên bản thực tế trong mỗi lần chạy, chưa khóa
dependency. Không cần cài PyOD để chuẩn bị dữ liệu hoặc chạy ECOD của Khiêm.

Bash/zsh:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
PYTHONPATH=src python3 -m ecod_lab.data.prepare --download
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_data_experiments.py' -v
python3 -m compileall -q src/ecod_lab/data experiments tests/test_data_experiments.py
PYTHONPATH=src python3 experiments/run_validation.py --output results/validation-01
```

PowerShell (cung cấp hướng dẫn, chưa kiểm tra trên Windows):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
python -m ecod_lab.data.prepare --download
python -m unittest discover -s tests -p test_data_experiments.py -v
python -m compileall -q src/ecod_lab/data experiments tests/test_data_experiments.py
python experiments/run_validation.py --output results/validation-01
```

Có thể chuẩn bị/chạy một phần bằng `--datasets ai4i breastw`;
runner nhận `--models ecod-paper` để chọn tập con phương pháp cấu hình.
Không có chế độ chấm test. Mỗi `--output` phải là thư mục mới; không ghi đè
lượt chạy cũ. `prepare` dùng cache chỉ khi SHA-256 đúng. Nếu Python macOS báo
lỗi chứng chỉ, cấu hình CA tin cậy qua `SSL_CERT_FILE`; môi trường kiểm tra
dùng `SSL_CERT_FILE=/etc/ssl/cert.pem` khi tải, không tắt xác minh TLS.

## Dependency mô hình và metrics

[`validation.json`](validation.json) có ECOD factory thực:
`ecod_lab.models:ECODPaper`, API `fit(X_train)` / `decision_function(X_validation)`.
Ba baseline chờ factory đồng đội; `factory: null` là trạng thái bị chặn,
không phải detector giả. Mỗi chỗ thiếu chỉ ghi `run.json` với lý do, không tạo scores.
Trên `main` hiện tại, ECOD cũng chưa merge nên import sẽ được ghi nhận bị chặn.

Sau khi đồng đội bàn giao, điền `factory: "module:callable"`, `parameters`
và `score_direction: "higher"` hoặc `"lower"`. Nếu factory nhận seed, khai báo
`seed_parameter`, ví dụ `random_state`, để runner truyền seed 0–4. Factory
phải tạo đối tượng mới, không fit lại trên validation hoặc nối validation vào train.
LOF cần API chấm mẫu mới, không dùng kết quả fit chung cả hai tập.

`metrics: null` hiện ghi `scores_only`, không sinh số đo giả. Khi Phúc xác nhận
API, đặt `metrics: "module:function"`; callable nhận `(y_true, scores)` với
điểm lớn là bất thường, trả dict JSON không rỗng. Runner chỉ gọi metrics có
sẵn, không tự viết công thức. Hợp đồng này còn chờ đồng đội xác nhận; nếu API
khác, nối adapter nhỏ sau khi nhận bàn giao, không sửa API mô hình của họ.

Exit code: **0** khi mọi lượt được chọn có scores và metrics thật;
**2** khi còn blocked/scores_only/error hoặc lỗi dữ liệu. Xem `summary.json`
và từng `run.json`; không diễn giải mã 2 thành thành công đầy đủ.

## Tích hợp tạm khi dependency chưa merge

Đã kiểm thử tại detached worktree của ECOD commit
`a4b02f0c0cd6919f550227ef2a7aaeac728adcee`, chép phần Hưng vào đó, không merge
nhánh đồng đội và không đưa code của họ vào PR này. Tái lập sau khi checkout
nhánh Hưng (bash/zsh; thư mục tạm phải chưa tồn tại):

```bash
git worktree add --detach /tmp/ecod-hung-check a4b02f0c0cd6919f550227ef2a7aaeac728adcee
cp -R src/ecod_lab/data/. /tmp/ecod-hung-check/src/ecod_lab/data/
cp -R experiments/. /tmp/ecod-hung-check/experiments/
cp tests/test_data_experiments.py /tmp/ecod-hung-check/tests/
DATA_DIR="$PWD/data"
RUN_OUTPUT="$PWD/results/integration-rerun"
(cd /tmp/ecod-hung-check && PYTHONPATH=src python3 -m unittest discover -s tests -q)
(cd /tmp/ecod-hung-check && PYTHONPATH=src python3 experiments/run_validation.py --data-dir "$DATA_DIR" --output "$RUN_OUTPUT")
```

Worktree cố ý có file Hưng chưa commit; metadata ghi đúng HEAD dependency,
`worktree_dirty: true`, hash từng file runner/data và hash nguồn factory.
Lượt chạy thực tế cho **30 bộ scores validation** (6 bộ × ECOD × 5 seeds),
**90 lượt baseline bị chặn**, toàn bộ metrics còn chờ. Không chấm test.
23 tests kết hợp và compileall đã đạt. Worktree kiểm thử đã được dọn sau khi
đối chiếu đầu ra; không dùng hoặc khôi phục commit `5698aaa`.

Định dạng bàn giao ở [results/README.md](../results/README.md), phương pháp ở
[Experimental Setup](../reports/experimental-setup.md). Phúc chưa xác nhận
đọc artifact; chưa coi phần phối hợp hoặc toàn bộ issue #3 hoàn thành.

# Cài và chạy phần Hưng — issue #3

Nhánh `feat/hung-data-experiments` đã đồng bộ `main` chứa ECOD và ba baseline.
Cấu hình `validation.json` nối đủ factory và API metrics của Phúc.
Ngày 14/11/2026 đã chạy 120/120 lượt validation thật trong worktree tích hợp;
[bằng chứng kiểm tra](../docs/validation-check.json). PR #8 chứa metrics vẫn chưa
merge; checkout Hưng riêng sẽ lưu scores thật với trạng thái `scores_only` khi
chưa import được metrics. Đây không phải kết quả hoàn chỉnh có metrics.

## Môi trường và chuẩn bị

Đã kiểm tra: macOS, Python 3.14.0, NumPy 2.3.5, SciPy 1.18.1,
scikit-learn 1.9.1. `requirements.txt` thống nhất với danh sách của Phúc ở
commit `a119ef5`; đây là khoảng phiên bản tương thích, không phải lockfile.
Mỗi lượt lưu phiên bản thực tế. PyOD không cần cho mốc so sánh dùng HBOS NumPy.

Bash/zsh, từ gốc repository:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
PYTHONPATH=src python3 -m ecod_lab.data.prepare --download
PYTHONPATH=src python3 -m unittest discover -s tests -q
python3 -m compileall -q src experiments tests
```

PowerShell (hướng dẫn chưa được chạy trên Windows trong lần kiểm tra này):

```powershell
python -m venv .venv
$py = "$PWD\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
& $py -m ecod_lab.data.prepare --download
& $py -m unittest discover -s tests -q
& $py -m compileall -q src experiments tests
```

`prepare` kiểm SHA-256 kể cả khi dùng cache, kiểm kê dữ liệu và lưu 30 file
chia tập. `--datasets ai4i breastw` chọn một phần dữ liệu; `--data-dir` chọn
cache khác. Nếu Python macOS báo lỗi chứng chỉ, cấu hình CA tin cậy bằng
`SSL_CERT_FILE`; môi trường đã dùng `/etc/ssl/cert.pem`, không tắt xác minh TLS.

## Chạy chung khi metrics chưa merge

Chỉ thêm dependency đã commit của Phúc vào **worktree tạm của Hưng**; không
merge PR #8 và không chép implementation evaluation vào PR #6. Cấu hình hiện
có cùng factory/tham số với `validation-with-metrics.json` ở PR #8 `a119ef5`.
Các trường của patch tích hợp PR #8 đã được đưa vào runner; bỏ bước `git apply`.

Bash/zsh sau bước tạo venv, dùng thư mục worktree và đầu ra mới:

```bash
git fetch origin
git worktree add --detach ../ecod-hung-metrics-check HEAD
git archive a119ef516e7a0f355f938816d70021a320f2c1c8 -- src/ecod_lab/evaluation tests/test_evaluation.py | tar -x -C ../ecod-hung-metrics-check
HUNG_INTEGRATION="$PWD/../ecod-hung-metrics-check"
HUNG_PYTHON="$PWD/.venv/bin/python"
(cd "$HUNG_INTEGRATION" && PYTHONPATH=src "$HUNG_PYTHON" -m unittest discover -s tests -q)
PYTHONPATH="$HUNG_INTEGRATION/src" "$HUNG_PYTHON" "$HUNG_INTEGRATION/experiments/run_validation.py" --data-dir data --output results/validation-rerun
PYTHONPATH="$HUNG_INTEGRATION/src" "$HUNG_PYTHON" experiments/verify_validation.py --input results/validation-rerun --data-dir data --output results/validation-proof.json --report-output results/phuc-reader-rerun
```

PowerShell, sau bước dựng môi trường:

```powershell
git fetch origin
git worktree add --detach ../ecod-hung-metrics-check HEAD
$metricsArchive = Join-Path $env:TEMP ("ecod-metrics-" + [guid]::NewGuid() + ".tar")
git archive --format=tar --output=$metricsArchive a119ef516e7a0f355f938816d70021a320f2c1c8 -- src/ecod_lab/evaluation tests/test_evaluation.py
tar -xf $metricsArchive -C ../ecod-hung-metrics-check
Remove-Item $metricsArchive
$env:PYTHONPATH = "$PWD\..\ecod-hung-metrics-check\src"
& $py ../ecod-hung-metrics-check/experiments/run_validation.py --data-dir data --output results/validation-rerun
& $py experiments/verify_validation.py --input results/validation-rerun --data-dir data --output results/validation-proof.json --report-output results/phuc-reader-rerun
```

Khi metrics có trong checkout tích hợp đã được nhóm chốt, chạy trực tiếp:

```bash
PYTHONPATH=src python3 experiments/run_validation.py --output results/validation-rerun
PYTHONPATH=src python3 experiments/verify_validation.py --input results/validation-rerun --output results/validation-proof.json --report-output results/phuc-reader-rerun
```

Verifier gọi reader và metrics của Phúc, kiểm đúng 120 lượt/24 nhóm, nhãn,
row IDs, nguồn/hash, preprocessing từ train, backend sau fit, tham số thực tế
và timing. Nó không viết lại metrics hoặc diễn giải kết quả thay Phúc.
Nếu dùng revision metrics khác, khai báo `--metrics-revision <SHA>`; mã nguồn
callable phải khớp revision đó. Mỗi output phải mới, không ghi đè lượt chạy cũ.

## Cấu hình và bàn giao

- `fit(X_train)` / `decision_function(X_validation)`, không truyền nhãn.
- IF: 100 trees, `max_samples=auto`, `random_state=seed`; LOF: 20 neighbors,
  novelty mode; HBOS: 10 bins, alpha 0.1, tol 0.5, **`use_pyod=false`**.
- `model_backend` quan sát sau fit; không suy backend HBOS từ `use_pyod`.
  Lưu cả tham số yêu cầu và tham số thực tế (neighbors, samples/tree count).
- ECOD train95 và `X_validation` được lưu để Phúc giải thích ví dụ. Thời gian
  tính ngưỡng tách khỏi `fit_plus_score`, không dùng nhãn validation để chọn ngưỡng.
- Exit 0 khi mọi lượt được chọn có scores/metrics thật; exit 2 khi còn
  `scores_only`, `blocked`, `error` hoặc lỗi cấp dataset. Không thay số lỗi bằng 0.
- Có thể dùng `--models ecod-paper` để kiểm một phần. Runner không có chế độ chấm test.

Đầu ra thực tế ở `results/validation-20261114/`, reader check ở
`results/phuc-reader-check/`, đều được Git bỏ qua. Worktree audit chỉ ghép
metrics snapshot; metadata ghi đúng HEAD runner, dirty flag và hash mã nguồn.
Xem [schema](../results/README.md), [nguồn dữ liệu](../data/README.md),
[Experimental Setup](../reports/experimental-setup.md). Phúc vẫn cần review
artifact mới của Hưng; chạy qua reader không thay cho xác nhận con người.

## Tuần 2 — issue #12

Dùng [hướng dẫn tuần 2](../docs/week2-handoff.md) cho dependency lock, hai matrix, download/validation/verification/sinh bảng và test guard. Các lệnh tuần 1 bên trên vẫn là lịch sử và protocol riêng; không dùng reader tuần 1 để đọc seed 5–9 hoặc bỏ guard test.

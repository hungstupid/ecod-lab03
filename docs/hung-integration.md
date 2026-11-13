# Tích hợp với Hưng — issue #3 và #4

Nguồn đã đọc qua GitHub: branch `feat/hung-data-experiments`, commit
`dbd9a84473d74dc5d799968c8398f114fa318294`. Mã dữ liệu/runner được dùng nguyên
trạng trong thư mục cục bộ `results/hung-integration`, ngoại trừ phần mở rộng
nhỏ trong `experiments/hung-runner-evaluation.patch`. Không đưa code Người 3 vào
commit Người 4. Không thay dữ liệu hoặc chia split riêng.

## API đã nối

- Callable metrics: **`ecod_lab.evaluation:ranking_metrics`**, nhận `(y_true, scores)`
  với điểm lớn = bất thường, trả `{"ap": ..., "roc_auc": ...}` JSON.
- Reporter đọc trực tiếp NPZ của Hưng: `row_indices`, `y_true`, `raw_scores`,
  `scores`; xác minh `scores_sha256` và quan hệ đảo dấu trước khi tính lại metric.
- `complete` và `scores_only` có thể được đọc vì reporter tự tính metric từ scores.
  `blocked`/`error` hiện rõ trong báo cáo, không thay bằng 0. Nghiệm thu nghiêm
  ngặt từ chối bộ dữ liệu có các trạng thái này hoặc thiếu backend thực tế.
- Tên `ecod-paper` ánh xạ sang `ecod`, `isolation-forest` sang `iforest` để cùng
  tên với báo cáo; giữ toàn bộ metadata gốc trong provenance.
- So sánh các mô hình cùng seed còn kiểm cả trạng thái tiền xử lý, ID/nhãn,
  nguồn dữ liệu và split hash. Không suy backend PyOD từ việc thư viện được cài.

Patch bổ sung ghi backend thực sau fit, `n_neighbors_used`, ma trận đặc trưng
validation đã scale, và ngưỡng train95 cho phân tích ECOD. Ngưỡng được tính
**sau** thời gian score đã chốt, không nằm trong fit/score dùng so tốc độ.
Không chấm test; không thay API/code mô hình hoặc công thức của Hưng.
Đây là đề xuất tích hợp cụ thể đã kiểm chứng; chưa thay cho Hưng review/xác nhận.

## Tái lập khi đã tích hợp nhánh Hưng

Sau khi mã data/runner của Hưng có trong checkout cùng models/evaluation hiện
tại, chạy từ gốc repository với CPython 3.11+ và dependency chung:

```powershell
$env:PYTHONPATH = "src"
python -m pip install -r requirements.txt
git apply --check experiments/hung-runner-evaluation.patch
git apply experiments/hung-runner-evaluation.patch
python -m ecod_lab.data.prepare --download --data-dir data
python experiments/run_validation.py --config experiments/validation-with-metrics.json --data-dir data --output results/validation-rerun
python -m ecod_lab.evaluation.report --input results/validation-rerun --output reports/validation --require-complete
python experiments/explain_validation.py --input results/validation-rerun --data-dir data --output reports/cases-rerun
```

Chỉ apply patch nếu các trường này chưa được Hưng tích hợp; `--check` giúp
tránh áp sai bản. Cấu hình chung đã điền đủ factory hiện có và metrics thật;
HBOS cố định `use_pyod=false` để backend rõ ràng, không âm thầm fallback.
Không ghi đè đầu ra cũ. Nếu dùng checkout phụ để kiểm thử trước merge, đặt mã
snapshot Hưng dưới `results/hung-integration`, chép models/evaluation của
checkout hiện tại vào cùng package, rồi dùng `PYTHONPATH=results/hung-integration/src`.

## Lần chạy thực tế trong phiên này

```powershell
$env:PYTHONPATH = "results/hung-integration/src"
python -m ecod_lab.data.prepare --download --data-dir data
python results/hung-integration/experiments/run_validation.py --config experiments/validation-with-metrics.json --data-dir data --output results/week1-validation-raw
python experiments/explain_validation.py --input results/week1-validation-raw --data-dir data --output reports/week1-cases
$env:PYTHONPATH = "src"
python -m ecod_lab.evaluation.report --input results/week1-validation-raw --output reports/week1-validation --require-complete
```

Kết quả runner: `counts={"complete":120}`, `fatal_error=null`, `test_scored=false`.
Reporter: 24 nhóm, mỗi nhóm 5 seed. Bộ giải thích: 24 ví dụ thật, toàn bộ nhãn,
ID và điểm của sáu lượt ECOD seed0 khớp nguồn. 15 test data/runner của Hưng
PASS trong checkout tích hợp. Bảng/biểu đồ đã chọn nằm trong `reports/`; dữ
liệu và điểm NPZ lưu cục bộ dưới `data/` và `results/`, được Git bỏ qua.

Nguồn mã snapshot vẫn có SHA256 trong metadata; Git HEAD ghi commit main nền
và dirty flag vì mã ghép chưa commit lúc chạy. Không giả vờ kết quả sinh từ
một commit sạch hay là kết quả Hưng đã xác nhận. Khi cần phát hành kết quả
cuối, chạy lại trên commit tích hợp đã chốt và nhờ Hưng đối chiếu một bảng.

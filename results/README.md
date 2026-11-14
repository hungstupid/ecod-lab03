# Định dạng bàn giao kết quả validation

Mọi đầu ra dưới đây lưu cục bộ, không commit. Chưa có kết quả test cuối hoặc
bảng so sánh hoàn chỉnh. Xem [cách chạy lại](../experiments/README.md).

```text
results/<run-id>/
  config.json
  summary.json
  <dataset>/seed_<0..4>/<model>/
    run.json
    validation_scores.npz   # chỉ khi đã chạy model thật
    metrics.json            # chỉ khi callable metrics thật đã trả kết quả
    error.txt               # chỉ khi có exception
```

- NPZ (đọc bằng `np.load(path, allow_pickle=False)`): `row_indices` là chỉ số
  gốc 0-based theo thứ tự artifact; `y_true` là nhãn validation riêng;
  `raw_scores` là điểm nguyên gốc; `scores` đã đổi dấu nếu cần để **lớn = bất thường**.
  Các mảng cùng độ dài và thứ tự; không có điểm hoặc nhãn test trong file scores.
- `run.json`: dataset, seed train/validation, test seed 2026, nguồn/hash dữ liệu
  và file chia, cấu hình/hash, factory/tham số thực tế, thống kê tiền xử lý học
  từ train, thời gian fit/chấm validation/metrics nếu có, phiên bản Python/
  thư viện, Git HEAD/dirty flag và hash code. Model không cần `get_params`.
- `status`: `complete` có model+metrics thật; `scores_only` có model thật nhưng
  chờ metrics; `blocked` chưa gọi được dependency; `error` có exception và log.
  Không coi các trạng thái chưa đầy đủ là số đo 0 hoặc bỏ qua âm thầm.
- `summary.json`: danh sách đường dẫn lượt chạy, trạng thái, số đếm và lỗi
  cấp dataset nếu có. Từ một điểm luôn truy ngược được về cấu hình, split và
  hàng trong artifact nguồn bằng hash; không suy số thứ tự từ dataframe đã sắp xếp lại.

Đã kiểm tra mới tại `results/validation-20261114/`: **120 NPZ validation thật**,
đủ metrics từ callable của Phúc trong worktree tích hợp. Reader Phúc kiểm được
120 lượt và tạo 24 nhóm trong `results/phuc-reader-check/`. Chỉ số/nhãn/X
validation được đối chiếu với cả 30 file chia và preprocessing từ train;
không có dòng test trong scores. [Bằng chứng nhỏ](../docs/validation-check.json)
được commit, còn raw outputs được Git bỏ qua. Phúc phụ trách tổng hợp/diễn giải.

Trường bổ sung của runner Hưng:

- `model_backend`: backend sau fit; không suy từ lựa chọn `use_pyod`.
- `requested_parameters`, `effective_parameters`: giữ cả yêu cầu và trạng thái
  thật, gồm neighbors thực tế, novelty và samples/trees của IF.
- `split_content_sha256`: hash vector chỉ số chuẩn hóa, độc lập header ZIP;
  `split_sha256` tiếp tục bảo vệ file vật lý.
- `feature_names`, `retained_feature_names`: ánh xạ về cột/đơn vị nguồn;
  `X_validation` trong NPZ là ma trận sau xử lý train, hỗ trợ Phúc giải thích.
- `fit_plus_score` = fit + score_validation, không gồm tiền xử lý/metrics/I/O;
  `run_total` là thời gian toàn lượt, `analysis_threshold` riêng cho train95.
  Ngưỡng ECOD chỉ học từ điểm train, không chọn theo nhãn validation.

Phúc đã xác nhận schema/callable cũ trong review PR #6 ngày 13/11.
**Bản cập nhật vẫn chờ Phúc (`phuctran33`) review lại** backend/config/artifact.
Không đánh dấu điều kiện phối hợp của issue #3 hoàn thành trước xác nhận đó.

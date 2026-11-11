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

Đã kiểm tra cục bộ tại `results/integration-ecod-a4b02f0/`: 30 NPZ validation
thật, 90 trạng thái baseline thiếu dependency, chưa có metrics. Chỉ số/nhãn
đã đối chiếu với cả 30 file chia; không có dòng test trong scores.
Không tạo bảng/biểu đồ hoặc khẳng định hiệu năng từ các file này.

**Còn chờ Phúc (`phuctran33`) xác nhận** schema artifact và callable metrics.
Không đánh dấu điều kiện phối hợp của issue #3 hoàn thành trước xác nhận đó.

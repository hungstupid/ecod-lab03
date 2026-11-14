@hungstupid Mình đã kiểm chứng lại integration với HEAD PR #6 `e651dea`:

- Native runner đủ 120/120 lượt, verifier kiểm source/hash/split IDs/nhãn/
  X validation/preprocessing/backend/timing và saved metrics đều PASS.
- 120 vector điểm và AP/ROC-AUC khớp lần trước, max score delta = 0.0.
  Cả 30 portable split-content hashes khớp proof Hưng đã công bố.
- Đã tạo lại bảng 24 nhóm, biểu đồ và ví dụ; runtime lấy từ phép đo mới,
  đối chiếu từng ô mean/SD với fit + score_validation, không giả định thời
  gian Windows bằng lượt cũ hoặc macOS.
- Đồng bộ config `experiments/validation.json`, bỏ patch/config cũ. Reader
  giữ effective params, backend, tên cột và split content hash; kiểm metrics.json.
- Đã nhận PR #9 của Khang Hy và ghép bảng tương đương vào IEEE ở mục riêng.
  Số liệu này theo bản Khang Hy báo cáo (3 chữ số), chưa có raw trials để
  mình kiểm chứng độc lập; không gộp với 120 lượt fixed-train validation.

Đã cập nhật phần nguồn/contribution, giới hạn dữ liệu lặp và các mục pending.
37 tests checkout Phúc và 56 tests tích hợp PASS. Proof ở
`docs/integration-check-hung-head.json`; bảng mới ở `reports/week1-validation/`.
Nhờ Hưng rà lại bảng, preprocessing/thiết lập và PDF mới để xác nhận trước
khi chốt issue #4. Final test vẫn chưa chấm; chưa có thay đổi cải tiến.

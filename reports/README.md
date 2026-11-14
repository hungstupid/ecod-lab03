# Báo cáo

Phần Người 4:

- [120 lượt validation thật, bảng/biểu đồ](week1-validation/summary.md).
- [So sánh ECOD với đối chứng và phân tích lỗi](validation-analysis.md).
- [24 ví dụ thật với đóng góp từng đặc trưng](week1-cases/cases.md).
- [Tích hợp schema NPZ/runner của Hưng](../docs/hung-integration.md).
- [Đánh giá tương đương Bảng 4 của Khang Hy, PR #9](reproduction-analysis.md),
  tách riêng khỏi validation; số làm tròn được nhập tự động từ bản bàn giao.
- [Đối chiếu runtime cũ/mới](runtime-update.csv) và
  [kiểm chứng HEAD e651dea](../docs/integration-check-hung-head.json).

- [Bảng/biểu đồ minh họa tự sinh](demo-validation/summary.md) — dữ liệu tổng hợp,
  không thay 120 lượt validation thật.
- [Phân tích 2 TP và 2 lỗi](demo-analysis.md).
- [Bản nháp IEEE theo template Moodle và cách mở Overleaf](ieee/README.md).
- [Nghiệm thu, môi trường và phần chờ bàn giao](week1-handoff.md).
- [Định dạng đầu vào và cách tính bảng](../docs/evaluation.md).

Bảng thật được tạo từ file điểm bằng `python -m ecod_lab.evaluation.report`;
không gõ lại số. Reporter tạo thư mục mới để tránh giữ hình cũ. Kết quả sinh
trong `reports/demo-local/`, `reports/validation/`, `reports/validation-final/`
được bỏ qua bởi Git; bộ demo đã chọn tại `demo-validation/` được lưu để rà PR.

Phần lý thuyết ECOD, trích dẫn xuất bản, công thức, ví dụ tính tay và đối chiếu
PyOD được chuẩn bị tại [`docs/ecod-paper.md`](../docs/ecod-paper.md), phù hợp
đưa vào báo cáo tuần 1. Tài liệu chưa đưa ra kết luận hiệu năng vì chưa đánh
giá trên dữ liệu thực nghiệm của nhóm.

Khi tổng hợp kết quả, ghi rõ mỗi bảng dùng PyOD, quy trình tái hiện theo lô
dữ liệu hay dùng tập huấn luyện làm tham chiếu cố định; nêu cách chia và chỉ số đánh giá.
Không trình bày điểm từ hai quy trình như kết quả tương đương.

## Danh sách rà soát phần ECOD

- [x] Lệnh kiểm tra trong [`tests/README.md`](../tests/README.md) chạy hết, không có lỗi.
- [x] Ví dụ tính tay 8 × 2 cho điểm hàng cuối xấp xỉ `4.1588830833596715`.
- [x] Tài liệu nêu nguồn và xuất bản, công thức, giới hạn, khác biệt với PyOD,
      giá trị trùng, cột hằng/độ lệch 0 và cách chấm ngoài khoảng tham chiếu.
- [x] Hai quy trình được gọi riêng: khớp và chấm trên cùng lô dữ liệu, hoặc
      khớp một lần trên tập huấn luyện rồi chấm các tập khác.
- [ ] Khang Hy và Hưng đã thống nhất cách gọi `ECODPaper` trước khi ghép vào
      chương trình thực nghiệm chung.

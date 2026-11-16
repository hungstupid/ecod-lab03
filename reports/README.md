# Báo cáo

Mỗi thành viên viết phần mình phụ trách; người 4 tổng hợp và ghép báo cáo.

- [Experimental Setup — Hưng](experimental-setup.md): nguồn dữ liệu, chia tập,
  tiền xử lý học từ train, runner validation và dependency còn chờ (Refs #3).
- [Bằng chứng kiểm tra 120 lượt thật của Hưng](../docs/validation-check.json):
  đủ backend/tham số/timing và reader Phúc đọc được 24 nhóm, chưa chấm test.
- Metrics PR #8 vẫn chưa merge. Phúc phụ trách phân tích/bảng/IEEE và review
  bản cập nhật; không tự đánh dấu phối hợp hoàn thành.

Phần lý thuyết ECOD, trích dẫn xuất bản, công thức, ví dụ tính tay và đối chiếu
PyOD được chuẩn bị tại [`docs/ecod-paper.md`](../docs/ecod-paper.md), phù hợp
đưa vào báo cáo tuần 1. Phần lý thuyết đó tách khỏi lượt validation mới của Hưng
và phần phân tích do Phúc phụ trách.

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

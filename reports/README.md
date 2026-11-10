# Báo cáo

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

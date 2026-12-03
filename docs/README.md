# Lý thuyết và phương pháp

- [Tái lập và kiểm chứng](reproducibility.md) · [Snapshot lịch sử](history.md) · [Protocol audit bổ sung](audit-protocols.md).

- [`ecod-background-pca.md`](ecod-background-pca.md): hai nhánh Background và PCA,
  API, ví dụ tính tay, giới hạn và smoke test Extended30.

- [`ecod-paper.md`](ecod-paper.md): thông tin bài báo, công thức, giới hạn,
  ví dụ tính tay, khác biệt với PyOD và hướng dẫn tái hiện theo lô hoặc dùng
  tập huấn luyện làm tham chiếu cố định.

- [`ecod-background.md`](ecod-background.md): phương pháp hiệu chỉnh nền hai
  đuôi, nguồn công thức, API tích hợp, trường hợp đặc biệt và độ phức tạp.
- [`ecod-background-example.md`](ecod-background-example.md): ví dụ 10 × 2 không
  đơn điệu, tính từng bước từ skewness/số đếm đến A/N, trọng số và điểm cuối.

Hai quy trình của `ECODPaper` dùng cùng công thức nhưng tập tham chiếu ECDF/độ lệch khác nhau.
Không gộp điểm của chúng. Trong mọi thực nghiệm, mô hình chỉ nhận đặc trưng;
nhãn được giữ riêng để đánh giá. Chỉ khớp bước tiền xử lý trên tập huấn luyện;
không dùng tập kiểm tra để chọn ngưỡng hoặc tham số.

# Lý thuyết và phương pháp

- [`ecod-paper.md`](ecod-paper.md): thông tin bài báo, công thức, giới hạn,
  ví dụ tính tay, khác biệt với PyOD và hướng dẫn tái hiện theo lô hoặc dùng
  tập huấn luyện làm tham chiếu cố định.

Hai quy trình dùng cùng công thức nhưng tập tham chiếu ECDF/độ lệch khác nhau.
Không gộp điểm của chúng. Trong mọi thực nghiệm, mô hình chỉ nhận đặc trưng;
nhãn được giữ riêng để đánh giá. Chỉ khớp bước tiền xử lý trên tập huấn luyện;
không dùng tập kiểm tra để chọn ngưỡng hoặc tham số.

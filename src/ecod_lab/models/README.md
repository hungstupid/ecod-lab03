# Mô hình

- `ecod_paper.py`: ECOD theo công thức bài báo, chỉ cần NumPy. Dùng cùng ma
  trận trong `fit` và `decision_function` để tái hiện quy trình theo lô; khớp
  trên tập huấn luyện rồi chấm các tập khác để giữ nguyên tham chiếu.

Xem [ghi chú ECOD](../../../docs/ecod-paper.md) để biết công thức, ví dụ tính
tay, khác biệt giữa các quy trình, đối chiếu với mã PyOD upstream và cách
tích hợp. Mã PyOD không được sao chép vào repository.

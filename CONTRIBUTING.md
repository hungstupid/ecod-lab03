# Hướng dẫn đóng góp

Tạo nhánh từ `main` đã cập nhật. Nếu thay đổi phụ thuộc vào một PR đang mở, lấy nhánh của PR đó làm gốc và chọn nó làm base để review đúng phần thay đổi. Mô tả mục đích, revision, lệnh đã chạy và giới hạn trong PR. Nhờ một thành viên khác kiểm tra trước khi merge.

- Chạy [test và demo](tests/README.md) trên thay đổi có liên quan. Khi sửa thuật toán, đối chiếu cả ví dụ tính tay và hành vi trên dữ liệu biên.
- Với thực nghiệm mới, ghi dataset, split, seed, môi trường, nguồn code và checksum. Dùng cùng giao thức cho mô hình và đối chứng. Fit trên train, giữ nhãn ngoài detector và giữ test ngoài bước chọn tham số.
- Lưu dữ liệu tải về và lượt chạy mới trong `data/` và `results/`. Đưa lên Git bằng chứng nghiên cứu cần chia sẻ cùng cách tái lập và nguồn trích dẫn. Giữ thông tin xác thực và môi trường ảo ở máy chạy.
- Nếu sửa báo cáo, kiểm đường dẫn tài liệu, bảng, hình và [bản build IEEE](reports/ieee/README.md).

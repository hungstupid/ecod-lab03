# Hướng dẫn đóng góp

Repository hiện chỉ có khung. Nhóm sẽ tạo issue và hạn bàn giao sau, thống nhất phạm vi trước khi bắt đầu implementation.

## Nhánh và pull request

1. Cập nhật `main` bằng `git switch main` và `git pull --ff-only origin main`.
2. Tạo nhánh bằng `git switch -c <loai>/<mo-ta-ngan>`, ví dụ `docs/ecod-theory` hoặc `feat/data-loading`. Khi đã có issue, có thể thêm số issue vào tên nhánh.
3. Chỉ sửa phần thuộc công việc đã thống nhất; commit với thông điệp nêu rõ thay đổi.
4. Push nhánh bằng `git push -u origin <ten-nhanh>` rồi mở PR vào `main`.
5. Mô tả mục đích, thay đổi, cách kiểm tra thực tế và giới hạn còn lại; liên kết issue nếu đã có. Không ghi là đã kiểm tra hoặc đã chạy khi chưa thực hiện.
6. Nhờ ít nhất một thành viên khác kiểm tra chéo, xử lý góp ý rồi mới merge. Tiếp tục công việc mới trên nhánh mới từ `main` đã cập nhật.

## Kiểm tra chéo

- Kiểm tra nội dung có đúng phạm vi, đường dẫn tài liệu có tồn tại và báo cáo có phản ánh đúng code hay không.
- Khi có thuật toán, kiểm tra bằng ví dụ tính tay và các trường hợp có ý nghĩa; ghi lại lệnh và kết quả kiểm tra. Hiện chưa có lệnh test hoặc môi trường chạy được thiết lập; không thêm test rỗng hay hàm trả kết quả giả.
- Phân biệt PyOD nguyên bản, bản sát paper và cải tiến; sửa lệch giữa paper và implementation không được nhận là ý tưởng mới.
- Mô tả riêng quy trình tái hiện và quy trình tham chiếu train cố định; so sánh trên cùng dữ liệu, cách chia và chỉ số.
- Không đưa nhãn vào detector, không dùng test để chọn tham số. Kiểm tra nguồn và giấy phép của mọi đoạn code tái sử dụng.
- Không commit dữ liệu, kết quả lớn, môi trường ảo hoặc thông tin bí mật. Ghi nguồn tải và cách tạo lại thay vì đưa các tệp lớn lên Git.

Mỗi thành viên cập nhật phần báo cáo mình phụ trách trong [reports/](reports/README.md). Các nguyên tắc chung nằm trong [README.md](README.md).

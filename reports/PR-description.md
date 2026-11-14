Refs #4

Tổng hợp đánh giá ECOD 2022: AP/ROC-AUC, bảng mean ± sample SD/runtime,
biểu đồ, ví dụ có đóng góp từng cột và bản nháp IEEE theo mẫu Moodle.

Cập nhật theo phản hồi Hưng ngày 14/11:

- Kiểm chứng native runner PR #6 HEAD `e651dea`: đủ 120 lượt thật; vector
  điểm và metric khớp lần trước (max delta=0), 30 portable split hashes khớp.
- Tạo lại 24 nhóm bảng/biểu đồ và 24 ví dụ từ artifact mới; cập nhật runtime
  theo phép đo Windows mới và kiểm từng ô mean/SD với raw runs.
- Reader kiểm saved metrics/timing, giữ backend/effective params/feature names
  và split content ID. Dùng cấu hình chung `experiments/validation.json`, bỏ patch cũ.
- Nhận PR #9 của Khang Hy, nhập tự động bảng 25 dòng ROC-AUC ba chữ số vào
  mục tương đương riêng. Raw 250 trials chưa có để Phúc kiểm chứng độc lập.
- Ghép nguồn cả bốn thành viên, bổ sung giới hạn vector X lặp và cập nhật IEEE.

Kiểm tra cập nhật: 37 tests Phúc, 56 tests tích hợp PASS; 120 raw artifacts,
24 nhóm metric/runtime và 30 split contents đã đối chiếu. HBOS validation
dùng NumPy; bảng tương đương Khang Hy báo dùng PyOD, không gộp hai protocol.

Chưa chấm final test/cải tiến. Còn chờ Hưng rà bảng/thiết lập/PDF và cả nhóm
xác nhận trước khi chốt issue #4. Không tự merge PR #6/#9 hoặc đóng issue.

Chốt thêm theo review cuối của Hưng:

- README ghi phân công/issue/reviewer và hạn bàn giao thực tế.
- IEEE có tên đầy đủ bốn tác giả và đơn vị HCMUS theo người dùng xác nhận.
- Đồng bộ nguồn PR #9 HEAD 948fc78; 25 mean/SD/trial counts không đổi. Nguồn mới báo cáo kiểm 250 raw files, nhưng Phúc chưa nhận raw artifacts để kiểm chứng độc lập; giữ rõ giới hạn trong PDF/provenance.

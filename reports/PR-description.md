Liên quan #4 — Phúc, reviewer dự kiến `@hungstupid`.

Bổ sung phần đánh giá ECOD 2022: đọc trực tiếp artifact NPZ của Hưng, tính lại
AP/ROC-AUC và tự sinh bảng trung bình/SD/thời gian, biểu đồ và ví dụ có truy vết.
Đã chạy đủ 120 lượt validation thật trên sáu dataset bằng snapshot dữ liệu
`dbd9a84`, ghép phần viết hiện có vào bản nháp IEEE theo mẫu Moodle và thống
nhất dependency/hướng dẫn chạy.

Kiểm tra: 31 test của repo và 15 test data/runner tích hợp PASS; kiểm độ phủ
120 lượt và đối chiếu 24 ví dụ thật với nguồn. Chưa chấm test cuối; không
tuyên bố đây là tái hiện chính xác paper hoặc cải tiến mới. HBOS dùng NumPy.

Code Người 3 không được chép vào PR: có config và patch nhỏ dành cho tích hợp
với runner của Hưng. Dữ liệu/điểm thô giữ cục bộ; báo cáo lưu hash và hướng
dẫn tái lập. Hưng cần đối chiếu bảng; phần tái hiện riêng và rà soát cả nhóm
vẫn chờ bàn giao. Không tự đóng issue #4 ở PR này.

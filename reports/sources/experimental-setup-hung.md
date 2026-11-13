> Nguồn: @hungstupid, branch feat/hung-data-experiments, commit dbd9a84473d74dc5d799968c8398f114fa318294. Bản gốc được giữ để ghép báo cáo; các mô tả trạng thái dưới đây là trạng thái tại commit nguồn, không phải kết quả tích hợp mới của Phúc.

# Experimental Setup — Hưng, issue #3

## Dữ liệu và căn cứ lựa chọn

Dùng Breastw, Cardio, Mammography, Satimage-2, Ionosphere và AI4I, theo
[bảng mô tả, nguồn và giấy phép](https://github.com/hungstupid/ecod-lab03/blob/dbd9a84473d74dc5d799968c8398f114fa318294/data/README.md). Đã đọc và kiểm kê cả sáu
artifact đúng SHA-256; không thiếu giá trị/cột hằng trong X của các bản này.
Đây là kiểm kê dữ liệu, không dùng thống kê toàn bộ dữ liệu để học tiền xử lý.
[Audit](https://github.com/hungstupid/ecod-lab03/blob/dbd9a84473d74dc5d799968c8398f114fa318294/docs/data-audit.json) lưu số đo nhỏ; không đưa dataset hoặc scores lên Git.

Năm bộ đầu có trong Bảng I của [paper ECOD](https://arxiv.org/html/2201.00382v3#S4.T1).
AI4I không nằm trong danh sách 30 bộ đó, đáp ứng điều kiện bộ khác paper.
AI4I là dữ liệu tổng hợp, dùng đúng 5 thông số vận hành làm X và `Machine
failure` làm y; không dùng ID, Type hoặc cờ nguyên nhân hỏng làm đặc trưng.

## Chia tập

Một lần `train_test_split` giữ test 20%, stratified theo y, `random_state=2026`.
Trên phần 80% còn lại, năm seed 0, 1, 2, 3, 4 chia train/validation 3:1,
stratified. Lưu chỉ số gốc 0-based trong NPZ, kiểm tra phủ đủ dữ liệu và không
giao chỉ số. Test giống nhau trong cả năm lần chia; chỉ thay train/validation.

| Bộ | Train | Validation | Test cố định |
| --- | ---: | ---: | ---: |
| Breastw | 409 | 137 | 137 |
| Cardio | 1098 | 366 | 367 |
| Mammography | 6709 | 2237 | 2237 |
| Satimage-2 | 3481 | 1161 | 1161 |
| Ionosphere | 210 | 70 | 71 |
| AI4I | 6000 | 2000 | 2000 |

Kích thước làm tròn theo scikit-learn. Mọi phương pháp nhận cùng file chỉ số
trong mỗi dataset/seed. Nhãn chỉ phục vụ stratification và đánh giá ngoài
detector. Năm lần chia không phải năm test độc lập.

## Tiền xử lý và quy trình đánh giá

Trên **train** của từng lần chia: học median từng cột (cột toàn thiếu được
điền 0), bỏ các cột có phương sai 0 sau điền, rồi học `StandardScaler`.
Nếu tất cả cột trở thành hằng, báo lỗi thay vì tạo điểm giả. Validation chỉ
được transform bằng trạng thái đó; metadata lưu median, cột giữ lại, mean/scale.
Thống kê kiểm kê toàn dataset không được dùng để quyết định cột cần bỏ.

Mỗi factory tạo detector mới, chỉ `fit(X_train)`, sau đó
`decision_function(X_validation)`. Cùng tiền xử lý/cách chia áp dụng cho mọi
model; hướng điểm được khai báo rõ và chuẩn hóa lớn = bất thường. Các factory
có tham số ngẫu nhiên nhận seed được khai báo trong cấu hình, không tự suy
tham số từ nhãn. Chưa chọn/tối ưu tham số và **chưa transform/chấm test**.

Quy trình chung này dùng train làm tham chiếu cố định; không nối validation
hoặc test vào tham chiếu, không gọi fit lại khi chấm. Nó được mô tả tách khỏi
quy trình tái hiện của đồng đội dùng một lô để tạo phân phối và chấm chính lô
đó. Không ghép kết quả hai quy trình thành một bảng so sánh tương đương.

## Ghi nhận lượt chạy và trạng thái bàn giao

Runner lưu scores/nhãn/chỉ số validation, cấu hình, nguồn/hash, seed, thời
gian, phiên bản code/thư viện và lỗi theo [schema artifact](https://github.com/hungstupid/ecod-lab03/blob/dbd9a84473d74dc5d799968c8398f114fa318294/results/README.md).
Thời gian fit và chấm model tách khỏi thời gian tiền xử lý dùng chung. Chưa
kết luận tốc độ hoặc hiệu năng từ kiểm tra tích hợp.

Đã kiểm thử với ECOD của Khiêm commit `a4b02f0` trong detached worktree tạm,
không merge code đồng đội vào nhánh Hưng. Kết quả kiểm tra: 15 tests phần Hưng,
23 tests khi ghép dependency, compileall đạt; 30 lượt ECOD validation thật
được đối chiếu chỉ số/nhãn; 90 lượt baseline ghi blocked, không có scores giả.
Môi trường thực tế: macOS, Python 3.14.0, NumPy 2.3.5, SciPy 1.18.1,
scikit-learn 1.9.1. Mỗi artifact ghi phiên bản thực tế, không giả định môi
trường người khác giống hệt.

Còn chờ factory Isolation Forest/LOF/HBOS, metrics và xác nhận định dạng từ
Phúc; do đó chưa chạy được đầy đủ 6 × 4 × 5 lượt có metrics. API/schema trong
cấu hình là đề xuất bàn giao, chưa được tự coi là nhóm đã thống nhất. Chưa
chấm test cuối; chưa triển khai cải tiến tuần 2. Issue #3 còn mở.

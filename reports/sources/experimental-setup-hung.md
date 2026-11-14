> Source: @hungstupid, PR #6, commit e651deaa9d041e01d7760036e571696657ed4c19. Snapshot for report integration; historical status statements belong to the source author.

# Experimental Setup — Hưng, issue #3

## Dữ liệu, lý do lựa chọn và chất lượng

Dùng Breastw, Cardio, Mammography, Satimage-2, Ionosphere và AI4I theo
[nguồn, kích thước, nhãn và giấy phép](https://github.com/hungstupid/ecod-lab03/blob/e651deaa9d041e01d7760036e571696657ed4c19/data/README.md). Năm bộ đầu có trong
Bảng I của [paper ECOD v3](https://arxiv.org/html/2201.00382v3#S4.T1); chúng
bao phủ nhiều kích thước, số chiều và tỷ lệ lớp hiếm để đối chiếu trên các
bài toán đã được nghiên cứu. AI4I không có trong danh sách 30 bộ đó, bổ sung
miền vận hành máy với năm thông số có đơn vị rõ. Thêm dataset không phải cải
biến thuật toán và không chứng minh khả năng tổng quát cho toàn bộ công nghiệp.

Loader giữ đúng artifact cố định của PyOD/ADBench/UCI và kiểm SHA-256,
kích thước, nhãn nhị phân, số bất thường và giá trị không hữu hạn. Các mirror
không được nhận là giống từng byte với dữ liệu tác giả paper đã chạy. AI4I
có giấy phép CC BY 4.0 theo UCI; giấy phép riêng năm artifact mirror chưa
xác minh. Repository không phân phối lại dữ liệu.

AI4I chỉ dùng Air temperature [K], Process temperature [K], Rotational speed
[rpm], Torque [Nm], Tool wear [min] làm X. `Machine failure` giữ riêng làm y;
loại UDI/UID, Product ID, Type và TWF/HDF/PWF/OSF/RNF bằng allowlist. Không
suy lại nhãn từ các cờ nguyên nhân hỏng. Với năm benchmark còn lại, giữ y=1
là ngoại lệ theo artifact và thứ tự cột nguồn; không tự gộp lại nhãn bản gốc.

Đã kiểm sáu bộ: không có giá trị thiếu hoặc cột hằng trong X. Median và bỏ
cột hằng là bước phòng vệ; trong cả 30 train folds đều giữ nguyên số cột
9/21/6/36/33/5. Kiểm kê toàn dữ liệu không được dùng để học tham số xử lý.
Có vector X trùng trong nguồn, đặc biệt 3335 hàng Mammography là bản lặp
của vector đã có và một vector có cả hai nhãn. Đây là giới hạn dữ liệu; không
tự sửa nhãn hoặc deduplicate sau khi xem kết quả. Trùng X không chứng minh
hai hàng thuộc cùng một đối tượng, vì định danh đối tượng không được cung cấp.

## Chia tập và phòng rò rỉ

Giữ test 20%, stratified theo y, `random_state=2026`. Trên 80% còn lại,
train/validation chia 3:1, stratified, với năm seed 0–4. Tỷ lệ xấp xỉ
60/20/20 do làm tròn của `train_test_split`.

| Bộ | Train | Validation | Test cố định |
| --- | ---: | ---: | ---: |
| Breastw | 409 | 137 | 137 |
| Cardio | 1098 | 366 | 367 |
| Mammography | 6709 | 2237 | 2237 |
| Satimage-2 | 3481 | 1161 | 1161 |
| Ionosphere | 210 | 70 | 71 |
| AI4I | 6000 | 2000 | 2000 |

Chỉ số 0-based theo thứ tự hàng artifact được lưu trong NPZ; manifest có
nguồn, seed, số lượng, số nhãn và hash file. Kiểm tra phủ đủ dữ liệu, không
trùng ID trong mỗi lần chia và test giống nhau cả năm lần. Mọi mô hình dùng
cùng chỉ số trong một dataset/seed. Năm lần chia không phải năm test độc lập.
Những vector đặc trưng trùng có thể xuất hiện ở các tập khác nhau dù row IDs
không giao nhau; protocol hiện tại là chia theo hàng, chưa phải chia theo nhóm
đối tượng. Vì vậy không khẳng định loại trừ mọi dạng phụ thuộc giữa các mẫu.

Trên train của mỗi seed: học median từng cột, điền 0 cho cột toàn thiếu,
bỏ cột có phương sai 0 sau điền, rồi học `StandardScaler`. Median cung cấp
quy tắc ổn định khi phát sinh thiếu; bỏ cột hằng tránh chiều suy biến; scaling
đặt các đơn vị khác nhau trên thang so sánh cho LOF dựa trên khoảng cách.
Cùng pipeline được dùng cho mọi mô hình để tránh lợi thế do xử lý riêng.
Các bước này không khử tương quan hoặc sửa nhiễu nhãn. Nếu mọi cột train đều
hằng, dừng với lỗi, không tạo điểm giả.

Validation chỉ transform bằng trạng thái train. Không truyền y vào detector,
không transform/chấm test, không dùng test chọn tham số. Thống kê đã học,
thứ tự/tên cột giữ lại được lưu để kiểm chứng mapping và truy vết AI4I về đơn vị gốc.

## Điều kiện thực nghiệm dùng chung

Quy trình **fixed-train validation**: factory mới cho từng dataset/seed/model,
chỉ `fit(X_train)` rồi `decision_function(X_validation)`. Không nối tập mới vào
tham chiếu hoặc fit lại khi chấm. Quy trình này tách khỏi nghiên cứu tái hiện
paper của Khang Hy; kết quả không được gộp như các protocol tương đương.

Cấu hình `experiments/validation.json` tái sử dụng các factory/tham số Phúc
đã nối ở PR #8 `a119ef5`: ECODPaper; Isolation Forest 100 trees,
max_samples=auto, random_state theo seed; LOF 20 neighbors, novelty=True;
HBOS 10 bins, alpha 0.1, tol 0.5, **NumPy (`use_pyod=false`)**.
Đây là cấu hình cố định của mốc so sánh hiện tại, không phải tham số tối ưu
đã tìm bằng nhãn validation hoặc test. Không sửa implementation của đồng đội.

Ghi backend sau fit từ trạng thái mô hình, tham số yêu cầu và tham số thực tế:
LOF `n_neighbors_used`; IF số samples và trees. Hướng điểm theo adapter đã
kiểm tra là lớn = bất thường; không đảo dấu theo AUC thu được.
AP/ROC-AUC gọi `ecod_lab.evaluation:ranking_metrics` của Phúc.

`fit` đo riêng lệnh fit, `score_validation` đo riêng chấm validation;
`fit_plus_score` là tổng hai đại lượng, loại đọc dữ liệu, preprocessing,
metrics, I/O và phân tích. `run_total` là thời gian toàn lượt gồm các việc đó
trong run_one, còn `preprocessing_seconds` là chi phí dùng chung theo fold.
ECOD train95 phục vụ phân tích mô tả của Phúc, không tối ưu bằng nhãn;
`analysis_threshold` được ghi riêng, không làm sai thời gian so sánh mô hình.
Không trộn runtime từ máy/backend khác hoặc loại lượt chậm để làm đẹp kết quả.

## Khả năng tái lập và kết quả đã thực hiện

Ngày 14/11/2026: **120/120 lượt validation thật**, 6 bộ × 4 model × 5 seed,
backend đúng NumPy cho ECOD/HBOS và sklearn cho IF/LOF. Đã dùng reader Phúc
kiểm 120 lượt/24 nhóm, đối chiếu source SHA, chỉ số/nhãn, X validation,
trạng thái xử lý train, metric, backend và timing; không có dòng test trong scores.
Bằng chứng nhỏ ở [validation-check.json](https://github.com/hungstupid/ecod-lab03/blob/e651deaa9d041e01d7760036e571696657ed4c19/docs/validation-check.json);
raw scores và dữ liệu chỉ lưu cục bộ.

Mã runner thực nghiệm là commit `e5aca42`; metrics từ PR #8 commit `a119ef5`
chỉ ghép trong detached worktree. Mã metrics chưa merge, nên metadata ghi
HEAD runner và dirty flag thật, kèm hash từng file runner/data/factory/metrics.
Không mang implementation Phúc vào PR #6. Phúc đã xác nhận schema cũ trong
review PR #6 ngày 13/11; artifact mới vẫn chờ Phúc review lại, không tự nhận đã được duyệt.

Môi trường: macOS, Python 3.14.0, NumPy 2.3.5, SciPy 1.18.1, scikit-learn 1.9.1.
33 tests trên nhánh Hưng và 50 tests với dependency đã commit đều đạt,
compileall đạt. Test ZIP repacking chứng minh hash byte có thể đổi khi header
đổi mà vector chỉ số vẫn giữ nguyên. `split_content_sha256` chuẩn hóa tên tập,
độ dài và int64 little-endian để so nội dung; vẫn giữ file SHA cho toàn vẹn
artifact. Không đổi thuật toán chia. Windows NPZ gốc không có tại đây để so
trực tiếp; kết quả so mảng 30 files Windows/macOS trước đó là xác nhận của Phúc
trong review, không nhận là phép kiểm mới của Hưng.

Giới hạn: năm split chồng lấp nên độ dao động không phải CI độc lập; dữ liệu
có vector lặp/nhiễu nhãn; AI4I là dữ liệu tổng hợp và chia ngẫu nhiên không
chứng minh dự báo tương lai. Runtime phụ thuộc môi trường và ties có thể nhạy
thư viện/số học. Chưa làm cải tiến tuần 2 hoặc chấm test cuối.

Lệnh cài/chạy và cách ghép dependency an toàn ở [experiments/README.md](https://github.com/hungstupid/ecod-lab03/blob/e651deaa9d041e01d7760036e571696657ed4c19/experiments/README.md).
Còn chờ PR #8/metrics trong checkout chung và Phúc kiểm tra chéo bản cập nhật;
không tự merge PR, đóng issue hoặc đánh dấu nghiệm thu nhóm đã hoàn thành.

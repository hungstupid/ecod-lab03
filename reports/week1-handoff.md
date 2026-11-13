# Bàn giao Phúc — issue #4, ECOD 2022, tuần 1

Branch `feat/week1-evaluation-report`;
[issue #4](https://github.com/hungstupid/ecod-lab03/issues/4), assignee
`@phuctran33`, reviewer/kiểm tra chéo `@hungstupid`.
Hạn bản nháp đầy đủ: **15/11/2026, 20:00 giờ Việt Nam**. Phần Người 3 dùng đúng
commit `dbd9a84473d74dc5d799968c8398f114fa318294`; không tự chia lại dữ liệu.

## Đã bàn giao

- AP/ROC-AUC tính bằng thư viện, có giải thích, kiểm tay, xử lý nhãn một lớp/
  NaN/Inf và khai báo chiều điểm; không tự đảo dấu sau khi thấy AUC thấp.
- Đọc trực tiếp schema NPZ Hưng đã đề xuất; kiểm hash, chiều điểm, ID/nhãn,
  trạng thái tiền xử lý, backend và cấu hình. API metrics để Hưng nối là
  `ecod_lab.evaluation:ranking_metrics`.
- **120/120 lượt validation thật hoàn tất**, không chấm test; bảng đủ 24 nhóm
  gồm trung bình/SD mẫu của AP/AUC và fit/score/total qua seed 0–4, cùng PR/ROC
  và biểu đồ. [Xem bảng](week1-validation/summary.md).
- **24 ví dụ thật** từ sáu dataset seed0, mỗi dataset có 2 TP và 2 lỗi, với
  ID nguồn, giá trị đặc trưng gốc, xác suất đuôi và đóng góp theo nhánh thắng.
  Có đối chiếu lại toàn bộ điểm validation của sáu lượt này với nguồn.
  [Xem ví dụ](week1-cases/cases.md) và [phân tích](validation-analysis.md).
- Bản nháp IEEE theo đúng link Moodle, ghép tài liệu Khiêm/Khang Hy/Hưng và
  phần Phúc; bảng nhập trực tiếp từ LaTeX tự sinh. Nguồn Hưng lưu riêng để
  không nhận là Phúc viết thay phần dữ liệu. Đã build PDF bằng Tectonic 0.15.0.
  [Mở PDF](ieee/main.pdf), [source/cách dùng Overleaf](ieee/README.md).
- README và một `requirements.txt` chung; [hướng dẫn chạy tích hợp](../docs/hung-integration.md),
  cấu hình model/metric cụ thể và patch nhỏ để log backend/ngưỡng/đặc trưng.

## Xác minh đã thực hiện

**31 test của repo PASS**, gồm 14 test ECOD/baseline đã có và 17 test phần đánh
giá. **15 test dữ liệu/runner của Hưng PASS** trong snapshot tích hợp cục bộ.
`compileall` và kiểm tra whitespace được chạy trước commit.
Kiểm độ phủ thật với `--require-complete` cho 120 lượt thành công.
Các 120 fixture trong unittest là dữ liệu tạm riêng, không dùng làm kết quả thật.

Môi trường thực tế: CPython **3.11.7**, NumPy **2.3.5**, SciPy **1.17.1**,
scikit-learn **1.8.0**, Matplotlib **3.10.8**, Windows x64.
`python` mặc định trỏ MSYS thiếu pip; phiên này dùng CPython tại
`C:\Users\Phuc Tran\AppData\Local\Programs\Python\Python311\python.exe`.
HBOS cố định **NumPy**; không giả vờ là backend PyOD.

Dữ liệu gốc/checksum/split ở `data/`, điểm NPZ và mã tích hợp ở `results/`, đều
bị Git bỏ qua. Chỉ lưu báo cáo và hình đã chọn trong Git. Provenance có hash
input, metadata gốc từng lượt, hash code nguồn và dirty flag đúng thực tế;
chạy tích hợp trước commit nên không nhận là sinh từ một commit sạch.
Thời gian đo một lần mỗi split có nhiễu/khởi tạo; không loại lượt chậm.

## Còn cần người khác xác nhận trước khi chốt issue

- Hưng đọc giao diện/patch và đối chiếu ít nhất một bảng với điểm gốc.
  Bộ file cụ thể đã sẵn sàng; đây chưa phải xác nhận của Hưng.
- Khang Hy bàn giao phần tái hiện/tương đương riêng để ghép; bảng hiện tại là
  **validation fixed-train**, không thay cho tái hiện Table 4 của paper.
- Cả nhóm rà nội dung bốn phần, tên/đơn vị thành viên và bản PDF trên template.
- Khi mở PR, Phúc yêu cầu review từ `@hungstupid`. Không dùng `Closes #4` để
  tự chốt issue khi các điều kiện kiểm tra chéo chưa xong.

Chưa triển khai cải tiến tuần 2, chưa quay video và chưa chấm test cuối.

# Phân tích thực nghiệm validation — ECOD 2022

Nguồn số duy nhất là [bảng tự sinh](week1-validation/summary.md) và
[`per_run.csv`](week1-validation/per_run.csv), đủ **120 lượt** = 6 dataset × 4
phương pháp × 5 lần chia. Tham số trong `experiments/validation.json`.
Đây là lần chạy tích hợp của Phúc trên mã dữ liệu/chia tập của Hưng tại commit
`e651deaa9d041e01d7760036e571696657ed4c19`; không nhận là artifact Hưng tự bàn giao
hoặc tái hiện đúng thiết lập paper. Test cuối không được transform/chấm.

Kiểm chứng ngày 14/11: toàn bộ 120 vector điểm, nhãn và AP/AUC khớp lần tích
hợp trước với sai khác điểm lớn nhất **0.0**. 30 content hash split trùng
`docs/validation-check.json` của Hưng; file SHA vẫn dùng để bảo vệ NPZ. Bảng
và hình đã tạo lại từ native runner mới; thời gian là phép đo mới trên Windows,
không giả định bằng lượt cũ hoặc thời gian trên macOS. Xem
[`runtime-update.csv`](runtime-update.csv) và
[proof](../docs/integration-check-hung-head.json).

## ECOD tốt và kém ở đâu?

ECOD có AP trung bình cao nhất trong bốn phương pháp trên Breastw và Mammography.
Breastw có AP khoảng 0.9798 và ROC-AUC 0.9884, gần Isolation Forest về hai chỉ số;
IF có AUC trung bình cao hơn nhẹ. Không nhận chênh lệch nhỏ là có ý nghĩa thống kê.
Mammography là trường hợp có lợi rõ về trung bình quan sát: AP ECOD khoảng
0.4281 so với IF 0.2023, HBOS NumPy 0.1632 và LOF 0.1160; AUC ECOD khoảng
0.9091. SD AP ECOD khoảng 0.1003, nên cũng cần giữ cả năm lượt thay vì chọn seed tốt nhất.

ECOD thấp hơn IF trên Cardio ở cả AP và AUC; trên Ionosphere thấp hơn IF/LOF.
Trên Satimage-2, AP ECOD khoảng 0.0748 trong khi IF khoảng 0.9058 và HBOS NumPy
0.7095. AUC ECOD vẫn khoảng 0.8498: khả năng sắp thứ tự tổng thể tương đối tốt
không bảo đảm ưu tiên tốt ở phần đầu bảng xếp hạng khi bất thường rất hiếm.
AP ECOD trên AI4I khoảng 0.0851 so với IF 0.1533, LOF 0.1808 và HBOS 0.1168;
tỷ lệ dương validation chỉ 0.034. Đây là bằng chứng ECOD chưa đồng đều trên
các dataset này, không phải chứng minh một nguyên nhân duy nhất.

LOF trên Breastw có AUC khoảng 0.4544. Giữ nguyên kết quả và không đảo dấu sau
khi xem nhãn; chiều điểm của adapter được kiểm độc lập bằng trường hợp kiểm soát.
Kết quả thấp cần được phân tích theo dữ liệu, tiền xử lý và cấu hình novelty,
không bỏ dataset hoặc gán lỗi metric chỉ vì không như mong đợi.

## Hai phát hiện tốt và hai lỗi có bằng chứng theo từng cột

[Bảng ví dụ tự sinh](week1-cases/cases.md) có 24 trường hợp từ **seed 0 đã chọn
trước**, gồm hai TP và hai lỗi mỗi dataset. Dùng ngưỡng phân vị 95% điểm train
chỉ để gọi tên TP/FP/FN. Mỗi trường hợp đã được khớp lại với row ID, nhãn, hash
split và toàn bộ điểm validation gốc; [JSON](week1-cases/cases.json) lưu xác suất
đuôi và đóng góp của mọi cột trong nhánh thắng. Không chọn ngưỡng bằng nhãn validation.

AI4I cho bốn ví dụ có tên đặc trưng dễ đọc; ID là chỉ số hàng nguồn **0-based**:

- **TP 1784:** nhãn Machine failure=1, điểm khoảng 13.7651, vượt ngưỡng 10.5763.
  Torque=3.8 Nm đóng góp khoảng 8.6995 trong nhánh trái; Process temperature=308 K
  đóng góp khoảng 2.3914. Torque ở đuôi rất hiếm chi phối điểm cao. Không suy ra
  nguyên nhân hỏng chỉ từ các đóng góp này.
- **TP 5334:** điểm khoảng 13.5131, nhánh phải. Rotational speed=2706 rpm đóng
  góp khoảng 7.3132, Process temperature=312.6 K đóng góp khoảng 3.0791. Các đuôi
  phải cùng tạo bằng chứng xếp hạng cao và dự đoán đúng nhãn 1.
- **FP 919:** nhãn 0 nhưng điểm khoảng 19.2497. Air temperature=295.4 K và
  Process temperature=305.8 K mỗi cột đóng góp khoảng 8.6995 ở nhánh trái.
  Chúng chạm mức `log(6000)` do xác suất chặn ở `1/6000`; hiếm theo train nhưng
  nhãn cho biết không có hỏng máy. Hai nhiệt độ có thể liên quan, nhưng bốn
  ví dụ chưa đủ để kết luận tương quan là nguyên nhân FP; cần phép đo bổ sung.
- **FN 5941:** nhãn 1, điểm khoảng 4.3432 dưới ngưỡng. Torque=48.5 Nm chỉ đóng
  góp khoảng 1.6288; các giá trị còn lại có đóng góp thấp hơn. Không có đuôi
  biên đủ mạnh trong nhánh thắng. Một khả năng cần kiểm tra là điều kiện hỏng
  phụ thuộc tổ hợp các thông số, nhưng dữ liệu này chưa chứng minh giả thuyết đó.

Các ví dụ là trường hợp cực đoan được chọn theo quy tắc công khai, không phải mẫu
ngẫu nhiên đại diện. AI4I là dữ liệu tổng hợp; không áp kết luận trực tiếp cho máy thật.
Không sử dụng cột nguyên nhân hỏng để giải thích một mô hình đã vô tình nhìn nhãn.

Breastw seed 0 có 12 TP, 0 FP và 36 FN dưới ngưỡng train95 dù AP khoảng 0.9904.
Ngưỡng chọn 5% đuôi train không khớp tỷ lệ bất thường khoảng 35%; AP/AUC đo
xếp hạng và không phụ thuộc ngưỡng đó. Do không có FP, bộ chọn ghi rõ và lấy hai
FN, không tạo FP giả. Điều này cũng cho thấy phải tách đánh giá xếp hạng khỏi
hiệu quả sử dụng một ngưỡng cụ thể.

## Thời gian, độ dao động và giới hạn

Review Hưng tại [PR #8](https://github.com/hungstupid/ecod-lab03/pull/8) ghi nhận
chạy lại khác môi trường khớp AP/AUC 115/120 lượt; 5 lượt khác đều LOF/Breastw.
Phần tương đương PR #9 cũng có 9/10 trial LOF/Breastw khác AUC giữa môi trường,
tối đa khoảng 0.00375 (xem [phân tích riêng](reproduction-analysis.md)).
Đây là kết quả reviewer báo cáo, khác với kiểm tra cùng môi trường của Phúc
vốn khớp 120 vector với lần tích hợp trước. Chưa xác định nguyên nhân;
không xem đây là lỗi thuật toán hoặc kết luận bảng hiện tại sai. Giữ bảng
validation gốc, không thay chọn lọc 5 lượt; lưu ý giới hạn này khi đọc LOF/Breastw.

Ở lần chạy này ECOD có fit+score trung bình thấp hơn IF và LOF trên cả sáu bộ,
nhưng HBOS NumPy nhanh hơn ECOD trên AI4I, Mammography và Satimage-2.
Không tuyên bố ECOD luôn nhanh nhất. Đo mỗi seed một lần trên cùng máy; có
khởi tạo thư viện, lịch CPU và độ phân giải thời gian. LOF trên Cardio có SD
thời gian lớn; giữ lượt này trong bảng, không xóa để làm kết quả đẹp hơn.
Thời gian không tính tiền xử lý, tính metric, chọn ngưỡng hay giải thích.

Năm split có thể chồng lấp; SD chỉ mô tả dao động, chưa thực hiện kiểm định ý
nghĩa. HBOS dùng backend **NumPy**, không phải PyOD. Train reference cố định,
floor xác suất và thứ tự tổng hợp ECOD khác các protocol/library khác; không
so trực tiếp những con số này với Table 4 của paper như một phép tái hiện chính xác.

Tuần 2 có thể nghiên cứu hạn chế liên quan đuôi biên, quan hệ đặc trưng và độ
nhạy ngưỡng, sau khi nhóm kiểm tra lại các bằng chứng. Tuần này chưa cài hoặc
thử cải tiến và chưa sử dụng test cuối. Đã ghép phần đánh giá tương đương riêng
Khang Hy bàn giao tại PR #9; Hưng/nhóm vẫn cần rà báo cáo trước khi đóng issue #4.

Nguồn có các vector X lặp: Breastw 234, Cardio 9, Mammography 3335,
Satimage-2 2, Ionosphere 1, AI4I 0 hàng lặp sau lần xuất hiện đầu. Mammography
có một vector xuất hiện với cả hai nhãn. Các hàng khác ID vẫn có thể trùng X
qua train/validation; protocol chia theo hàng không bảo đảm độc lập theo đối
tượng. Giữ nguyên nguồn/nhãn và ghi giới hạn, không tự deduplicate để đổi kết quả.

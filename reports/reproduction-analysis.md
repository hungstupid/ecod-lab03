# Đánh giá tương đương Bảng 4 — bàn giao Khang Hy, PR #9

Đã nhận [PR #9](https://github.com/hungstupid/ecod-lab03/pull/9), commit
`948fc7877df5acf1093c68717d1c6a3ea3957f97` (HEAD được kiểm tra ngày 14/11/2026).
Phần viết của tác giả được giữ
trong [bản nguồn](sources/reproduction-table4-khanghy.md). Bảng
[`reported-comparison.csv`](reproduction-table4/reported-comparison.csv) và
LaTeX được nhập tự động từ 25 dòng của tài liệu đó, không gõ lại số.

Đây là **số liệu Khang Hy báo cáo**, làm tròn 3 chữ số; 250 trials được tác
giả mô tả là hoàn tất, không lỗi. Raw `trials.csv`/scores không nằm trong PR,
nên Phúc chưa kiểm chứng độc lập từng trial hoặc khôi phục số đầy đủ precision.
[Provenance](reproduction-table4/provenance.json) ghi revision, SHA-256 nguồn,
độ chính xác được bàn giao và giới hạn này. Không bịa AP hoặc runtime khi
tài liệu chỉ bàn giao ROC-AUC.

HEAD mới bổ sung script `verify_reproduction_scores.py` và tác giả báo cáo
đã tính lại AUC từ 250 file NPZ, sai lệch lớn nhất `0.00e+00`, không phát hiện
vấn đề. Đây là **kết quả kiểm tra do phía bàn giao báo cáo**; Phúc chưa nhận
raw artifacts để tự chạy kiểm chứng đó. Provenance giữ riêng claim này với
`independently_verified_by_phuc=false`. Đã đối chiếu cả 25 mean/SD/reference
và trial counts: không đổi so với nguồn đã ghép trước đó. Script thực nghiệm
`reproduce_table4.py` cũng không đổi giữa hai revision.

Hai dòng ECODPaper/ECOD PyOD lặp lại cùng một giá trị ECOD của paper để đối
chiếu, không phải hai kết quả ECOD khác nhau mà paper công bố. Metadata test
chỉ dùng kiểm giao tập; nhãn `test_scored=false` trong run.json tự nó không
phải bằng chứng kiểm chứng độc lập việc không chấm test.

## Tách khỏi 120 lượt validation chính

| Thiết lập | Validation fixed-train chính | Đánh giá tương đương PR #9 |
|---|---|---|
| Dataset | 6, có AI4I | 5 benchmark, không AI4I |
| Phương pháp | 4 | 5, thêm ECOD PyOD |
| Số lần chia | 5, seed 0–4 | 10, seed 0–9 |
| Tỷ lệ trên toàn dữ liệu | Khoảng 60% train / 20% val / 20% test khóa | Khoảng 48% train / 32% eval / 20% test khóa |
| HBOS | NumPy | PyOD theo tác giả xác nhận |
| Metric được bàn giao | AP, ROC-AUC, fit/score runtime | ROC-AUC mean và sample SD |
| Nguồn bằng chứng ở Phúc | Raw scores/metadata, đã tính lại | Bảng báo cáo của Khang Hy, 3 chữ số |

ECODPaper giữ tham chiếu train. ECOD PyOD là triển khai thư viện riêng có cách
tổng hợp/tham chiếu khác; không gộp hai model. Paper chấm 40% test và báo cáo
10 lần; đánh giá của nhóm bảo toàn final test 20% rồi chia 60/40 trong pool
80%, nên không phải tái hiện chính xác điều kiện paper.

## Nhận xét có thể đưa vào IEEE

Theo bản bàn giao, ECODPaper có AUC gần số tham chiếu ở Breastw (0.988 so
0.994) và Mammography (0.899 so 0.894), nhưng thấp hơn trên Ionosphere
(0.738 so 0.831) và Satimage-2 (0.883 so 0.985). ECOD PyOD lần lượt có AUC
0.780 và 0.964 ở hai bộ sau, cho thấy không thể mặc định hai implementation
tương đương. Trên Cardio, hai implementation là 0.874 và 0.928.

Những chênh lệch mô tả này không tách được ảnh hưởng của cách chia, tiền xử lý,
backend, thư viện và công thức. Không dùng SD như kiểm định thống kê; không
so trực tiếp với bảng validation chính rồi gọi là hiệu quả cải tiến. Không
dùng final test hoặc đưa bảng này vào tổng số 120 lượt fixed-train.

Phần tái hiện/tương đương đã có bàn giao để ghép báo cáo; trạng thái còn lại
là nhận raw trials nếu cần kiểm chứng lại và reviewer xác nhận nội dung.

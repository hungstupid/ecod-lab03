# Xếp hạng một bảng không nhãn

Đầu vào là X hữu hạn sau [tiền xử lý](../src/ecod_lab/data/preprocessing.py), kích thước n × d. Đầu ra là n điểm theo đúng thứ tự hàng. Tất cả mô hình dùng cùng X. Nhãn không đi vào fit, lựa chọn đuôi, xác định nhóm, PCA hay chọn siêu tham số.

## ECOD và hai kiểu gộp

[Mục 3.1–3.2, Algorithm 1 và Eq. (1)–(6)](https://arxiv.org/pdf/2201.00382) đưa vào một ma trận và trả điểm trên chính nó. Với mỗi cột đã sắp xếp, biên phải của khối bằng nhau cho số giá trị ≤ x. Lấy n trừ biên trái cho số giá trị ≥ x. Mỗi hàng i được tính đúng một lần cho từng đuôi vì chính nó thỏa cả hai bất đẳng thức. Không loại hàng đang xét. Cả hai xác suất c/n nằm trong [1/n, 1]. Đặt L và R là âm log tự nhiên của hai xác suất. Trên [1,2,3,4,5] tại 5, điểm phải là ln 5. Trên [1,2,2,4,5] tại 2, hai xác suất là 3/5 và 4/5.

[ECODPaper](../src/ecod_lab/models/ecod_paper.py) lấy moment trung tâm bậc ba chia n, rồi chia cho lũy thừa 3/2 của phương sai mẫu dùng n−1. Mã đổi thang theo lũy thừa hai khi tính moment để tránh tràn, ghép hai đầu dãy đã sắp xếp để giảm sai số khi đối xứng. Cột hằng có điểm bằng 0 và quy ước độ lệch bằng 0. T lấy L nếu lệch âm, R nếu lệch không âm. Điểm là max(ΣL, ΣR, ΣT). Công thức tích xác suất ở Eq. (3) dựa trên giả định độc lập. Các cột tương quan có thể lặp bằng chứng.

[PyOD 0.9.9](https://github.com/yzhao062/pyod/blob/v0.9.9/pyod/models/ecod.py), [3.6.7](https://github.com/yzhao062/pyod/blob/v3.6.7/pyod/models/ecod.py) và [mã tài liệu](https://pyod.readthedocs.io/en/latest/_modules/pyod/models/ecod.html) cho thấy phép max theo cột trước tổng. Khi độ lệch của thư viện bằng 0, biểu thức dấu cho L+R. Với độ lệch khác 0, đóng góp là max(L,R). Hai cột 1 đến 5 ngược thứ tự cho hàng đầu tiên ln 5 theo Paper và 2 ln 5 theo cách gộp cục bộ.

Trong [#401](https://github.com/yzhao062/pyod/issues/401), Yue Zhao giải thích động cơ chấm lại cả lô. [#426](https://github.com/yzhao062/pyod/issues/426) thảo luận tính độc lập của mẫu mới. [#453](https://github.com/yzhao062/pyod/issues/453) có phân tích của người đóng góp về thứ tự tổng và max. Phản hồi mời PR không xác nhận phiên bản đã chạy Bảng IV–V. Mỗi lần chạy dùng đối tượng PyOD mới và chỉ đọc decision_scores_ sau fit. Gọi decision_function(X) thêm lần nữa có thể tạo tham chiếu 2n.

## Học trọng số

[ECODBackground](../src/ecod_lab/models/ecod_background.py) dùng cùng xác suất. Không có số đếm giả, ngưỡng sàn hay dịch mẫu số. Seed cộng max(L,R) trên từng cột có độ lệch khác 0, cộng L+R trên cột có độ lệch đúng 0. Nhờ vậy hai cột bất thường ở hai phía khác nhau đều có thể đưa một hàng vào nhóm A. Seed chỉ để lập nhóm. A gồm mọi hàng có seed ≥ phân vị tuyến tính 90%, N là phần bù. A có thể vượt 10% do bằng điểm.

Với từng cột, ký hiệu (a,b) là trung bình (L,R) trong A và (c,f) trong N. Nếu c,f dương, chuẩn hóa (a/c,b/f) bằng cách nhân cả hai với cf. Khi đó u=af, v=bc, w trái=u/(u+v), w phải=1−w trái. Ví dụ (2,1) và (1,2) cho trọng số (0,8 và 0,2). Mỗi cột đóng góp w trái × L + w phải × R. Cộng các cột để có điểm cuối.

| Tình huống | Quy tắc |
|---|---|
| c=0, a>0 và f>0 | Giới hạn là (1,0). Trường hợp đảo chiều cho (0,1). |
| u+v=0, kể cả dạng 0/0 | Chia đều vì thiếu thông tin phân biệt. |
| A dưới 2 hoặc N dưới 3, kể cả nhóm rỗng | Chia đều theo ngưỡng tối thiểu cũ. A không rỗng với phân vị hữu hạn trên lô không rỗng. |
| A-only | Chuẩn hóa trực tiếp (a,b), chia đều nếu tổng bằng 0 hoặc A quá nhỏ. |
| Equal | Hai trọng số 0,5, không tạo nhóm. Đây là ECOD-B theo mục 4.2. |
| Dữ liệu không hữu hạn | Có thể điền thiếu trước detector. Detector từ chối NaN và vô cực. |

Sau fit, xem left_probabilities_, right_probabilities_, left_scores_, right_scores_, seed_scores_, suspect_mask_, background_mask_, group_counts_, means_A_, means_N_, contrast_ (hai tích chéo), weights_left_, weights_right_, contributions_ và decision_scores_. Các ma trận log và đóng góp được tạo khi truy cập. Không lưu lại X làm tham chiếu cho truy vấn.

## Không gian PCA

[ECODBackgroundPCA](../src/ecod_lab/models/ecod_background_pca.py) nhận X đã chuẩn hóa. Sắp thứ tự hàng cho phép fit SVD ổn định hơn, sau đó chiếu đúng thứ tự gốc. Giữ mọi giá trị kỳ dị lớn hơn σ₁ max(n,d) ε máy. Chia từng tọa độ cho σⱼ/√(n−1) rồi làm tròn 12 chữ số thập phân trước khi đếm. Đây là quy tắc độ chính xác của tọa độ. Đổi dấu trục hoán đổi hai đuôi cùng trọng số. Các giá trị kỳ dị gần nhau vẫn có thể đổi cơ sở theo thư viện. Từ chối hạng 0.

Mỗi nhánh tự tính phân phối, nhóm và trọng số. PCA-only là B(Z)/r. Fusion là 0,5 B(X)/d + 0,5 B(Z)/r. Trong demo, tổng các đóng góp đã chia số chiều và nhân hệ số của cả hai nhánh tái tạo Fusion. Xem phân tích độ phức tạp ở mục III-E của [báo cáo](../reports/ieee/main.pdf).

## Vì sao chọn đánh giá toàn tập

[ADBench, phụ lục C](https://arxiv.org/pdf/2206.09426) phân biệt trả điểm trên đầu vào với dự đoán dữ liệu mới và chọn hướng sau cho benchmark của họ. [Hướng dẫn scikit-learn](https://scikit-learn.org/stable/modules/outlier_detection.html) phân biệt outlier và novelty detection. Nhóm chọn hướng đầu để đánh giá nhật ký có sẵn. [LSCP](https://arxiv.org/abs/1812.01528), [MetaOD](https://proceedings.neurips.cc/paper/2021/hash/23c894276a2c5a16470e6a31f4618d73-Abstract.html), [PyOD](https://www.jmlr.org/papers/v20/19-011.html) và [nghiên cứu lựa chọn mô hình](https://arxiv.org/abs/2104.01422) cung cấp bối cảnh về tổ hợp, thư viện và lựa chọn mô hình. Không suy ra từ các tài liệu này rằng mọi đối chứng trong bài ECOD đều nhìn đủ X.

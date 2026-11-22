# Phân tích minh họa ECOD — dữ liệu tổng hợp, không phải benchmark

Nguồn: `experiments/demo_evaluation.py`, seed 0; bảng số và ID được tạo tự động
trong [`demo-validation/summary.md`](demo-validation/summary.md). Đây là ví dụ
kiểm chứng công cụ Người 4, không phải kết quả Breastw/Cardio/AI4I hoặc tái hiện paper.

Train có 300 hàng, 2 đặc trưng Gaussian độc lập, không dùng nhãn để fit.
Validation có 66 hàng, gồm 4 hàng gán nhãn bất thường; kịch bản cố ý chứa điểm
bình thường nằm rất xa và điểm bất thường nằm giữa phân phối. Những nhãn này
được thiết kế để kiểm tra lỗi và không đại diện một bài toán thực tế.
Ngưỡng bằng phân vị 90% điểm train, chọn trước khi xem nhãn validation.
Ngưỡng seed 0 khoảng 4.793528; điểm >= ngưỡng được xem là dự đoán bất thường.

Hai phát hiện đúng là `seed0-row60` `(8,8)` và `seed0-row61` `(-8,-8)`.
Cả hai nằm ngoài miền train ở cùng phía của hai đặc trưng. Xác suất đuôi mỗi
cột được chặn ở `1/300`, nên nhánh phải hoặc trái có tổng `2*log(300)`, bằng
khoảng 11.407565. Chúng có nhãn 1 và vượt ngưỡng; đây là hai TP. Cơ chế hai
đuôi giải thích vì sao cả cực âm lẫn cực dương đều có thể được phát hiện.

Lỗi FP `seed0-row62` `(9,9)` cũng có điểm 11.407565 nhưng nhãn 0. Điểm đuôi
biên chỉ nhận diện sự hiếm theo train, không bảo đảm trùng ý nghĩa nhãn. Do
chặn xác suất, `(8,8)` và `(9,9)` có thể hòa điểm dù độ xa khác nhau. Trong dữ
liệu thật cần kiểm tra ngoại lệ hợp lệ, sự thay đổi phân phối và ý nghĩa nhãn;
ví dụ được thiết kế này chưa xác nhận nguyên nhân nào trên dữ liệu thật.

Lỗi FN `seed0-row64` `(0,0)` có điểm khoảng 1.477630, thấp hơn ngưỡng dù nhãn
1. Điểm nằm gần giữa phân phối ở cả hai cột nên không có đuôi hiếm để ECOD
ưu tiên. Trên dữ liệu thật, bất thường cần quan hệ giữa nhiều biến có thể khó
phát hiện bằng xác suất biên; ở đây kết quả chỉ minh họa cơ chế với nhãn nhân tạo.

Hai TP có điểm rất cao nhưng chỉ số toàn tập vẫn có thể thấp vì còn FN và FP.
Không suy ra ECOD tốt hơn các baseline từ ví dụ này. Xem thêm PR/ROC và kết quả
5 seed trong bảng tự sinh; AP phụ thuộc tỷ lệ nhãn và AUC đo xếp hạng toàn tập.
Khi nhận dữ liệu thật, thay phân tích bằng ID, giá trị đặc trưng, phân phối train
và điều kiện chạy thật; giữ nguyên quy tắc chọn và công khai các trường hợp thiếu.

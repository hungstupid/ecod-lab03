# Protocol ghi trước khi chạy bổ sung

## Xác nhận PCA tuần 4

Chạy đủ HTRU2 và PageBlocks theo [plan đã khóa](../experiments/week4-pca-plan.json) và [protocol gốc](week4-pca-protocol.md). Giữ snapshot, seed 2026, stratified 80/20, ngưỡng hạng số, fit preprocessing và hai tham chiếu trên train, full SVD, chuẩn hóa tọa độ và ghép 50/50. Đối chứng chính là ECODBackground fixed-train. Chỉ đạt tiêu chí nếu cả hai ΔAP đều dương và mean ΔAP ≥ 0,01. ROC-AUC là chỉ số phụ. Báo cả hai bộ và từng Δ. Dùng phiên bản NumPy, SciPy và scikit-learn của lock tuần 2. Ghi Python, hệ điều hành, phiên bản và thời gian đo thực tế. Hash ba model và preprocessor được kiểm trước lúc chạy.

Hai so sánh bổ sung được định trước khi audit chấm các bộ này. Chạy ECODPaper fixed-train trên chính train và tập đánh giá dùng cho Background/PCA để tính Background − Paper và PCA − Paper. Đọc điểm PCA-only đã chia theo hạng từ chính model 50/50 để xem nhánh nào cung cấp tín hiệu. Các so sánh bổ sung không tham gia tiêu chí xác nhận đã đóng băng. Dùng đối chứng xoay ngẫu nhiên 50/50 của pilot Main6 cho câu hỏi về lựa chọn trục. Hai bộ mới không xuất hiện trong các tập phát triển và chưa có điểm trong các bằng chứng Git/PR đã đọc. Nhóm cần xác nhận việc sử dụng ngoài hồ sơ truy cập được trước khi gọi đây là xác nhận độc lập không điều kiện.

## Cơ chế của Background

Dùng tất cả 30 split Main6 validation đã khóa. Giữ train, preprocessing và hướng điểm cao hơn là bất thường. Chạy chuỗi theo thứ tự ECODPaper, ECODPaper với xác suất làm trơn `(count + 1)/(n + 1)`, hai đuôi làm trơn với trọng số cố định 0,5 mỗi phía, rồi ECODBackground. Hai bước đầu giữ nguyên ba nhánh và dấu skewness của paper. So sánh giữa bản làm trơn và bản trọng số cố định kiểm cách gộp đuôi. So sánh fixed và learned trên cùng hai điểm đuôi kiểm phần học trọng số từ A/N. Đối chứng A-only của pilot bổ sung so sánh khi bỏ hệ số mẫu nền N. Báo đủ các bộ, chênh lệch AP/AUC theo cặp và macro khi bỏ Satimage-2. Đây là phân tích cơ chế trên validation đã được dùng phát triển.

## Độ nhạy với các vector trùng

Thử Breastw và Mammography do số vector trùng nhiều. Dùng cùng 80% development pool, giữ ngoài toàn bộ test tuần 2. Với từng seed 0–4 lấy fold đầu của StratifiedGroupKFold 4-fold có shuffle, phân tầng theo nhãn và gán chung nhóm cho các vector X nguồn giống hệt nhau. Giữ các dòng mâu thuẫn nhãn chung một nhóm. Từ cùng train và validation trong mỗi lần, fit train-only rồi chấm ECODPaper, ECODBackground và ECODBackgroundPCA. Báo tất cả fold, kích thước, tỷ lệ dương, AP/AUC và so sánh theo mô hình với validation row-wise. Hai giao thức có thành phần mẫu khác nhau, nên mức chênh phụ thuộc cả phân bổ mẫu. Đây là thử độ nhạy trên development pool. Không dùng kết quả để chỉnh bất kỳ cấu hình nào.

### Chia nhóm xuyên suốt train, validation và test

Dùng nguyên hai snapshot Breastw và Mammography để đo độ nhạy khi tách vector giống hệt nhau ở cả ba phần. Mỗi vector gốc là một nhóm, kể cả nhóm có cả hai nhãn. Trên toàn bộ snapshot, lấy fold đầu của `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=2026)` làm test chung. Với mỗi seed 0–4, lấy fold đầu của `StratifiedGroupKFold(n_splits=4, shuffle=True, random_state=seed)` trên phần còn lại làm validation. Dùng các fold đã chọn nếu cả ba tập đều có hai lớp và tách nhóm. Nếu điều kiện sai thì ghi lỗi và giữ thiết kế. Cỡ tập phụ thuộc cỡ nhóm, đặc biệt ở Mammography. Cả ba model dùng cùng train và tiền xử lý train-only. Đo AP và ROC-AUC ở validation và test, lưu row IDs và cả ba điểm thô. Không dùng chúng để chọn model hoặc ngưỡng. Protocol này là sensitivity trên dataset đã biết, độc lập về nhóm vector trong từng split nhưng dùng lại test mới giữa các seed. Held-out lịch sử của tuần 2 vẫn ở artifact riêng.

### Đọc lại hiệu quả nhánh PCA trên điểm đã lưu

Giữ nguyên mọi score và nhãn. Dùng hạng trung bình khi hòa để tính tỷ lệ lượt rank của mẫu dương được cải thiện hoặc suy giảm. Đối chiếu số dương ở top 20 và 100 trên hai dataset tuần 4 trước/sau ghép. Trên Extended30, tính macro AP và AUC của riêng nhánh PCA đã chuẩn hóa, đồng thời phân loại số entry có AP ghép tăng/hòa/giảm so với cả hai nhánh. Kiểm độ nhạy khi bỏ đồng thời ODDS Satellite và Satimage-2 do overlap nguồn. Đây là các phân tích mô tả sau khi biết kết quả chính.

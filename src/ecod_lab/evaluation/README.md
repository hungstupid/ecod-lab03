# Đánh giá

`metrics.py` tính AP/ROC-AUC từ nhãn 0/1 và điểm; `artifacts.py` đọc/ghi và
kiểm tra kết quả; `report.py` tạo bảng CSV/Markdown/LaTeX, PR/ROC, thời gian và
ví dụ TP/FP/FN. `hung_artifacts.py` nhận NPZ nguyên dạng từ Hưng;
`explanations.py` giải thích đóng góp từng cột của nhánh ECOD thắng.
Điểm sau đổi chiều càng lớn càng bất thường.

Xem [quy ước và định dạng bàn giao](../../../docs/evaluation.md),
[lệnh chạy](../../../README.md) và [kết quả minh họa](../../../reports/demo-validation/summary.md).
Chỉ nhận validation; không dùng test tuần 1. `--require-complete` yêu cầu đúng
120 lượt thật. Không trộn backend, protocol hoặc dữ liệu minh họa với dữ liệu thật.

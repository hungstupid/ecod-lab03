# Thực nghiệm

Phần Người 4 đã chạy đủ 120 lượt thật bằng snapshot runner của Hưng; xem
[hướng dẫn tích hợp](../docs/hung-integration.md),
[config factory/metrics chung](validation.json) và
[bảng thật](../reports/week1-validation/summary.md). `explain_validation.py`
đối chiếu điểm nguồn và sinh 24 ví dụ có đóng góp từng cột.

Đã kiểm chứng lại bằng native runner PR #6 HEAD `e651dea`; không áp dụng patch
cũ. `check_validation_update.py` so với bộ điểm trước, đối chiếu portable split
hash của Hưng và kiểm bảng metric/runtime được sinh đúng từ lượt chạy mới.
`ecod_lab.evaluation.reproduction_handoff` nhập bảng Khang Hy đã báo cáo;
không trộn số liệu 250 trials với fixed-train validation.

`demo_evaluation.py` tạo 20 lượt chạy **minh họa tổng hợp** (4 phương pháp × 5 seed)
để kiểm chứng giao diện của Người 4 mà không chờ dữ liệu thật. Không phải benchmark
và không thay chương trình đọc/chia/chạy sáu dataset của Người 3.

```powershell
$env:PYTHONPATH = "src"
python experiments/demo_evaluation.py --output results/demo-raw
python -m ecod_lab.evaluation.report --input results/demo-raw --output reports/demo-local
```

Dùng thư mục đầu ra mới mỗi lần. Demo không tạo/chấm tập test cuối; nhãn chỉ
truyền vào bộ ghi kết quả. Đọc [giao diện artifact](../docs/evaluation.md) để
tích hợp runner thật bằng `write_run`.

Mỗi lần chạy sau này cần ghi mô hình/phiên bản, dữ liệu, cách chia, seed nếu có, tham số, quy trình đánh giá và commit mã nguồn. Mô tả riêng tái hiện và tham chiếu train cố định; không dùng test để chọn tham số.

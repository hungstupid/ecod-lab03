# Xử lý dữ liệu

Phần đọc dữ liệu và chia tập của Hưng (issue #3):

- `datasets.py`: nguồn cố định/SHA-256, bộ đọc MAT/NPZ/AI4I CSV, trả `Dataset.X` và `Dataset.y` riêng.
- `splits.py`: test 20% seed 2026; train/validation 3:1 trên phần còn lại, seeds 0–4; lưu/đọc và kiểm tra chỉ số dòng. `split_content_sha256` định danh nội dung chỉ số, độc lập header ZIP; không đổi cách chia.
- `preprocessing.py`: median, bỏ cột hằng và chuẩn hóa; tất cả chỉ fit trên train.
- `prepare.py`: CLI tải, kiểm kê chất lượng và lưu chỉ số; không gọi detector.

Chạy từ gốc repository: `PYTHONPATH=src python3 -m ecod_lab.data.prepare --download`.
Xem [nguồn và mô tả dữ liệu](../../../data/README.md) cùng [hướng dẫn chạy](../../../experiments/README.md).

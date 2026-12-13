# ECOD Lab 03 · Nhóm 4

**Option 2 — Model Improvement**. Với bảng đặc trưng X không nhãn, xếp hạng mọi dòng trong chính bảng đó. Điểm lớn hơn biểu thị bất thường hơn. Toàn bộ dự án dùng đánh giá transductive. Khi thêm hoặc bớt hàng, cần chấm lại cả lô. Kết quả không đo khả năng dự báo hàng tương lai.

[Báo cáo IEEE tiếng Anh](reports/ieee/main.pdf) · [Tất cả bảng kết quả](reports/results.md) · [Video demo tiếng Việt](reports/demo.mp4) · [Trình chiếu ngoại tuyến](reports/demo.html) · [Đối chiếu rubric](docs/rubric.md)

## Phương pháp

- [ECODPaper](src/ecod_lab/models/ecod_paper.py) thực hiện Algorithm 1 và Eq. (6) của [Li và cộng sự](https://arxiv.org/pdf/2201.00382). Lấy giá trị lớn nhất của ba tổng điểm trái, phải và tự động.
- [ECODBackground](src/ecod_lab/models/ecod_background.py) dùng xác suất thực nghiệm c/n. Mỗi hàng tự được tính trong cả hai đuôi, kể cả khi bằng nhau. Không làm trơn. Học trọng số trái và phải từ tương phản giữa nhóm nghi ngờ A và nhóm nền N.
- [ECODBackgroundPCA](src/ecod_lab/models/ecod_background_pca.py) học độc lập trên cột gốc và trục PCA, chia mỗi điểm cho số chiều tương ứng rồi ghép đều. [Công thức và kiểm chứng](docs/method.md).

## Kết quả

Các số dưới đây là chênh lệch trung bình theo snapshot. Main6 và Extended30 có chung năm snapshot. 33 snapshot khác nhau đã chạy đủ 10 mô hình. Nhãn chỉ đi vào kiểm tra tính toàn vẹn dữ liệu, chọn chỉ số đánh giá phụ và đo kết quả sau chấm.

| So sánh | Main6 ΔAP | Main6 ΔROC-AUC | Extended30 ΔAP | Extended30 ΔROC-AUC |
|---|---:|---:|---:|---:|
| Background − Paper | +0,1688 | +0,0361 | +0,0592 | +0,0312 |
| Background − A-only | −0,0008 | −0,0058 | +0,0025 | −0,0008 |
| Fusion − Background | +0,0587 | +0,0402 | −0,0030 | +0,0087 |

Trên Extended30, Background thắng Paper về AP ở 21 bộ, hòa 1, thua 8. Bỏ Satimage-2 còn +0,0353. Mức tăng riêng từ mẫu số N nhỏ. Fusion giảm AP trên HTRU2 và PageBlocks, hai bộ nhóm đã xem từ trước. Sự thay đổi đồng thời giao thức và công thức khiến không thể tách hiệu ứng riêng của bỏ làm trơn từ số liệu lịch sử.

## Cài đặt và chạy

Dùng Python 3.12 tại thư mục gốc. Trên PowerShell kích hoạt bằng `.venv\Scripts\Activate.ps1` rồi dùng `$env:PYTHONPATH="src"`.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
export PYTHONPATH=src
python -m unittest discover -s tests -v
python -m experiments.demo_evaluation --output results/ai4i-demo
```

Demo mặc định tải AI4I có kiểm hash. Với bảng riêng, thêm `--csv features.csv` gồm tiêu đề và chỉ cột số đặc trưng, bỏ ID và nhãn. Cần ít nhất hai hàng và một cột biến thiên. `scores.csv` xếp theo Fusion giảm dần, ghi ID hàng bắt đầu từ 0, điểm, nhóm và đóng góp của hai nhánh. Các cột chứa `_term_` cộng thành Fusion. `weights.csv` ghi hai trọng số từng cột. Dùng thư mục mới cho mỗi lượt.

```bash
python -m experiments.verify_reproduction_scores --download
python reports/ieee/generate_tables.py --check
python -m experiments.benchmark --output results/replay --download
python -m experiments.analyze --root results/replay
python -m experiments.verify_reproduction_scores --root results/replay
```

[Lệnh tái lập, cấu trúc artifact và R1/R2](docs/reproducibility.md) · [Nguồn và kích thước dữ liệu](data/README.md) · [Mã benchmark](experiments/benchmark.py) · [Mã và lệnh build IEEE](reports/ieee/README.md) · [Lịch sử](docs/history.md).

## Thành viên

Tiết Trọng Khiêm phát triển mô hình và ví dụ tính tay. Nguyễn Khang Hy phụ trách đối chứng, tái lập Bảng IV và kiểm tra PCA. Nguyễn Đức Hưng phụ trách dữ liệu, runner, tái lập và hoàn thiện IEEE tiếng Anh. Trần Thiên Phúc phụ trách đánh giá, kiểm tra chéo và tổng hợp IEEE. [Commit và PR từng thành viên](docs/history.md#đóng-góp).

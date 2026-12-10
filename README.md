# ECOD Lab 03

Đồ án Nhóm 4 nghiên cứu phát hiện ngoại lệ không giám sát trên dữ liệu bảng theo **Option 2 · Model Improvement**, dựa trên ECOD của Li và cộng sự. Đầu vào là ma trận đặc trưng, đầu ra là một điểm bất thường cho mỗi mẫu. Nhãn được giữ riêng để chia tập và tính chỉ số. [Bài báo IEEE TKDE](https://doi.org/10.1109/TKDE.2022.3159580) · [Bản công khai](https://arxiv.org/abs/2201.00382v3).

**[Đọc báo cáo IEEE tiếng Anh (PDF)](reports/ieee/main.pdf)** · [Nguồn LaTeX và cách build](reports/ieee/README.md).

[Video demo của Nhóm 4 (29:44)](https://drive.google.com/file/d/1F0qQ6wrvb6yq5Pcjudirg4_31UEfnBGS/view?usp=drive_link) · [Clip minh họa tuần 3 (2:34)](https://raw.githubusercontent.com/hungstupid/ecod-lab03/8e6e161e6b44b8c6311b2d94513f0de95736c866/reports/week3/week3-review.mp4).

## Ba mô hình

| Mô hình | Cách tính điểm |
| --- | --- |
| [ECODPaper](docs/ecod-paper.md) | Ước lượng xác suất ở hai đuôi bằng ECDF, chọn đuôi theo skewness và lấy giá trị lớn nhất của ba tổng điểm. |
| [ECODBackground](docs/ecod-background.md) | Làm trơn xác suất và học trọng số trái/phải từ hai nhóm hình thành bằng điểm sơ bộ trên train. |
| [ECODBackgroundPCA](docs/ecod-background-pca.md) | Tính điểm Background trên cột gốc và trên các trục PCA học từ train. Chia điểm mỗi nhánh theo số chiều của nó rồi ghép 50/50. |

## Kết quả chính

| Tập đánh giá | So sánh | ΔAP macro | ΔROC-AUC macro |
| --- | --- | ---: | ---: |
| Main6 held-out | Background − Paper | +0,1951 | +0,0262 |
| Extended30 held-out | Background − Paper | +0,0499 | +0,0272 |
| Main6 validation | PCA − Background | +0,0585 | +0,0383 |
| Extended30 validation | PCA − Background | −0,0106 | +0,0039 |
| HTRU2 đánh giá 80/20 | PCA − Background | −0,1758 | −0,0228 |
| PageBlocks đánh giá 80/20 | PCA − Background | −0,0194 | −0,0025 |

Khi bỏ Satimage-2, chênh lệch AP của Background trên held-out còn +0,0779 trên Main6 và +0,0247 trên Extended30. Hai suite chia sẻ một số snapshot. Mỗi bộ dùng chung test qua các seed. PCA 50/50 giảm AP trên cả hai bộ ngoài và trượt tiêu chí xác nhận đã định trước. AI4I mở rộng tập dữ liệu so với Bảng I của paper. [Phân tích và đối chứng](reports/audit/experimental-analysis.md) · [Điểm tuần 4](reports/week4/README.md) · [Tái lập Bảng IV](reports/reproduction-analysis.md).

## Cài đặt và chạy

Dùng Python 3.12. Chạy từ gốc repository hoặc ZIP mã nguồn. [Lệnh PowerShell](docs/reproducibility.md#demo-và-benchmark-mới).

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
export PYTHONPATH=src
python -m unittest discover -s tests -q
python -m experiments.demo_evaluation --output results/demo-raw
python -m ecod_lab.evaluation.report --input results/demo-raw --output results/demo-report
```

Demo tổng hợp tạo 20 lượt. Để chạy dữ liệu thực, tải AI4I và kiểm một fold Main6 gồm sáu mô hình, chấm trên validation. Dùng thư mục output mới cho mỗi lần chạy. [Nguồn AI4I](data/README.md) · [Cấu trúc đầu ra](results/README.md).

```bash
python -m ecod_lab.data.prepare --datasets ai4i --download
python -m experiments.issue20_benchmark run --suite main6 --dataset ai4i --seed 0 --output results/ai4i-smoke
python -m experiments.issue20_benchmark verify --suite main6 --output results/ai4i-smoke
```

## Mã nguồn và bằng chứng

- [Mã mô hình](src/ecod_lab/models/) · [Bộ đọc và chia dữ liệu](src/ecod_lab/data/) · [Mã đánh giá](src/ecod_lab/evaluation/) · [Runner và cấu hình](experiments/README.md) · [Tests và ví dụ tính tay](tests/README.md).
- [Chỉ dẫn kết quả và bằng chứng](reports/README.md) · [Tài liệu phương pháp](docs/README.md) · [Đối chiếu rubric](reports/audit/ieee-final-review.md).
- [Tái lập đầy đủ](docs/reproducibility.md) cho biết revision và môi trường tương ứng. Thực nghiệm lịch sử dùng Python 3.14.0 với requirements lock. Replay Bảng IV dùng Python 3.12 trong môi trường PyOD riêng.

## Thành viên

Tiết Trọng Khiêm phát triển các mô hình. Nguyễn Khang Hy phụ trách đối chứng, tái lập Bảng IV và kiểm chứng PCA độc lập. Nguyễn Đức Hưng phụ trách dữ liệu, runner, tái lập và hoàn thiện báo cáo IEEE tiếng Anh. Trần Thiên Phúc phụ trách đánh giá, kiểm tra chéo và tổng hợp IEEE. [Commit và PR theo phần đóng góp](docs/history.md#đóng-góp).

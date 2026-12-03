# ECOD Lab 03

Đồ án nghiên cứu phát hiện ngoại lệ không giám sát trên dữ liệu bảng theo **Option 2 · Model Improvement**. Mô hình học từ ma trận đặc trưng và trả một điểm cho mỗi mẫu. Điểm cao biểu thị mẫu bất thường hơn. Nhãn dùng để chia tập và tính chỉ số. [Paper của Li và cộng sự](https://doi.org/10.1109/TKDE.2022.3159580) · [Công thức và Bảng I, IV, V](https://arxiv.org/html/2201.00382v3).

- **ECODPaper** dựng ECDF hai đuôi, chọn đuôi theo skewness và lấy giá trị lớn nhất của ba tổng điểm. [Công thức và ví dụ](docs/ecod-paper.md).
- **ECODBackground** làm trơn xác suất và học trọng số trái/phải theo nhóm A/N trên train. [Cải tiến 1](docs/ecod-background.md).
- **ECODBackgroundPCA** ghép điểm ECODBackground trên cột gốc và trên các trục PCA fit từ train. Mỗi nhánh chia theo số chiều trước khi ghép 50/50. [Cải tiến 2](docs/ecod-background-pca.md).

## Cài đặt và chạy

Chạy từ thư mục gốc của checkout hoặc ZIP mã nguồn. Dùng Python 3.12 cho demo và benchmark mới, Python 3.14.0 với lock để kiểm lịch sử. PyOD chỉ cần khi replay Bảng IV. Các lệnh dưới đây dùng bash/zsh. [PowerShell](docs/reproducibility.md#demo-và-benchmark-mới) · [GitHub Actions](https://github.com/hungstupid/ecod-lab03/actions/workflows/unit-tests.yml).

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

Demo sinh 20 lượt trong `results/demo-raw` và bảng trong `results/demo-report`. Lệnh sau tải AI4I từ UCI, kiểm SHA-256, tạo split cố định rồi fit sáu mô hình trên split seed 0. `verification.json` xác nhận đủ 6 lượt và chỉ chấm validation. Mỗi lượt chạy dùng một thư mục output mới. [Nguồn Main6 và dữ liệu](data/README.md).

Nếu CPython trên macOS báo lỗi xác thực chứng chỉ khi tải dữ liệu, dùng kho CA hệ thống qua `export SSL_CERT_FILE=/etc/ssl/cert.pem` rồi chạy lại bước tải.

```bash
python -m ecod_lab.data.prepare --datasets ai4i --download
python -m experiments.issue20_benchmark run --suite main6 --dataset ai4i --seed 0 --output results/ai4i-smoke
python -m experiments.issue20_benchmark verify --suite main6 --output results/ai4i-smoke
```

## Kết quả

| Protocol | So sánh | ΔAP macro | ΔROC-AUC macro |
| --- | --- | ---: | ---: |
| Main6 held-out | Background − Paper | +0,1951 | +0,0262 |
| Extended30 held-out | Background − Paper | +0,0499 | +0,0272 |
| Main6 validation | PCA − Background | +0,0585 | +0,0383 |
| Extended30 validation | PCA − Background | −0,0106 | +0,0039 |
| HTRU2 eval 80/20 | PCA − Background | −0,1758 | −0,0228 |
| PageBlocks eval 80/20 | PCA − Background | −0,0194 | −0,0025 |

Bỏ Satimage-2, ΔAP Background − Paper held-out còn +0,0779 trên Main6 và +0,0247 trên Extended30. Hai suite chia sẻ một số snapshot, và từng entry dùng chung test qua các seed. PCA 50/50 không đạt tiêu chí định trước trên HTRU2/PageBlocks. AI4I là bộ mới so với Bảng I của paper. [Phân tích hai cải tiến và độ nhạy](reports/audit/experimental-analysis.md) · [Điểm từng dòng tuần 4](reports/week4/) · [Đánh giá tương đương Bảng IV](reports/reproduction-analysis.md).

## Cấu trúc và kiểm chứng

| Thư mục | Nội dung |
| --- | --- |
| [`src/ecod_lab/`](src/ecod_lab/) | `models`, `data` và `evaluation` |
| [`experiments/`](experiments/) | Runner, cấu hình dataset, lock và verifier |
| [`tests/`](tests/) | Unit tests và ví dụ tính tay |
| [`docs/`](docs/README.md) | Phương pháp, quy trình chạy và lịch sử |
| [`reports/`](reports/README.md), [`artifacts/`](artifacts/) | Bảng, điểm, provenance và audit |

[Benchmark mới, replay Bảng IV và kiểm artifacts lịch sử](docs/reproducibility.md) · [Đối chiếu rubric và điều kiện nộp](reports/audit/submission-readiness.md).

**Thành viên** · Khiêm (`@TTKhiem`), Khang Hy (`@nguyenkhanghy`), Hưng (`@hungstupid`), Phúc (`@phuctran33`). Tham khảo [ECOD](https://arxiv.org/abs/2201.00382v3), [PyOD](https://github.com/yzhao062/pyod), [ADBench](https://github.com/Minqi824/ADBench) và [nguồn dữ liệu](data/README.md).

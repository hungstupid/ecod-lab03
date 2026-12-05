# Runner và cấu hình

Chạy từ thư mục gốc với `PYTHONPATH=src`. Dùng `python -m experiments.<tên> --help` để xem đối số. [Cài đặt và chọn môi trường theo protocol](../docs/reproducibility.md).

| Điểm vào | Protocol hoặc đầu ra |
| --- | --- |
| `demo_evaluation` | 20 lượt tổng hợp để xem bảng và biểu đồ |
| `run_validation` / `verify_validation` | Validation tuần 1 từ `validation.json` |
| `reproduce_table4` / `verify_reproduction_scores` | Replay tương đương Bảng IV từ development pool, có HBOS PyOD |
| `week2` | Main6 và Extended30, ECODPaper/Background, fit trên train; kiểm lock cũ tại đúng revision |
| `issue20_benchmark` | Benchmark validation cùng split cho ECODPaper, Background, PCA và baseline của Main6 |
| `week4_pca` | HTRU2/PageBlocks theo plan đóng băng, ghi điểm theo row ID |
| `audit_data`, `audit_scores`, `audit_mechanisms` | Kiểm overlap, đối chiếu metrics và thực nghiệm đối chứng bổ sung |

Dataset cấu hình trong `validation.json`, `week2-background-*.json`, `extended30-manifest.json` và `week4-pca-plan.json`. Hai wrapper held-out thuộc nguồn tuần 2, xem lệnh tại đúng revision trong [hướng dẫn kiểm lịch sử](../docs/reproducibility.md#kiểm-lịch-sử-tuần-2-và-tuần-3). [Định dạng điểm và chỉ số](../results/README.md) · [Nguồn dữ liệu](../data/README.md).

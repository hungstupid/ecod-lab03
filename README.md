# Machine Learning Lab 03 — ECOD

Đồ án Machine Learning Lab 03 về ECOD. Bản tích hợp tuần 2 của Hưng (issue #12) đã có ECODPaper, đối chứng tỷ lệ A-only, ECODBackground, baseline và validation thật: **210/210 lượt bộ 6, 900/900 lượt bộ 30**, đã kiểm lại từ raw scores. **Chưa chấm test dự trữ**, đang chờ xác nhận lock của nhóm. Xem [cài/chạy và bàn giao tuần 2](docs/week2-handoff.md), [Experimental Setup](reports/week2/experimental-setup.md) và [artifacts](reports/week2/artifacts.md). Tài liệu/kết quả tuần 1 được giữ làm lịch sử.

Snapshot tuần 2 hiện hành là **v2**, đã tích hợp sửa LF/CRLF của Hy (`5ffedd6`). [Đối chiếu nghiệm thu](reports/week2/acceptance.md) ghi rõ phần đã kiểm, Windows chưa chạy và final test còn BLOCKED; lock v1 giữ làm lịch sử.

## Tài liệu tham khảo

- Paper: [ECOD](https://arxiv.org/abs/2201.00382).
- Thư viện tham chiếu: [PyOD](https://github.com/yzhao062/pyod).

## Cấu trúc dự án

| Đường dẫn | Mục đích |
| --- | --- |
| [src/ecod_lab/models/](src/ecod_lab/models/README.md) | ECOD theo paper và các mô hình so sánh |
| [src/ecod_lab/data/](src/ecod_lab/data/README.md) | Đọc, xử lý và chia dữ liệu |
| [src/ecod_lab/evaluation/](src/ecod_lab/evaluation/README.md) | Tính chỉ số, tổng hợp kết quả |
| [experiments/](experiments/README.md) | Cấu hình và chương trình chạy thực nghiệm |
| [data/](data/README.md) | Hướng dẫn tải và mô tả dữ liệu |
| [results/](results/README.md) | Hướng dẫn lưu kết quả chạy |
| [reports/](reports/README.md) | Báo cáo và hình minh họa |
| [docs/](docs/README.md) | Ghi chú lý thuyết và phương pháp |
| [tests/](tests/README.md) | Kiểm tra dữ liệu, chia tập, tiền xử lý và hợp đồng runner |

Tuần 2 dùng `requirements-week2.lock`; metrics import đúng commit PR #8 của Phúc, provenance ở `experiments/week2-dependencies.json`. Cấu hình dùng HBOS NumPy (`use_pyod=false`) và ghi backend thực tế sau fit; API metric là `ecod_lab.evaluation:ranking_metrics`.

Cài/chạy nhanh bằng bash/zsh (Python 3.14.0 đã kiểm tra):

```bash
python3 -m venv .venv-week2
source .venv-week2/bin/activate
python -m pip install -r requirements-week2.lock
export PYTHONPATH=src
python -m ecod_lab.data.prepare --download
python experiments/week2.py run --config experiments/week2-main6.json --output results/week2-main6-rerun --download
python experiments/week2.py verify --input results/week2-main6-rerun
```

PowerShell, bộ 30, CA trên macOS và đường test đã khóa: [hướng dẫn đầy đủ](docs/week2-handoff.md).

## Phân công dự kiến

| Thành viên | Phần phụ trách |
| --- | --- |
| Người 1 | Lý thuyết, ECOD theo paper và ví dụ tính tay |
| Người 2 | Tái hiện/tương đương, đối chiếu PyOD và tích hợp Isolation Forest, LOF, HBOS |
| Người 3 | Dữ liệu, xử lý/chia tập và chương trình chạy chung |
| Người 4 | Chỉ số, bảng/biểu đồ, phân tích và ghép báo cáo |

Mỗi người viết phần báo cáo mình phụ trách. Công việc và hạn bàn giao cụ thể được theo dõi trong issue; phần Hưng tuần 1 thuộc issue #3, tuần 2 thuộc issue #12, reviewer là `phuctran33`.

Tuần 1 làm ECOD gốc và đối chứng. Nghiên cứu, code và đánh giá cải tiến bắt đầu từ tuần 2.

## Nguyên tắc nghiên cứu và thực nghiệm

- Phân biệt rõ PyOD nguyên bản, bản triển khai sát paper và cải tiến của nhóm trong code, cấu hình chạy và báo cáo sau này.
- Sửa khác biệt giữa paper và implementation không được nhận là ý tưởng mới; phải ghi rõ khác biệt, nguồn và cách xử lý.
- Mô tả riêng quy trình tái hiện và quy trình dùng train làm tham chiếu cố định. Với quy trình thứ hai, dữ liệu tham chiếu chỉ lấy từ train và được giữ cố định khi chấm điểm các tập khác; nêu rõ dữ liệu dùng để fit, tính thống kê và chấm điểm ở từng quy trình. Xem [ghi chú phương pháp](docs/README.md).
- So sánh công bằng bằng cùng dữ liệu, cách chia và chỉ số; ghi lại thiết lập để tái lập kết quả.
- Không đưa nhãn vào đầu vào detector. Giữ nhãn riêng để đánh giá.
- Không dùng test để chọn tham số; việc chọn tham số phải tách khỏi đánh giá cuối trên test.
- Code tái sử dụng phải trích nguồn và giữ giấy phép phù hợp.

## Cộng tác và công việc tiếp theo

Xem [CONTRIBUTING.md](CONTRIBUTING.md) để tạo nhánh, mở PR và kiểm tra chéo.

Phần còn chờ tuần 2: nhóm xác nhận đúng lock SHA; sau đó chạy test theo protocol đã khóa, Phúc review/chạy lại và nhóm nghiệm thu. Dữ liệu lớn/raw scores đóng gói riêng, summary/proof nhỏ trong Git. Chất lượng nguồn có vector X trùng và một nhóm Mammography khác nhãn; giới hạn này được giữ rõ. Chưa đánh dấu phối hợp hoặc test hoàn thành.

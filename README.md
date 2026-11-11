# Machine Learning Lab 03 — ECOD

Đồ án Machine Learning Lab 03 về ECOD. Nhánh này bổ sung phần Hưng: **chuẩn bị 6 bộ dữ liệu, chia tập và chương trình chạy validation chung**. Mô hình ECOD và metrics/baseline của đồng đội là dependency tích hợp; chưa có kết quả so sánh đầy đủ và chưa chấm test cuối. Xem [cài và chạy](experiments/README.md), [dữ liệu](data/README.md) và [Experimental Setup](reports/experimental-setup.md).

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

Dependency phần dữ liệu/runner: NumPy, SciPy và scikit-learn trong `requirements.txt`. Không sao chép hoặc triển khai lại mô hình/metrics của đồng đội. Hướng dẫn ghi rõ phần đã kiểm tra bằng worktree tạm và dependency còn chờ.

## Phân công dự kiến

| Thành viên | Phần phụ trách |
| --- | --- |
| Người 1 | Lý thuyết, ECOD theo paper và ví dụ tính tay |
| Người 2 | Tái hiện/tương đương, đối chiếu PyOD và tích hợp Isolation Forest, LOF, HBOS |
| Người 3 | Dữ liệu, xử lý/chia tập và chương trình chạy chung |
| Người 4 | Chỉ số, bảng/biểu đồ, phân tích và ghép báo cáo |

Mỗi người viết phần báo cáo mình phụ trách. Công việc và hạn bàn giao cụ thể được theo dõi trong issue; phần Hưng thuộc issue #3, reviewer là `phuctran33`.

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

Phần còn chờ: chốt factory/API các baseline, nối metrics của Phúc và xác nhận định dạng bàn giao; sau đó mới chạy đủ ma trận so sánh validation. Test giữ cố định, chưa được dùng chọn tham số hoặc chấm cuối. Dữ liệu tải về và đầu ra chạy lưu cục bộ, không đưa lên Git.

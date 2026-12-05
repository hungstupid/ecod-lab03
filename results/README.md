# Đầu ra của lượt chạy

Dùng thư mục mới dưới `results/` cho mỗi lần fit hoặc sinh báo cáo. Git bỏ qua đầu ra cục bộ. Bảng và bằng chứng nghiên cứu đã chốt nằm trong [reports](../reports/README.md). [Lệnh và môi trường](../docs/reproducibility.md).

| Runner | Tệp ở gốc output | Điểm và chỉ số |
| --- | --- | --- |
| `experiments.issue20_benchmark` | `run_manifest.json`, `expected_matrix.json`, `splits/`, `per_run.csv`, `summary.csv` và `summary.json`. Lệnh `verify` sinh `verification.json`. | `<dataset>/seed_<seed>/<model>/` chứa `run.json`, `metrics.json` và `validation_scores.npz` khi hoàn tất. |
| `experiments.run_validation` | `config.json`, `summary.json`. | Cùng cách đặt thư mục theo dataset/seed/model. Một lượt dở dang có thể thiếu điểm hoặc chỉ số. Lỗi khi chạy model được ghi vào `error.txt`. |
| `experiments.week4_pca` | `summary.csv`, split, provenance và checksum. | CSV điểm từng hàng của HTRU2 và PageBlocks. [Định dạng và bản đã công bố](../reports/week4/README.md). |

Đọc NPZ bằng `np.load(path, allow_pickle=False)`. Các mảng đi cùng hàng theo thứ tự lưu. `row_indices` truy về hàng gốc 0-based, `y_true` là nhãn đánh giá, `raw_scores` giữ chiều điểm ban đầu và `scores` có chiều **lớn = bất thường**. Lượt validation lưu điểm validation. Tuần 2 held-out có archive và verifier riêng. [Artifact held-out](../reports/week2/heldout-artifacts.md).

`run.json` lưu tham chiếu split, cấu hình, dữ liệu và source. Tên đặc trưng và trạng thái tiền xử lý giúp truy điểm về cột nguồn. `split_content_sha256` bảo vệ vector chỉ số, còn hash file bảo vệ cả byte của gói NPZ.

`fit_plus_score` cộng thời gian fit và chấm, tách khỏi tiền xử lý, tính chỉ số và ghi file. Runner tuần 1 còn ghi `run_total` và thời gian tính ngưỡng train95. Các trạng thái `scores_only`, `blocked` và `error` cho biết lượt chưa hoàn tất. Dùng các lượt `complete` khi cần đối chiếu cả điểm và chỉ số.

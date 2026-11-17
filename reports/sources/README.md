# Nguồn phần viết được ghép vào báo cáo

| Tác giả | Nguồn cố định | File trong repo / phần phụ trách |
|---|---|---|
| Khiêm | Phần model đã merge vào main | `docs/ecod-paper.md`: lý thuyết, công thức, ví dụ và khác biệt PyOD |
| Khang Hy | Model đã merge; PR #9, `018abb4e879b5360bb66e20007e327a4ff15191f` | `docs/baselines.md`, `reproduction-table4-khanghy.md`, `reproduction-table4-trials.csv` và `reproduction-table4-SHA256SUMS`: baseline, kết quả và diễn giải |
| Hưng | PR #6, `e651deaa9d041e01d7760036e571696657ed4c19` | `data-hung.md`, `experimental-setup-hung.md`: dữ liệu, preprocessing, chia tập, runner và giới hạn |
| Phúc | Branch `feat/week1-evaluation-report` | Metric/reader, kiểm chứng tích hợp, bảng/biểu đồ, ví dụ lỗi, tổng hợp và rà báo cáo |

Nguồn Hưng giữ attribution và liên kết về đúng revision; các câu trạng thái
trong snapshot thuộc thời điểm tác giả viết. Phần trạng thái tích hợp mới nằm
ở `reports/week1-handoff.md`. Ba snapshot reproduction giữ nguyên byte từ Git.
Phúc kiểm SHA-256 `trials.csv`, tính lại mean/sample SD/delta của 25 nhóm từ
250 AUC và xác nhận khớp bảng ba chữ số. Bảng sinh giữ full precision CSV;
chưa nhận raw scores để Phúc tự tính lại AUC. Claim phía bàn giao đã kiểm
250 raw files với AUC delta=0 được giữ riêng trong provenance.
Giới hạn LOF/Breastw và ranh giới hai bước kiểm nằm ở
[`reproduction-analysis.md`](../reproduction-analysis.md).

Đoạn tóm tắt thực nghiệm gốc trong IEEE do Phúc biên tập, đối chiếu trực tiếp
[ECOD 2022 v3, mục IV](https://arxiv.org/html/2201.00382v3#S4).
Không nhận là phần viết mới do Khiêm/Hy bàn giao hoặc đã được hai bạn duyệt;
cần các bạn rà nội dung ghép. Phạm vi sáu dataset là lựa chọn của nhóm, không
được trình bày như toàn bộ benchmark gốc.
Thông tin tác giả và đơn vị trong PDF được đối chiếu tại
[`ieee/authors.md`](../ieee/authors.md).

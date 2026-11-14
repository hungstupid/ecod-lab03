# Nguồn phần viết được ghép vào báo cáo

| Tác giả | Nguồn cố định | File trong repo / phần phụ trách |
|---|---|---|
| Khiêm | Phần model đã merge vào main | `docs/ecod-paper.md`: lý thuyết, công thức, ví dụ và khác biệt PyOD |
| Khang Hy | Model đã merge; PR #9, `948fc7877df5acf1093c68717d1c6a3ea3957f97` | `docs/baselines.md` và `reproduction-table4-khanghy.md`: baseline, bảng tương đương và diễn giải |
| Hưng | PR #6, `e651deaa9d041e01d7760036e571696657ed4c19` | `data-hung.md`, `experimental-setup-hung.md`: dữ liệu, preprocessing, chia tập, runner và giới hạn |
| Phúc | Branch `feat/week1-evaluation-report` | Metric/reader, kiểm chứng tích hợp, bảng/biểu đồ, ví dụ lỗi, tổng hợp và rà báo cáo |

Nguồn Hưng giữ attribution và liên kết về đúng revision; các câu trạng thái
trong snapshot thuộc thời điểm tác giả viết. Phần trạng thái tích hợp mới nằm
ở `reports/week1-handoff.md`. Bảng Khang Hy có 3 chữ số và chưa có raw trials
để Phúc kiểm chứng độc lập; provenance nhập bảng ghi rõ điều này.
HEAD mới có claim phía bàn giao đã kiểm lại 250 raw score files với AUC delta
bằng 0; claim đó được giữ riêng khỏi việc kiểm chứng độc lập của Phúc.
Thông tin tác giả và đơn vị trong PDF được đối chiếu tại
[`ieee/authors.md`](../ieee/authors.md).

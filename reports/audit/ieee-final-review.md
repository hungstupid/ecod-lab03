# Đối chiếu báo cáo IEEE với đề Lab 03

Đề gốc *Lab 03: Machine Learning Research and Practical Application* có 7 trang.
SHA-256 của `Lab 03 - Deep learning Research.pdf` là
`4857e27095dff6ffa6e347f73d94a9eb4c1321db47c7cfe87a2971a8318d643d`.
Báo cáo **Option 2 · Model Improvement** dùng IEEEtran conference, gồm 10 trang,
11 bảng và 3 hình. [Báo cáo PDF](../ieee/main.pdf) · [Build từ LaTeX](../ieee/README.md).

| Nhóm rubric | Vị trí PDF | Bằng chứng |
| --- | --- | --- |
| Hiểu bài báo · 40 điểm (3.1–3.2) | I–V và VI-A, tr. 1–5 | Nguồn và venue IEEE TKDE, bài liên quan, công thức và ví dụ ECOD, chỉ số và kết quả gốc. [Tài liệu phương pháp](../../docs/README.md). |
| Triển khai và đánh giá · 20 điểm (3.3) | III–VI, tr. 2–8 | Pipeline dùng split chung, mã mô hình, 250 lượt Bảng IV, AI4I ngoài danh sách gốc, ví dụ theo hàng và hướng dẫn tái lập. [Mô hình](../../src/ecod_lab/models/) · [Bảng IV](../reproduction-analysis.md) · [Tái lập](../../docs/reproducibility.md). |
| Phân tích và thảo luận · 40 điểm (3.4) | IV, VI–VII, tr. 2–3 và 4–9 | Giả thuyết cho hai cải tiến, đối chứng, ablation, độ nhạy theo split, giới hạn và kết quả PCA giảm AP trên cả hai bộ ngoài. [Phân tích](experimental-analysis.md) · [Raw scores và replay tuần 4](../week4/README.md). |

[Bảng rà theo từng mục của đề và từng trang PDF tại `78b511f`](https://github.com/hungstupid/ecod-lab03/blob/78b511f308946d1174405f99cc219b669d3225f2/reports/audit/ieee-final-review.md)
ghi kiểm tra trích dẫn, bản build, phông chữ và công cụ dùng khi rà. [Hồ sơ kỹ thuật Issue #20](https://github.com/hungstupid/ecod-lab03/blob/78b511f308946d1174405f99cc219b669d3225f2/reports/audit/issue20-acceptance.md) ·
[Verifier và số liệu](score-audit.json). Điểm và bonus do giảng viên quyết định.

## Trước khi nộp

Nhóm xác nhận tên tác giả, lịch sử sử dụng HTRU2/PageBlocks ngoài Git và quyền
đọc mã nguồn, dữ liệu và archive của người chấm. Đề áp dụng mức trừ 50% tổng điểm
nếu link mã hoặc dữ liệu bị chặn và quy định link công khai ít nhất hai năm khi dùng
link ngoài cho dữ liệu quá lớn. Video tối đa 30 phút, vấn đáp, ZIP và nộp Moodle qua đại diện
thuộc khâu nộp của nhóm. [Tác giả](../ieee/authors.md) · [Bản rà video lịch sử](../../docs/history.md#báo-cáo-và-bản-rà).

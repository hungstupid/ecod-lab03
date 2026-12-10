# Đối chiếu báo cáo IEEE với đề Lab 03

Đề gốc *Lab 03: Machine Learning Research and Practical Application* có 7 trang.
SHA-256 của `Lab 03 - Deep learning Research.pdf` là
`4857e27095dff6ffa6e347f73d94a9eb4c1321db47c7cfe87a2971a8318d643d`.
Báo cáo tiếng Anh theo **Option 2 · Model Improvement** dùng IEEEtran
conference, gồm 11 trang, 12 bảng đánh số và 3 hình. [Báo cáo PDF](../ieee/main.pdf) · [Build từ LaTeX](../ieee/README.md).

| Nhóm rubric | Vị trí PDF | Bằng chứng |
| --- | --- | --- |
| Hiểu bài báo · 40 điểm (3.1–3.2) | I–III và V–VI-A, tr. 1–6 | Nguồn và venue IEEE TKDE, bài liên quan, công thức và ví dụ ECOD, chỉ số và kết quả gốc. [Tài liệu phương pháp](../../docs/README.md). |
| Triển khai và đánh giá · 20 điểm (3.3) | III–VI, tr. 2–9 và Reproducibility, tr. 10 | Pipeline dùng split chung, mã mô hình, 250 lượt Bảng IV, AI4I ngoài danh sách gốc, ví dụ theo hàng và hướng dẫn tái lập. [Mô hình](../../src/ecod_lab/models/) · [Bảng IV](../reproduction-analysis.md) · [Tái lập](../../docs/reproducibility.md). |
| Phân tích và thảo luận · 40 điểm (3.4) | IV, VI–VII, tr. 2–3 và 5–10 | Giả thuyết cho hai cải tiến, đối chứng, ablation, độ nhạy theo split, giới hạn và kết quả PCA giảm AP trên cả hai bộ ngoài. [Phân tích](experimental-analysis.md) · [Raw scores và replay tuần 4](../week4/README.md). |

[Bảng rà theo từng mục của đề và từng trang PDF tại `78b511f`](https://github.com/hungstupid/ecod-lab03/blob/78b511f308946d1174405f99cc219b669d3225f2/reports/audit/ieee-final-review.md)
ghi kiểm tra trích dẫn, bản build, phông chữ và công cụ dùng khi rà. [Hồ sơ kỹ thuật Issue #20](https://github.com/hungstupid/ecod-lab03/blob/78b511f308946d1174405f99cc219b669d3225f2/reports/audit/issue20-acceptance.md) ·
[Verifier và số liệu](score-audit.json). Điểm và bonus do giảng viên quyết định.

## Trước khi nộp

Mã nguồn và báo cáo có trên nhánh `main` của kho công khai. Các gói điểm
lịch sử ở GitHub draft releases cần quyền truy cập riêng. Người chấm có thể
chạy lại mô hình bằng mã nguồn và các snapshot được ghim trong bản kê dữ liệu.
Mục 4 của đề trừ 50% tổng điểm nếu link mã nguồn hoặc dữ liệu bị chặn. Link
ngoài dùng cho dữ liệu quá lớn phải công khai ít nhất hai năm.
[Nguồn dữ liệu](../week2/datasets.md) · [Lệnh tái lập](../../docs/reproducibility.md).

Đại diện nhóm nộp `[Group-ID].zip` trên Moodle, gồm PDF IEEE, mã nguồn hoặc
link GitHub và video demo Lab 03 tối đa 30 phút.
[Video demo của Nhóm 4 (29:44)](https://drive.google.com/file/d/1F0qQ6wrvb6yq5Pcjudirg4_31UEfnBGS/view?usp=drive_link) · [Clip minh họa tuần 3 (2:34)](https://raw.githubusercontent.com/hungstupid/ecod-lab03/8e6e161e6b44b8c6311b2d94513f0de95736c866/reports/week3/week3-review.mp4) · [Tác giả](../ieee/authors.md).

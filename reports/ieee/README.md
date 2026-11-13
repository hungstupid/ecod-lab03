# Bản nháp IEEE tuần 1

Dùng đúng class `\documentclass[conference]{IEEEtran}` của
[template IEEE trên Moodle/Overleaf](https://www.overleaf.com/latex/templates/ieee-conference-template/grfzhhncsfqn)
do người dùng cung cấp. Giữ mặc định lề, font, cột của class; không sao chép phần
văn bản hướng dẫn mẫu vào báo cáo. Nội dung báo cáo viết bằng tiếng Anh để
chạy với pdfLaTeX và template gốc.

## Mở trên Overleaf

1. Mở link trên, chọn **Open as Template** để có class và môi trường IEEE.
2. Thay nội dung file `.tex` chính bằng `main.tex` tại thư mục này; tải
   `references.bib` lên cùng thư mục. Đặt `main.tex` làm Main document nếu cần.
3. Chọn compiler **pdfLaTeX**, Recompile. Overleaf xử lý BibTeX tự động.
4. Thay tên 4 thành viên, lớp/đơn vị. Không thêm email hoặc danh tính giả.
5. Tải `reports/week1-validation/summary.tex` và `dataset-04.png` vào thư mục
   `week1-validation/` của project. Bản nháp tự chèn bảng thật 120 lượt và hình
   Mammography. Các hình khác và toàn bộ metadata nằm trong cùng thư mục repo.

Với TeX Live/MiKTeX có IEEEtran, chạy tại thư mục `reports/ieee`:

```text
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

Đã build [`main.pdf`](main.pdf) bằng **Tectonic 0.15.0** trong workspace và
kiểm tra bảng thật, hình, ví dụ và tham chiếu. `fontenc` T1 giữ font Times của
IEEEtran khi build bằng XeTeX/Tectonic; Overleaf vẫn có thể dùng pdfLaTeX.
Có thể dùng `tectonic --untrusted --keep-logs --reruns 2 main.tex` thay chuỗi
lệnh TeX/BibTeX ở trên. Build có cảnh báo underfull ở đoạn URL/mã nguồn dài;
không có overfull box hoặc tham chiếu/citation chưa giải quyết trong bản đã rà.

## Nội dung đã ghép và phần cần nhận

| Phần | Nguồn/tình trạng |
|---|---|
| Introduction, ECDF, skewness, công thức, kiểm tay, khác biệt PyOD | Ghép từ `docs/ecod-paper.md`, Người 1 |
| Baseline, API, chiều điểm, backend | Ghép từ `docs/baselines.md`, Người 2 |
| Metric, tổng hợp, phân tích lỗi và giới hạn | Phần Người 4, khớp code mới |
| Dataset và protocol | Ghép phần viết Hưng tại commit `dbd9a84`, lưu nguồn trong `reports/sources/` |
| 120 lượt validation, thông số dữ liệu, cấu hình thực tế | Đã chạy thật, bảng tự sinh từ NPZ; chưa nhận là Hưng review |
| Tái hiện/tương đương so paper | Chờ bảng và điều kiện chạy Người 2 |
| Hai TP và hai lỗi | 24 ví dụ thật, có đóng góp từng cột và đối chiếu điểm nguồn; phân tích AI4I trong báo cáo |
| Mục cải tiến, video, test cuối | Ngoài phạm vi tuần 1 |

Bám paper **ECOD 2022**, trích preprint 2022 làm tài liệu nghiên cứu chính.
Trích dẫn journal giữ năm ấn bản 2023 riêng để khớp thông tin thư mục Người 1;
không đổi năm bài nghiên cứu người dùng chọn. Cần Người 1 kiểm tra lại phần
lý thuyết/thư mục và Người 2 xác nhận phần đối chứng trước bản nộp.

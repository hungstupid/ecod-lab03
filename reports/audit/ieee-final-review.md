# Nghiệm thu báo cáo IEEE tiếng Việt · Lab03, Nhóm 4

Đối chiếu ngày 05/12/2026 với đề gốc *Lab 03: Machine Learning Research and
Practical Application*, tệp `Lab 03 - Deep learning Research.pdf` gồm
7 trang. SHA-256 của bản đã đọc là
`4857e27095dff6ffa6e347f73d94a9eb4c1321db47c7cfe87a2971a8318d643d`.
Mục 3.1–3.3 quy định phần nghiên cứu và triển khai. Mục 3.4 Option 2
yêu cầu đánh giá cải tiến và chấp nhận kết quả âm được phân tích có
căn cứ. Mục 4 yêu cầu PDF theo mẫu IEEE Conference và nêu tám phần
bắt buộc. Đề không nêu trần số trang. Mục 5 cho ba nhóm điểm
40/20/40 và tối đa 10 điểm bonus do giảng viên xét.

Bản trước gồm 8 trang ở revision `eace8e8` (nội dung IEEE của PR #26).
Bản tiếng Việt gồm 10 trang, 11 bảng và 3 hình. Báo cáo dùng hồ sơ
nghiên cứu ở `eace8e8`, phần thay đổi đặt trên nhánh riêng để review
cùng PR #27. [PDF](../ieee/main.pdf) · [Nguồn](../ieee/main.tex) ·
[Build và tái lập](../ieee/README.md).

## Đối chiếu từng yêu cầu

Trạng thái dưới đây đánh giá bằng chứng trong bản thảo và lần kiểm kỹ
thuật. Điểm tối đa ghi theo nhóm của đề, vì đề không chia điểm cho từng
dòng. Trang là số thứ tự trong PDF.

| Mục đề | Yêu cầu | Vị trí PDF | Bằng chứng và trạng thái |
| --- | --- | --- | --- |
| **Hiểu paper · 40** | | | |
| 3.1.1 | Bài toán, loại học và sự phù hợp | I, tr. 1 | **PASS**. Xếp hạng cảnh báo từ ma trận đặc trưng, vai trò của nhãn và lợi ích của ECDF. |
| 3.1.2 | Paper bình duyệt phù hợp | I, tr. 1 | **PASS**. Bài ECOD bản IEEE TKDE và preprint [1]–[2] được nhận diện riêng. |
| 3.1.3 | Xác minh venue | I tr. 1, tài liệu [3] tr. 9 | **PASS**. SCImago TKDE nhóm Q1 ngành Information Systems năm 2023. |
| 3.1.4 | Tựa, tác giả, năm, venue, DOI và lý do chọn | I tr. 1, [1]–[2] tr. 9 | **PASS**. Bản IEEE 35(12), 12181–12193 và DOI kiểm bằng Crossref, lý do chọn mô hình giải thích được từng cột. |
| 3.2.1 | Bài toán, ý tưởng và khác biệt với phương pháp trước | I, III, tr. 1–2 | **PASS**. Đầu vào, đầu ra, tham chiếu không nhãn và giả định biên. |
| 3.2.2 | Nghiên cứu liên quan và đối chứng | II, VI-A, tr. 1, 4–5 | **PASS**. Đối chiếu cách ly, mật độ, khoảng cách, góc, cụm, miền hỗ trợ và chiếu PCA. Nêu vai trò EC-GKDE, SPAD+ và ECOD trên PCA/ICA cùng nguồn gốc công bố. |
| 3.2.3 | Thuật toán, công thức và chiến lược khớp | III–IV, (1)–(10), tr. 1–3 | **PASS**. Đếm hai đuôi có ties, max ba tổng, ví dụ tay \(2\ln 8\), ECODPaper và PyOD, quy tắc A/N, hạng số và phép ghép. [Mã mô hình](../../src/ecod_lab/models/). |
| 3.2.4 | Giải thích metric và lý do sử dụng | V-D, (11)–(12), tr. 4 | **PASS**. AP theo bậc recall, ROC-AUC theo cặp, ties, macro và độ lệch chuẩn mẫu. |
| 3.2.5 | Thiết lập, nguồn, kích thước và tham số của nghiên cứu gốc | VI-A, tr. 4–5 | **PASS**. 30 mục, seed/phiên bản chưa công bố đầy đủ, 11 đối chứng, tỷ lệ 60/40, 10 lượt và môi trường Windows. |
| 3.2.6 | Kết quả gốc, mặt mạnh và hạn chế | VI-A, Bảng III, tr. 4–5 | **PASS**. So sánh AP/AUC macro, ca tốt và khó, runtime theo đúng nguồn, khác biệt với phép tái lập của nhóm. |
| **Triển khai và đánh giá · 20** | | | |
| 3.3.1 | Triển khai hoặc tái hiện thành phần chính | III-C, IV, VI-A, tr. 2–5 | **PASS**. Code Python, đối chiếu với PyOD đúng phiên bản và giải thích điểm khác giao thức. |
| 3.3.2 | Hiểu pipeline, module, đầu ra và tham số | III–V, Hình 1, tr. 2–4 | **PASS**. Loader, tiền xử lý, chia tập, `fit`, `decision_function`, `explain` và lưu score/provenance. |
| 3.3.3 | Pipeline đánh giá, metric, kết quả và ví dụ | V–VI, tr. 3–8 | **PASS**. Cùng split/row ID, tham chiếu học trên train, tách nhãn khỏi detector. Giải thích ca xếp hạng và cảnh báo, ghi phụ thuộc do vector trùng. |
| 3.3.4 | Đánh giá tương đương và bộ mới | Bảng I, III, VII, Hình 3, tr. 3–7 | **PASS**. 250 lượt đối chiếu Bảng IV và AI4I ngoài benchmark gốc. HTRU2/PageBlocks có snapshot, split, nguồn nhãn và đối chứng riêng. [Trials](../../artifacts/reproduction-table4/trials.csv) · [Tuần 4](../week4/README.md). |
| 3.3.5 | Tái lập và trình diễn | V, Khả năng tái lập, tr. 3–4, 9 | **PASS** cho tài liệu và kiểm kỹ thuật. Khóa môi trường, seed, lệnh demo/verifier/build. **NOT VERIFIED** cho khả năng trình bày trực tiếp của nhóm. [Quy trình](../../docs/reproducibility.md). |
| **Phân tích thực nghiệm và thảo luận · 40** | | | |
| 3.4 Option 2.1 | Chỉ ra hạn chế | I–III, tr. 1–2 | **PASS**. Hai đuôi có tín hiệu khác nhau, và độ hiếm biên có thể bỏ qua sự lệch quan hệ giữa biến. |
| 3.4 Option 2.2 | Giả thuyết và động cơ | I, IV, tr. 1–3 | **PASS**. Tương phản nhóm nền và nhánh tương quan tuyến tính được thử bằng hai đối chứng riêng. |
| 3.4 Option 2.3 | Mô tả và thực hiện cải tiến | IV, Hình 1, tr. 2–3 | **PASS**. Làm trơn, điểm mồi, ngưỡng phân vị, fallback, A/N, hai bộ phát hiện và ghép 50/50. |
| 3.4 Option 2.4 | So sánh công bằng và định lượng | V–VI, Bảng II, IV–VIII, tr. 4–8 | **PASS**. Đối chứng cùng dữ liệu, fit và đánh giá. Tách 750 đối chứng tái dùng khỏi 330 lượt PCA mới. |
| 3.4 Option 2.5 | Giải thích tăng, hòa, giảm có căn cứ | VI–VII, Bảng V–X, Hình 2–3, tr. 5–9 | **PASS**. Ablation, A-only, đối chứng xoay, hai mô phỏng, precision theo ngân sách và kết quả âm trên cả hai bộ ngoài. |
| 3.4 Option 2.6 | Đánh đổi, giới hạn và hướng phát triển | VI-G/H và VII-A, tr. 7–9 | **PASS**. Tách nhóm ba phần, nhóm có nhãn xung đột, thiếu ID thực thể, đầu vào upstream, chi phí SVD, split duy nhất và LOF khác nền tảng. |
| 4 | PDF đúng mẫu và đủ phần bắt buộc | Toàn bộ tr. 1–10 | **PASS**. IEEEtran conference khổ Letter hai cột, Tóm tắt, Giới thiệu, Liên quan, Phương pháp, Thiết kế, Kết quả và Thảo luận, Kết luận, Tài liệu tham khảo. |
| 5 Bonus | Lợi ích cải tiến được đánh giá công bằng | VI, Bảng IV–V, Hình 2, tr. 5–6 | Có bằng chứng thực nghiệm cho ECODBackground. Điểm bonus do giảng viên xét. |

## Số liệu, trích dẫn và PDF

- Xác minh lại 1.500 bản ghi validation/held-out tuần 2 và 1.080
  bản ghi validation tuần 3 từ điểm thô. Kiểm 330 PCA state,
  36 mục và 330 split, 150 dòng cơ chế, 60 bản ghi độ nhạy ba
  phần và 40 kết quả mô phỏng. Hai replay Bảng IV khớp 250/250
  AUC trong \(10^{-12}\). Bộ điểm thô ban đầu chưa tìm lại được.
- Kiểm checksum các artifact khóa. Hai bộ ngoài có 4.659 hàng
  đánh giá, 8 cặp AP/ROC-AUC, công thức ghép và các ca hạng
  tính lại tương ứng. Tiêu chí đã khóa cho kết luận âm
  (\(\Delta AP\) trung bình \(-0{,}097595\)). Đối chiếu lại số
  đếm tăng, hòa và giảm, macro, SD và số dương top-k.
- Trình sinh tái tạo chín bảng và hai hình vector khớp từng byte.
  Snapshot dẫn xuất `pca-branches.json` ghi macro của nhánh PCA
  tính lại từ gói raw và metadata nguồn. Tệp audit lịch sử giữ
  nguyên. [Bảng](../ieee/generated/tables.tex) · [Verifier và bằng chứng trước đó](issue20-acceptance.md).
- 24 mục BibTeX được đối chiếu với trích dẫn và bản xuất. Kiểm
  metadata từ arXiv, nhà xuất bản, Crossref, DOI dữ liệu UCI và
  mã PyOD 3.6.7. Tài liệu ADBench snapshot và PyOD nguồn là
  mục phần mềm/dữ liệu. SPAD+ được ghi là preprint. [BibTeX](../ieee/references.bib).
- Clean build bằng TeX Live 2025, pdfLaTeX và BibTeX. Log
  cuối sạch lỗi, tham chiếu thiếu, glyph thiếu và ô tràn.
  Build từ cây nguồn Git giải nén khớp PDF đã lưu từng byte.
  SHA-256 PDF là
  `2deaa72ee60b108097c6b1af162bce7c85c879400c58745f1c7f166dc6a3fd74`.
  Kiểm
  `pdfinfo`, `pdffonts`, `pdftotext -enc UTF-8` (Xpdf 4.06)
  và render bằng PyMuPDF. 28 tài nguyên font đều nhúng và có
  ánh xạ Unicode. Đã kiểm tìm kiếm tiêu đề, tên bốn tác giả, cơ
  quan và tiêu đề mục tiếng Việt. AI4I seed 0 đạt 6/6. 152/152 unit tests, compile và
  `pip check` đạt.
- Render bản so sánh 8 trang và xem từng trang bản mới. Sửa sơ
  đồ chồng chữ, dời các bảng lớn và cân hai cột tài liệu tham
  khảo bằng lệnh ngắt cột của IEEEtran. Giữ nguyên khổ giấy, lề
  và cỡ chữ của class.

| Trang PDF | Kiểm trực quan |
| --- | --- |
| 1 | Tựa, tên có dấu, cơ quan, tóm tắt, từ khóa và hai cột. |
| 2 | (1)–(9), ví dụ tính tay và ký hiệu đuôi, phân vị, hạng số. |
| 3 | Sơ đồ hai nhánh gọn trong cột, Bảng I và công thức ghép. |
| 4 | Bảng giao thức II, định nghĩa AP/AUC, macro và SD. |
| 5 | Bảng III–IV và Hình 2, kiểm chiều chênh AP, trục 0 và chú giải. |
| 6 | Bảng V–VII, các đối chứng ablation, xác thực PCA và số liệu hai bộ ngoài. |
| 7 | Hình 3, đường PR theo snapshot, kết luận khóa trước và các ca đổi hạng. |
| 8 | Bảng VIII–XI, số dòng, thang điểm, hạng, độ nhạy và thời gian. |
| 9 | Hạn chế, kết luận, tái lập, đóng góp và phần đầu tài liệu tham khảo. |
| 10 | Tài liệu tham khảo nối đúng thứ tự và cân hai cột, URL hiển thị đọc được. |

## Công cụ và phần nhóm xác nhận

Dùng `skill-installer` của Codex, skill `pdf` tại
`49f948faa9258a0c61caceaf225e179651397431` cho quy trình render
và `scientific-critical-thinking` tại
`4c84072e38c381581b8217a314211d24cc20a4d3` cho rà đơn vị suy
luận, thiết kế và giới hạn. Các lượt rà độc lập đối chiếu rubric,
ML, thống kê, văn phong, bibliography và PDF. Hình khoa học
dựng bằng TikZ và Matplotlib từ công thức hoặc điểm lưu.
[PDF skill](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/pdf) ·
[Scientific critical thinking](https://github.com/K-Dense-AI/scientific-agent-skills/tree/4c84072e38c381581b8217a314211d24cc20a4d3/skills/scientific-critical-thinking).

Nhóm xác nhận nội dung và tác giả trước khi nộp, lịch sử sử
dụng hai bộ ngoài hồ sơ Git và quyền đọc mã/dữ liệu của người
chấm. Đề ghi trừ 50% tổng điểm nếu link mã hoặc dữ liệu nộp
không mở được. Nếu dùng link ngoài cho bộ quá lớn, đề yêu cầu
link công khai ít nhất hai năm. Video, vấn đáp, gói nộp,
đại diện và Moodle thuộc nghiệm thu riêng. [Hồ sơ kỹ thuật #20](issue20-acceptance.md).

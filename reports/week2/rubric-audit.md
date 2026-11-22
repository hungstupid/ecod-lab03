# Đối chiếu rubric ECOD Lab 03

Các mục `DONE` có bằng chứng trong báo cáo và gói đã lưu. Việc ghi hình,
trình diễn và trả lời vấn đáp thuộc bàn giao tuần 3. Kết quả chạy từ checkout
sạch được ghi riêng với bằng chứng lịch sử. [Nghiệm thu kỹ thuật](acceptance.md#tái-kiểm-từ-checkout-sạch).

| Rubric requirement | Evidence | IEEE section | Source/artifact | Status |
| --- | --- | --- | --- | --- |
| 3.1 Topic | Phát hiện ngoại lệ trên dữ liệu số; phân tích hai đuôi ECDF. | I | [IEEE PDF](../ieee/main.pdf) | DONE |
| 3.1 Learning setting | Fit không giám sát từ X; nhãn dùng để stratify và đánh giá. | I, V | [Luồng thực nghiệm](../../docs/week2-handoff.md#luồng-từ-dữ-liệu-đến-bảng) | DONE |
| 3.1 Peer-reviewed paper | Bản journal IEEE TKDE 35(12), trang 12181–12193, năm 2023. | I, References | [DOI](https://doi.org/10.1109/TKDE.2022.3159580) | DONE |
| 3.1 Venue/ranking evidence | IEEE TKDE hạng Q1 năm 2023 trong Information Systems. | I, References | [SCImago](https://www.scimagojr.com/journalsearch.php?q=17362&tip=sid) | DONE |
| 3.1 Metadata và lý do chọn | Sáu tác giả, preprint 2022 và journal 2023. ECDF dễ kiểm tra theo từng đặc trưng. | I, References | [Thông tin bài báo](../../docs/ecod-paper.md#thông-tin-bài-báo-và-bằng-chứng-xuất-bản) | DONE |
| 3.2 Problem and Proposed Method | Điểm ngoại lệ từ đuôi biên, giả định và phạm vi của xếp hạng. | I, III.A–B | [Paper, mục III](https://arxiv.org/html/2201.00382v3#S3) | DONE |
| 3.2 Related Work | Cơ chế của IF, LOF, HBOS, nhóm baseline của paper và đối chiếu hướng EC-GKDE. | II | [Nguồn trích dẫn](../ieee/references.bib) | DONE |
| 3.2 Model and Theory | ECDF hai phía, skewness, ba điểm và max. Tách quy tắc PyOD và độ phức tạp thực tế. | III.A–C | [Lý thuyết và ví dụ tám dòng](../../docs/ecod-paper.md) | DONE |
| 3.2 Evaluation Metrics | AP theo bậc recall, ROC-AUC theo cặp dương–âm và ảnh hưởng của mất cân bằng. | V | [Mã tính metrics](../../src/ecod_lab/evaluation/metrics.py) | DONE |
| 3.2 Datasets and Experiments | 30 entry ODDS/DAMI, 11 baseline, 60/40 và 10 trials. Mô tả phần cứng và thông số thiếu của paper. | II, III.D | [Paper, mục IV](https://arxiv.org/html/2201.00382v3#S4) | DONE |
| 3.2 Results and Discussion | Tách số của tác giả ở Bảng IV–V, nêu Breastw, Satimage-2, Ionosphere và Speech. | III.D | [Paper, mục IV](https://arxiv.org/html/2201.00382v3#S4) | DONE |
| 3.3 Implementation | Hai detector theo API fit/score. Unit tests và ví dụ độc lập kiểm trung gian, ties, cột hằng và query ngoài train. | III.C, IV | [Mã model](../../src/ecod_lab/models) · [Tests](../../tests) | DONE |
| 3.3 Code Understanding | Bản đồ lời gọi loader, split, preprocessing, fit, score, metrics và verifier. Cutoff minh họa lấy từ train. | III.C, IV.B, V, VI.A | [Luồng thực nghiệm](../../docs/week2-handoff.md#luồng-từ-dữ-liệu-đến-bảng) | DONE |
| 3.3 Model Evaluation | Cùng dòng và tiền xử lý giữa model. Verify 150 Main6 và 600 Extended30 cho mỗi giai đoạn. Test dùng SHA đã khóa và xác minh admin theo xác nhận của Hưng. | V, VI | [Validation](artifacts.md) · [Held-out và provenance](heldout-artifacts.md) | DONE |
| 3.3 Reproduction and Additional Evaluation | Đối chiếu 250 trial Bảng IV và sai khác LOF. AI4I ngoài paper, 10.000 dòng, năm đặc trưng và 339 failure. | V, VI, VII | [Reproduction](../reproduction-analysis.md) · [Dữ liệu](../../data/README.md) | DONE |
| 3.3 Reproducibility | Tạo venv từ lock, tải hai draft, chuẩn bị 36 entry và verify/build từ checkout sạch. | V, VI.B | [Hướng dẫn chạy](../../docs/week2-handoff.md) · [Khóa](../../experiments/week2-lock.json) · [Build PDF](../ieee/README.md) | DONE |
| 3.3 Demonstration | Tuần 3 trình diễn fit/score và một ví dụ tính tay, giải thích provenance và cách đọc kết quả. | III.C, IV, VI.A | [Ví dụ Background](../../docs/ecod-background-example.md) | REQUIRES HUMAN DEMO |
| 3.4 Option 2 — Problem Identification | Điểm đuôi cao ở nhóm đáng nghi có thể cũng cao ở nền. Tail biên có giới hạn trước bất thường đa biến. | III.B, IV | [Động cơ](../../docs/ecod-background.md#1-bài-toán-và-trực-giác) | DONE |
| 3.4 Option 2 — Proposed Improvement | Làm trơn, seed và nhóm A/N, tỷ số trung bình, trọng số theo cột, fallback và điểm tổng. | IV | [Công thức](../../docs/ecod-background.md#2-công-thức-và-quy-tắc-đã-chốt) | DONE |
| 3.4 Option 2 — Implementation | Học trọng số từ train và giữ tham chiếu cố định. Ví dụ độc lập đối chiếu trung gian và score. | IV | [ECODBackground](../../src/ecod_lab/models/ecod_background.py) · [Script ví dụ](../../tests/ecod_background_example.py) | DONE |
| 3.4 Option 2 — Experimental Comparison | Main6 có năm model; Extended30 có hai bản ECOD. AP/AUC, thời gian và sample SD tính nhất quán. | V, VI | [Main6](main6-summary.csv) · [Extended30](extended30-summary.csv) | DONE |
| 3.4 Option 2 — Results and Explanation | Thắng/thua theo entry, ảnh hưởng Satimage-2, chênh AP/AUC và bốn ca AI4I từ score thật. | VI | [Deltas](deltas.json) · [Ca AI4I](../ieee/week2-cases.tex) | DONE |
| 3.4 Option 2 — Limitations and Future Work | Không quy nhân quả, mô tả độ lệch seed và tính phụ thuộc. Nêu đánh giá sau trên quần thể độc lập hoặc split theo nhóm. | VII, VIII | [IEEE PDF](../ieee/main.pdf) | DONE |
| Research Paper Understanding — 40 | Có bằng chứng cho 3.1–3.2 và ví dụ phục vụ câu hỏi về công thức. | I–III, V | [IEEE PDF](../ieee/main.pdf) | DONE |
| Implementation and Evaluation — 20 | Có code, test, reproduction, lệnh tái kiểm và các số liệu đã xác minh. Trình diễn xem hàng 3.3. | III–VI | [Nghiệm thu](acceptance.md) | DONE |
| Experimental Analysis and Discussion — 40 | Có kết quả trên hai suite, ví dụ, độ nhạy theo entry, runtime và giới hạn. | IV, VI–VIII | [IEEE PDF](../ieee/main.pdf) | DONE |
| Bonus improvement — tối đa 10 | Có bằng chứng Option 2 về mức cải thiện toàn phương pháp. | IV, VI–VIII | [Phương pháp và bằng chứng](../../docs/ecod-background.md) | EVIDENCE AVAILABLE — GRADER DISCRETION |

Tuần 3 cần quay video, đóng gói ZIP cuối theo yêu cầu nộp bài và chuẩn bị
vấn đáp. Nhóm cần giải thích được sự khác nhau giữa ba protocol, lý do AP và
AUC có thể trái chiều và giới hạn của so sánh hai phương pháp hoàn chỉnh.

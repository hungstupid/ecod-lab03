# Audit kỹ thuật và mức sẵn sàng nộp

Đối chiếu với **Lab 03 – Machine Learning Research and Practical Application**, mục 3.1–3.4, mục 4 và thang điểm mục 5. Nhóm chọn Option 2 với ECODBackground và ECODBackgroundPCA. Lượt này bắt đầu từ `54b16a26005c075a0a0520a6d4872437dae93ec2` trên `audit/submission-readiness`. Mốc kỹ thuật sau sửa và trước cập nhật tài liệu là `1b81a4116c34e0d634b23440f7c5ba3ab047ab50`. Lấy revision của toàn bộ bản đang đọc bằng `git rev-parse HEAD`. [Kết quả hai cải tiến](experimental-analysis.md) · [Lệnh tái lập](../../docs/reproducibility.md).

Kiểm lại nhánh tích hợp và bàn giao được ghi trong [nghiệm thu Issue #20](issue20-acceptance.md).

## Điểm ước tính trên 100

| Hạng mục mục 5 | Tối đa | Ước tính | Căn cứ và giới hạn |
| --- | ---: | ---: | --- |
| Research Paper Understanding | 40 | 38 | Công thức, ví dụ tay và đối chiếu trực tiếp EC-GKDE, SPAD+ và ECOD dùng PCA/ICA đều có tài liệu. Cần chấm khả năng giải thích của nhóm khi demo/vấn đáp. |
| Implementation and Evaluation | 20 | 19 | 151 unit tests, demo, benchmark thật, replay và kiểm raw đã chạy. Còn thiếu raw của 250 trial Bảng IV ban đầu. |
| Experimental Analysis and Discussion | 40 | 37 | Có đối chứng từng cơ chế, kết quả dương/âm, phân tích thứ hạng và độ nhạy khi tách nhóm. Ngoại suy hạn chế do nguồn trùng, test dùng chung qua seed và thiếu ID thực thể. Kết luận demo/vấn đáp cần giảng viên chấm. |
| **Tổng** | **100** | **94** | Ước tính kỹ thuật trước điều kiện truy cập ở mục 4, không tính bonus. |

Mức ước tính trên dùng ba hạng mục chính thức. Rubric chấp nhận cải tiến có kết quả âm nếu thiết kế và phân tích đủ chặt. `PASS` chỉ áp dụng cho phạm vi có bằng chứng. `PARTIAL` ghi phần còn thiếu, `FAIL` là kiểm tra thực tế chưa đạt, và `NOT VERIFIED` là phần chưa xác minh.

### Chất lượng repository

| Tiêu chí nội bộ | Điểm /100 | Bằng chứng và giới hạn |
| --- | ---: | --- |
| Source Code Architecture | 98 | Model, data và evaluation có thể import riêng. Runner điều phối theo protocol. Native reader còn cần adapter để đọc schema bàn giao cũ. |
| Module Organization | 97 | Hợp nhất nạp factory và cách ghi hash nguồn. Giữ module riêng cho từng model và các điểm vào Issue 19/20 để truy lịch sử. |
| Testing | 95 | Tăng từ 125 lên 151 test, có trường hợp verifier từ chối checksum, split hoặc proof giả. Coverage nhánh đo được 61% trên tập module chọn, và workflow benchmark đầy đủ chưa chạy trên Windows. |
| Maintainability | 96 | Sửa đầu vào số học và các lỗi import/ZIP. Đọc được artifact nhiều đời vẫn đòi hỏi giữ logic kiểm schema và môi trường lịch sử. |
| Repository Cleanliness | 98 | Toàn bộ tracked files có phân loại. Gộp lệnh chuẩn bị tuần 4 ở một nguồn. Giữ binary nghiên cứu và bằng chứng lịch sử cần cho kiểm tra. |
| README and Onboarding | 96 | Chạy lệnh demo, tải dữ liệu, benchmark và verifier từ checkout và ZIP. Người đọc cần nhận riêng raw archive riêng tư để tự kiểm lịch sử. |

## Đối chiếu mục 3.1–3.3

| Mục | Yêu cầu | File, lớp hoặc hàm | Bằng chứng thực nghiệm | Trạng thái | Vấn đề phát hiện | Khắc phục và bằng chứng cuối |
| --- | --- | --- | --- | --- | --- | --- |
| 3.1.1 | Bài toán rõ, giải thích ML phù hợp và learning setting | [Đặc tả bài toán](../../docs/ecod-paper.md), `ECODPaper.fit` | Điểm xếp hạng anomaly, nhãn tách khỏi detector | PASS | Cần lý giải bối cảnh dữ liệu ít nhãn | Nêu lý do ECDF và đầu vào/đầu ra, xác minh với train-only AI4I |
| 3.1.2 | Paper peer-reviewed phù hợp | [Thông tin xuất bản](../../docs/ecod-paper.md) | IEEE TKDE 35(12), 12181–12193 | PASS | Năm DOI và năm in khác nhau | Ghi 2023 cho số tạp chí, dẫn preprint 2022 và DOI |
| 3.1.3 | Venue theo CORE hoặc kiểm được qua SCImago | [Hồ sơ IEEE TKDE](https://www.scimagojr.com/journalsearch.php?q=17362&tip=sid) | SCImago ghi Q1, SJR năm 2023 là 2,867 | PASS | Venue thuộc nhánh tạp chí | Ghi nguồn SCImago và thông tin định danh tạp chí |
| 3.1.4 | Tên, tác giả, năm, venue, DOI và lý do chọn | [Thông tin bài và động cơ](../../docs/ecod-paper.md) | Li, Zhao, Hu, Botta, Ionescu, Chen và các mốc xuất bản | PASS | Bối cảnh lựa chọn ở README ban đầu còn rải rác | Tóm tắt trong README và dẫn đặc tả |
| 3.2.1 | Bài toán, phương pháp và điểm khác | [Phương pháp paper](../../docs/ecod-paper.md) | ECDF biên, ví dụ 8 × 2 và phần đối chiếu PyOD | PASS | Nhiều cách gọi ECOD dễ bị trộn | Ghi tham chiếu, hướng điểm và phép gộp theo từng phương pháp |
| 3.2.2 | Related work và đối chứng paper | [Paper mục II, IV](https://arxiv.org/html/2201.00382v3#S2), [baselines](../../docs/baselines.md) | 11 baseline của paper, 3 baseline chạy cùng ECOD trong replay; thêm phiên bản ECOD PyOD | PASS | Độ bao phủ của nhóm nhỏ hơn paper | Minh bạch số nhóm, nguồn và logic từng đối chứng |
| 3.2.3 | Thuật toán, công thức, input/output và training objective khi áp dụng | `ECODPaper._compute_skewness`, `_compute_tail_probabilities`, `_compute_scores` | Ties, ba nhánh, skewness, cố định tham chiếu, xác suất 0 và hand check | PASS | Chấm ngoài miền cần quy tắc xác suất bằng 0 | Ghi floor `1/n`, chỉ dùng fit thống kê, kiểm công thức trong `test_ecod_paper.py` |
| 3.2.4 | Định nghĩa và lý giải metric paper | `ranking_metrics`, `audit_scores.ranked_metrics` | Tính lại AP và AUC từ từng nhóm điểm hòa, khớp 2.580 dòng lịch sử | PASS | AP và AUC có thể tiến theo hai chiều khác nhau | Nêu ý nghĩa chỉ số và ví dụ Extended30 PCA |
| 3.2.5 | Dữ liệu, kích thước, xử lý, protocol, hyperparameters và môi trường báo cáo | [Thiết lập paper](../../docs/ecod-paper.md), [đánh giá tương đương](../../docs/reproduction-table4.md) | Paper 30 entry, 60/40, 10 trial, PyOD một tiến trình. Lượt chạy của nhóm lưu manifest nguồn và phiên bản thực tế. | PASS | Paper không ghi chi tiết seed, bản thư viện hay mọi baseline parameter | Tách phần paper báo và log đầy đủ phần nhóm tự chạy |
| 3.2.6 | Kết quả, đối chứng, điểm mạnh/yếu và vấn đề mở | [Phân tích paper](../../docs/ecod-paper.md), [Bảng IV](../reproduction-analysis.md) | Kết quả paper 0,825 ROC-AUC/0,565 AP; hai ca Breastw/Speech; nhóm replay đủ 250 trial | PASS | So sánh paper chịu khác protocol và snapshot | Báo định lượng kèm giới hạn và giả thuyết dựa trên thứ hạng |
| 3.3.1 | Triển khai/tái hiện bằng ngôn ngữ bậc cao, ghi nguồn | `ECODPaper`, `baselines.py` | Unit, hand checks và 5 model × 5 bộ × 10 trials | PASS | Paper và PyOD có cách tổng hợp khác | Giữ cả hai đường chạy tại factory riêng, có attribution |
| 3.3.2 | Giải thích flow, module, dữ liệu, tham số, fit và dự đoán | [`src/ecod_lab`](../../src/ecod_lab/), [flow](../../docs/week2-handoff.md#luồng-từ-dữ-liệu-đến-bảng) | Raw scores, state, ngưỡng minh họa và feature contributions | PASS | Một số đường dẫn bên trong lịch sử che lệnh chính | Hướng dẫn mới đi từ README đến chuẩn bị, fit, score, metric và verify |
| 3.3.3 | Protocol, leakage, metric, so nhãn, số và ca đại diện | `make_preprocessor`, `week2.fold`, [kiểm kê split](split-overlap.csv) | 330 split đủ hàng, train-only fit, tính lại 1.500 kết quả tuần 2, lỗi AI4I truy được theo row ID | PASS | Exact-feature overlap, thiếu entity IDs và preprocessing upstream | Báo riêng từng nguồn phụ thuộc, đo hai bộ group-disjoint ngoài held-out |
| 3.3.4 | Kết quả tương đương paper và ít nhất một bộ mới | [`reproduce_table4`](../../experiments/reproduce_table4.py), [AI4I](../../data/README.md) | 250 replay AUC khớp CSV; AI4I smoke đủ 6/6 và Bảng I không có AI4I | PASS | Raw bàn giao Bảng IV gốc thiếu, pool/preprocessing khác paper | Kiểm raw replay mới và nêu phạm vi tái lập tương đương |
| 3.3.5 | Dependency, seed, môi trường, hướng dẫn, demo và hiểu cách sinh kết quả | [Workflow](../../docs/reproducibility.md), [CI](../../.github/workflows/unit-tests.yml) | Test macOS, ví dụ tính tay, AI4I và verifier; provenance theo revision | PARTIAL | Chưa đánh giá trực tiếp demo/vấn đáp của thành viên | Kèm lệnh và evidence đủ để trình diễn, nhóm cần thực hành và giải thích các kết quả |

## Đối chiếu mục 3.4 · Option 2

| Mục | Yêu cầu | File, lớp hoặc hàm | Bằng chứng thực nghiệm | Trạng thái | Vấn đề phát hiện | Khắc phục và bằng chứng cuối |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Xác định hạn chế của phương pháp gốc | [`ECODBackground`](../../docs/ecod-background.md), [`ECODBackgroundPCA`](../../docs/ecod-background-pca.md) | Background nhắm ưu tiên đuôi có tăng tương đối so nền, PCA nhắm ngoại lệ ở tổ hợp tuyến tính | PASS | Điểm biên không mô tả mọi phụ thuộc | Giải thích hai hạn chế và trường hợp minh họa riêng |
| 2 | Giả thuyết và lý do cải tiến | [Phương pháp hai cải tiến](../../docs/README.md), [protocol ghi trước](../../docs/audit-protocols.md) | Kiểm smoothing, cách gộp, fixed/learned; original-only, PCA-only, ghép, xoay đối chứng | PASS | Week 4 lúc đầu chỉ có kế hoạch | Hoàn tất đúng hai split, ghi ECODPaper/PCA-only trước lượt chấm |
| 3 | Mô tả và triển khai phương án | `ECODBackground.fit/explain`, `ECODBackgroundPCA.fit/explain` | Regression state bất biến, ties, rank và batch, cùng ví dụ tay | PASS | Source PCA và Week 2 lock nhạy với sửa đổi | Dùng SHA nguồn lịch sử cho artifact cũ và provenance riêng cho replay hiện hành |
| 4 | So sánh công bằng, có baseline và báo định lượng | [CSV ghép cặp](paired.csv), [tuần 4](../week4/summary.csv) | Ba thế hệ trên cùng fold khi đối chiếu; Main6, Extended30 và HTRU2/PageBlocks có kết quả | PASS | Timing giữa PCA mới và đối chứng tái sử dụng đo ở lượt khác | Báo tách thời gian, thêm đo Week 4 cùng máy và giữ raw từng dòng |
| 5 | Giải thích ca tăng, hòa, giảm dựa trên bằng chứng | [Phân tích hai cải tiến](experimental-analysis.md) | Ablations, Satimage-2, ca thay đổi thứ hạng, tiêu chí xác nhận âm trên cả hai bộ | PASS | Chưa thể quy mọi mức tăng cho trọng số đã học hoặc PCA | Tách từng chênh lệch và nêu giới hạn của các đối chứng |
| 6 | Trade-off, giới hạn và hướng kiểm tiếp | [Phân tích](experimental-analysis.md), [Week 4](../week4/README.md) | Chi phí SVD, A/N nhạy với điểm mồi, độ nhạy duplicate và thiếu ID tài liệu | PASS | Khả năng tổng quát ngoài nguồn đã đo chưa xác định | Ưu tiên phép thử ngoài mới và chia theo thực thể khi có định danh |

## Đối chiếu mục 4 và điều kiện truy cập

| Mục | Yêu cầu | File hoặc nơi kiểm | Bằng chứng | Trạng thái | Vấn đề | Khắc phục hoặc phần còn lại |
| --- | --- | --- | --- | --- | --- | --- |
| 4 · Source | Có thư mục source hoặc GitHub link, README hướng dẫn rõ | [README](../../README.md), source ZIP tạo từ nhánh audit | ZIP kiểm từ môi trường sạch, chạy AI4I và verify 6/6 | PASS | Đường dẫn repo private không dùng được với khách | Nộp thư mục source từ ZIP qua Moodle |
| 4 · Source link nếu dùng | Link source mở được với người chấm | GitHub repo và URL draft release | Kiểm không đăng nhập nhận HTTP 404 cho repo, API repo và ZIP draft | FAIL | Grader ngoài nhóm chưa có quyền qua các link hiện tại | Chọn thư mục source trong ZIP hoặc owner tạo quyền truy cập được phép và kiểm bằng tài khoản ngoài nhóm |
| 4 · Dataset | Dataset truy cập được; link công khai hay server ngoài ít nhất hai năm khi dùng cho bộ quá lớn | [Main6](../../data/README.md), [Extended30](../week2/datasets.md), [Week 4](../week4/README.md) | 36 entry cùng HTRU2/PageBlocks tải từ link nguồn công khai và khớp hash | PARTIAL | Thời gian truy cập tương lai của nguồn và link nộp cuối chưa xác nhận | Nếu dùng server ngoài, owner bảo đảm link public đủ hai năm. Giữ nguồn tải và attribution từng snapshot |
| 4 · Đại diện và ZIP nộp | Một người nộp `[Group-ID].zip` lên Moodle | ZIP source và tài liệu nhóm | Đã kiểm ZIP nguồn, chưa có Group-ID hoặc lượt nộp Moodle | NOT VERIFIED | Nhóm cần chốt file nộp | Chỉ định người nộp và gom source, PDF, video theo đúng Group-ID |
| 4 · Video | Tối đa 30 phút, demo cải tiến, so sánh và giải thích | [`week3-review.mp4`](../week3/week3-review.mp4) | Bản rà dài 154 giây, kiểm metadata bằng `ffprobe` | NOT VERIFIED | Chưa chấm nội dung video bản nộp cùng kết quả mới | Nhóm duyệt bản nộp và kiểm bằng chứng của cả hai cải tiến |
| 4 · Báo cáo | PDF IEEE Conference với các phần được liệt kê | [PDF hiện tại](../ieee/main.pdf) | PDF bản hiện tại theo dõi trong Git, Week 4 được mô tả là kế hoạch | NOT VERIFIED | IEEE bản nộp và chất lượng trình bày chưa đánh giá trong audit | Nhóm duyệt báo cáo với bảng Week 4 trước khi nộp |

Mục 4 quy định trừ **50% tổng điểm** nếu link dataset hoặc source được nộp mà không truy cập được. Bản sao local đã xác minh các draft archive; người chấm cần nhận được archive theo quyền phù hợp nếu muốn kiểm raw lịch sử từng dòng. Quyền admin chỉ liên quan đến quản trị draft của owner, không phải bước cài hoặc chạy source ZIP.

## Sửa lỗi và kiểm thử

| File và hàm | Lỗi tái hiện | Bằng chứng sửa |
| --- | --- | --- |
| [`baselines.py`](../../src/ecod_lab/models/baselines.py), `HBOSBaseline.fit/decision_function` | NumPy nhận query rỗng, NaN/Inf và thừa cột, có thể trả điểm hợp lệ giả. Tham số alpha/tol hỏng làm điểm không hữu hạn hoặc sai điều kiện đuôi. | Kiểm ma trận, kích thước feature, trạng thái fit và alpha/tol của NumPy. Regression cả hai backend, hằng và ngoài miền. |
| [`baselines.py`](../../src/ecod_lab/models/baselines.py), `LOFBaseline.fit` | `n_neighbors=40.5` bị cắt lặng lẽ xuống 4 trên train 5 hàng; train một hàng đi qua bước cắt thành 0. | Kiểm tham số trước khi cắt và yêu cầu ít nhất hai mẫu. Giá trị hợp lệ vẫn lưu `n_neighbors_used_` thật. |
| [`benchmark.py`](../../src/ecod_lab/data/benchmark.py), `load_entry` | Nhãn `0.2`, `1.8` thành `0`, `1` trước kiểm. Sai chiều X có thể thành `IndexError`; ma trận nhãn bị ravel. | Kiểm nhãn gốc, shape, empty/Inf/complex, format và sau đó cast. Giữ NaN feature để imputation trên train. Kiểm lại 36 entry qua loader mới. |
| [`artifacts.py`](../../src/ecod_lab/evaluation/artifacts.py), `git_state`; demo, runner validation, Issue 20 và Bảng IV | ZIP có thể thiếu Git hoặc nằm bên trong một repo khác, dẫn tới lỗi khi lấy HEAD hoặc ghi nhầm revision của thư mục cha. Demo gặp lỗi này khi chạy từ ZIP. | Kiểm Git root trước khi ghi revision. Với ZIP, runner ghi revision null và demo ghi SHA của script trong trường nguồn. Regression và kiểm chạy từ ZIP. |
| [`ecod_paper.py`](../../src/ecod_lab/models/ecod_paper.py), [`ecod_background_pca.py`](../../src/ecod_lab/models/ecod_background_pca.py) | Complex mất phần ảo. Cột hằng có thể có skewness khác 0, moment tràn ở cỡ `1e180` và rounding PCA có thể làm hỏng tọa độ vẫn hữu hạn. | Kiểm số thực và hạng, nhận diện cột hằng, co giãn moment có điều kiện, bảo vệ tọa độ hữu hạn và chỉ cập nhật trạng thái sau fit thành công. |
| [`baselines.py`](../../src/ecod_lab/models/baselines.py) | NumPy HBOS trả vô cực với alpha dương cực nhỏ, dùng sai độ rộng ở biên phải khi bin không đều. LOF và Isolation Forest chấm trước fit trả `AttributeError`. | Dùng log trực tiếp khi alpha dưới miền chuẩn, dùng đúng bin biên và báo `RuntimeError` đồng nhất. |
| [`audit_scores.py`](../../experiments/audit_scores.py), [`verify_reproduction_scores.py`](../../experiments/verify_reproduction_scores.py), [`hung_artifacts.py`](../../src/ecod_lab/evaluation/hung_artifacts.py) | Rehash provenance tuần 4 có thể làm một số thay đổi lọt qua verifier cũ. Checker Bảng IV đọc argv khi import. Adapter native không xử lý revision null của ZIP. | Neo SHA của artifact đã công bố, kiểm model, split, row ID, nhãn, metric và fusion. Checker xác minh toàn ma trận, reader dùng dấu vết SHA từ source ZIP. |

- Trên macOS 14.6.1 arm64, Python 3.14.0 với lock và Python 3.12.6 với PyOD 3.6.7 đều đạt **151/151 unittest**. `pip check`, import, `compileall` và ví dụ tay đều qua. Coverage chạy với Python 3.12.15 cho model Paper 98%, Background 100%, PCA 92%, baseline 95%, preprocessing 100%, metrics 93% và runner tuần 4 82%. Ba module audit lần lượt đạt 32% (data), 32% (mechanisms) và 35% (scores) ở unit suite. Tổng của tập module đo là 61% có tính nhánh. Có thêm lượt integration chạy script trên artifact thật. [GitHub Actions Linux và Windows tại mốc kỹ thuật](https://github.com/hungstupid/ecod-lab03/actions/runs/47091263498).
- AI4I seed 0, 6.000 train và 2.000 validation, **6/6**. AP/AUC lần lượt ECODPaper 0,07641/0,76197, Background 0,13376/0,81639, PCA 0,23056/0,84714. Score, nhãn, row IDs và hai nhánh PCA khớp từng giá trị với gói tuần 3 trên cả sáu model trong lần smoke dùng dependency lock. [Kết quả smoke](ai4i-smoke.csv) · [Lệnh chạy lại](../../docs/reproducibility.md#demo-và-benchmark-mới).
- Kiểm bằng verifier gốc tại `7992bc3` và `7a1ff16`, đối chiếu độc lập **2.580 dòng** gồm 750 validation và 750 held-out tuần 2, cùng 1.080 validation tuần 3. Tuần 3 dùng lại 750 đối chứng. Hai replay Bảng IV tạo 250 raw mỗi lượt, đủ 250 ROC-AUC khớp trial CSV. Cả source lịch sử `511733d` và source hiện tại replay tuần 4 khớp từng byte hai CSV điểm và bảng metric, trên 4.659 mẫu. Tiêu chí PCA tuần 4 không đạt. [Kết quả lịch sử](score-audit.json) · [Hash verifier mới](verification-provenance.json).
- So diff theo Git cho lock, plan, bảng và điểm lịch sử, Bảng IV, video và `reports/ieee/`. File model Background giữ SHA cũ, với xử lý skewness sửa ở lớp cha. Hai source được chỉnh là Paper và PCA. Kiểm độc lập 36 entry/330 split, tái lập 150 dòng ablation và bài thử độ nhạy cũ, xác minh 60 lượt mới tách nhóm ở cả ba phần. [Cách tái lập](../../docs/reproducibility.md) · [CSV phép thử mới](group-holdout-per-run.csv).
- Clean checkout và ZIP mở trong môi trường Python 3.12 mới, tải dữ liệu từ cache trống. Workflow gồm 20 lượt demo, AI4I 6/6, native validation và report trên 5 seed, Extended30 Arrhythmia 3/3 và hai chế độ kiểm tuần 4 trong môi trường lock. Với ZIP, provenance lưu content hash của source. Hai lượt chạy tuần 4 dùng cùng thư viện đã khóa để so số chính xác. [Lệnh chạy](../../docs/reproducibility.md).

## Cấu trúc nguồn và phân loại file

Lượt audit đầu giảm từ 223 xuống 184 file. Lượt này có 188 file, gồm thêm một module regression test, CSV độ nhạy và hai bản provenance. Dung lượng blob tracked là khoảng 5,89 MiB tại `8e6e161`, 3,18 MiB tại `54b16a2` và 3,26 MiB ở bản hiện tại. Môi trường, cache và output tự sinh nằm ngoài phép đo.

```text
Trước 8e6e161
src/ecod_lab/{models,data,evaluation} · tests · experiments · data · results
artifacts/reproduction-table4 · docs · reports/{demo-validation,week1-validation,week1-cases,week2,week3,ieee,sources}

Sau audit
src/ecod_lab/{models,data,evaluation} · tests · experiments · data · results
.github/workflows · artifacts/reproduction-table4 · docs · reports/{audit,week1-cases,week2,week3,week4,ieee,sources}
```

- `KEEP` giữ code, cấu hình, test, ba nguồn canonical Bảng IV, bằng chứng và báo cáo phân tích cốt lõi. Hai file `__init__.py` rỗng dùng cho hai package riêng.
- `CONSOLIDATE` ở lượt đầu gộp ba cặp cùng Git blob về `artifacts/reproduction-table4/{trials.csv,SHA256SUMS}` và `docs/reproduction-table4.md`. Lượt này gộp hướng dẫn chạy lại tuần 4 vào trang tái lập, lưu đường dẫn đến bản chuẩn bị trước khi chấm.
- `ARCHIVE` ở lượt đầu giữ 60 file tại Git `8e6e161` và ZIP lịch sử đã đối chiếu byte. Gồm demo-validation, week1-validation, handoff, runtime và proof tích hợp cũ. [Đường dẫn lịch sử](../../docs/history.md).
- `REMOVE` có 0 file trong lượt này. [Kiểm kê từng file](file-inventory.csv).

## Phần còn cần xác nhận

- Raw của 250 trial Bảng IV ban đầu cần gói từ người chạy. Audit đã rà Git, PR #9, draft releases và hồ sơ local. Hai replay có nguồn và score được lưu riêng.
- Các raw archive tuần 2/3 nằm ở draft release riêng tư. Owner đã tải được bản có checksum. Giảng viên cần bản sao các archive và snapshot tương ứng nếu muốn tự kiểm raw. Demo, benchmark mới và tuần 4 chạy được từ ZIP với nguồn dữ liệu công khai.
- Giảng viên cần chấm demo/vấn đáp của nhóm về công thức, hai cải tiến, kết quả âm tuần 4, khác biệt PyOD/ECODPaper, giới hạn dữ liệu chồng lấn và các mục của bản nộp.

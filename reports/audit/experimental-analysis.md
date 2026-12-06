# Phân tích thực nghiệm ECOD Lab 03

Audit đọc lại 1.500 dòng tuần 2 và 1.080 dòng tuần 3 từ raw scores. 750 đối chứng trong tuần 3 dùng đúng raw scores validation tuần 2. Một khóa ghép cặp gồm dataset, split seed và model. AP và ROC-AUC được tính lại theo các điểm hòa. AP cộng precision theo mỗi bước tăng recall, còn ROC-AUC tính xác suất xếp hạng dương trên âm với nửa điểm cho hòa. Mỗi bảng tổng hợp dùng mean và sample SD qua seed rồi lấy macro đều theo dataset/entry. So sánh với dung sai hòa tuyệt đối `1e-12`. Các seed chia sẻ dữ liệu và có cùng test tuần 2 trong mỗi entry. [Đối chiếu run, metric, SD và thời gian](score-audit.json) · [Δ theo từng cặp](paired.csv).

## Cải tiến 1 · ECODBackground

ECODPaper chọn đuôi theo skewness trong nhánh tự động, rồi so ba tổng. Background giữ hai đuôi, dùng điểm mồi từ ECDF train để chia A/N, đo tỷ lệ điểm đuôi giữa A và nền, rồi học trọng số riêng theo cột. Trọng số không đổi khi chấm query. EC-GKDE là tiền lệ gán trọng số trái/phải bằng ước lượng mật độ. Thuật toán nhóm dùng tỷ số của trung bình điểm đuôi. Fit có chi phí `O(nd log n)` và chấm `O(md log n)` theo bản sắp xếp tham chiếu train. [Công thức, giả thuyết và tiền lệ](../../docs/ecod-background.md) · [Ví dụ tính tay](../../docs/ecod-background-example.md).

| Protocol | AP Paper → Background | ROC-AUC Paper → Background | ΔAP bỏ Satimage-2 | AP tăng / hòa / giảm |
| --- | ---: | ---: | ---: | ---: |
| Main6 validation | 0,44456 → 0,59700 | 0,84795 → 0,88045 | +0,04562 | 6 / 0 / 0 |
| Main6 held-out | 0,42990 → 0,62501 | 0,85280 → 0,87895 | +0,07791 | 6 / 0 / 0 |
| Extended30 validation | 0,50940 → 0,57375 | 0,78465 → 0,82082 | +0,04217 | 22 / 1 / 7 |
| Extended30 held-out | 0,50950 → 0,55938 | 0,77886 → 0,80602 | +0,02470 | 18 / 2 / 10 |

Trên Main6 held-out, Isolation Forest đạt AP 0,62059 và AUC 0,90715, so với 0,62501 và 0,87895 của Background. Trên Extended30 held-out, Background giảm AP 0,32000 trên ODDS Wine và 0,20500 trên DAMI WDBC. Hai bản Lympho/Lymphography hòa AP. Satimage-2 kéo macro lên đáng kể. Bỏ cả ODDS Satimage-2 lẫn ODDS Satellite, ΔAP Background − Paper held-out Extended30 còn **+0,01483**, và ΔROC-AUC **+0,02065** trên 28 entry. Đây là đối chiếu độ nhạy cho hai nguồn trùng vector. [Bảng Main6 held-out](../week2/heldout-main6-summary.csv) · [Bảng Extended30 held-out](../week2/heldout-extended30-summary.csv).

### Đối chứng cơ chế

Trên 30 fold Main6 validation đã khóa, chạy bốn bước với cùng train và query. Smoothing giữ ba nhánh của Paper. Fixed thay phép gộp bằng tổng đều hai đuôi. Learned dùng cùng điểm đuôi và thay trọng số bằng tỷ số A/N. Thí nghiệm đánh giá sự thay đổi điểm khi giữ cố định các thành phần còn lại ở từng bước. [Thiết kế đã ghi trước](../../docs/audit-protocols.md#cơ-chế-của-background) · [150 kết quả bổ sung và độ nhạy theo split](mechanism-per-run.csv).

| Scoring | Macro AP | Macro AP bỏ Satimage-2 |
| --- | ---: | ---: |
| ECODPaper | 0,44456 | 0,51851 |
| Làm trơn, giữ ba nhánh | 0,44331 | 0,51760 |
| Làm trơn, hai trọng số 0,5 | 0,57176 | 0,56306 |
| Làm trơn, trọng số học | 0,59700 | 0,56412 |

Phần tăng lớn nhất trong chuỗi đến từ đổi cách gộp đuôi. Trọng số học thêm +0,02525 AP trên Main6, còn +0,00107 khi bỏ Satimage-2. Fixed đạt AP cao hơn learned trên AI4I (0,17018 so với 0,16406) và Mammography (0,46310 so với 0,45174). Pilot A-only đạt macro AP 0,59946. Bằng chứng này giới hạn kết luận về hiệu chỉnh theo N, vì lựa chọn A/N có thể lệch khi điểm mồi xếp sai hoặc mẫu nền thiếu ổn định. Một đánh giá sau có thể đăng ký trước cách kiểm độ nhạy theo mức tạp nhiễm và các đợt thu thập mới. [Pilot A-only và fixed](../week3/pilot/per-dataset.csv).

AI4I seed 0 held-out minh họa đánh đổi ở ngưỡng phân vị 95% của điểm train. ECODPaper cho TP/FP/FN/TN = 12/104/56/1.828 và Background cho 22/97/46/1.835. Background xếp dòng 592 (nhãn 0) ở trên ngưỡng 7,2617. Tool wear 240 phút đóng góp 3,3369 trong điểm 7,2851. Dòng 69 (nhãn 1) có torque đóng góp 2,4755 nhưng tổng 5,9212, dưới ngưỡng. Đây là diễn giải điểm của model với nhãn nguồn, chưa xác định nguyên nhân hỏng của máy. [Nhãn AI4I và các trường đầu vào](../../data/README.md).

## Cải tiến 2 · ECODBackgroundPCA

Cột riêng lẻ có thể nằm trong vùng thường dù tổ hợp giữa các cột hiếm. Full SVD fit train tách các hướng tuyến tính, giữ cả hướng phương sai nhỏ còn hạng số, rồi chấm hai ECODBackground trên cột gốc và trên các trục đã chia theo độ lệch chuẩn train. Điểm ghép là `0.5 × S_original/d + 0.5 × S_PCA/r`. SPAD+ kết hợp đặc trưng gốc với PCA trong bộ chấm histogram, còn nghiên cứu địa hóa thử ECOD trên trục PCA/ICA. Thiết kế hiện tại xét mức tăng thêm của nhánh PCA đối với Background, với đối chứng original-only, PCA-only và phép xoay ngẫu nhiên trong pilot. [Công thức, độ phức tạp, tiền lệ và ví dụ tính tay](../../docs/ecod-background-pca.md).

| Validation | So sánh | ΔAP | ΔROC-AUC | ΔAP bỏ Satimage-2 | AP tăng / hòa / giảm |
| --- | --- | ---: | ---: | ---: | ---: |
| Main6 | Background − Paper | +0,15244 | +0,03250 | +0,04562 | 6 / 0 / 0 |
| Main6 | PCA − Background | +0,05851 | +0,03835 | +0,04672 | 5 / 0 / 1 |
| Main6 | PCA − Paper | +0,21096 | +0,07085 | +0,09234 | 5 / 0 / 1 |
| Extended30 | Background − Paper | +0,06435 | +0,03617 | +0,04217 | 22 / 1 / 7 |
| Extended30 | PCA − Background | −0,01059 | +0,00387 | −0,01474 | 11 / 1 / 18 |
| Extended30 | PCA − Paper | +0,05376 | +0,04004 | +0,02744 | 20 / 1 / 9 |

Main6 đã dùng trong pilot. Trên Extended30, PCA cải thiện AP mạnh trên DAMI Ionosphere (+0,22950, SD 0,03897) nhưng giảm trên ODDS Wine (−0,22065) và DAMI KDDCup99 (−0,14435, SD 0,03363). Bỏ cả Satimage-2 và Satellite, ba ΔAP Extended30 theo thứ tự trong bảng là +0,03361, −0,01624 và +0,01737. Dòng AI4I 1123 hạng 145 → 50, còn dòng Mammography 2229 hạng 38 → 68. Cả hai đều có nhãn dương và nhánh PCA-only lần lượt xếp hạng 40 và 138. [Điểm và hạng hai ca](../week3/rank-cases.csv).

Tách điểm của hai nhánh từ raw cùng split cho thấy trên Main6, AP macro của original-only, PCA-only và ghép lần lượt là 0,59700, 0,53958 và 0,65552. Ghép thắng nhánh đơn tốt hơn ở 3/6 bộ. Trên Extended30, ba AP tương ứng là 0,57375, 0,46554 và 0,56315. Ghép thắng/hòa/thua nhánh đơn tốt hơn ở 6/1/23 entry. Tuy vậy, ghép đạt ROC-AUC macro 0,82469 so với 0,82082 của original-only. Kết quả phù hợp với trường hợp các cặp dương–âm tổng thể được sắp xếp tốt hơn dù thứ hạng dương đầu danh sách giảm. So sánh nhánh tốt nhất dùng nhãn sau khi chấm để mô tả dữ liệu. Một cách chọn nhánh để triển khai sẽ cần tập đánh giá riêng. [Provenance kiểm raw](verification-provenance.json).

Trong pilot Main6, ghép PCA đạt macro AP 0,65552 và ghép phép xoay ngẫu nhiên đạt 0,59035. Phép xoay cố định dùng cùng số trục mục tiêu. Audit tính lại 72 nhóm từ 360 dòng pilot và đối chiếu 60 điểm AP/AUC theo cặp model–split với kết quả chính thức. Mô phỏng của Hy cho thấy ở kịch bản lệch cấu trúc phụ thuộc, AP Background → PCA là 0,10854 → 0,23731. Với kịch bản dịch một cột, AP tăng từ 0,63646 lên 0,93346. Mô phỏng minh họa khả năng khai thác các tổ hợp tuyến tính. Kết quả Main6 đã quan sát khi phát triển và một phép xoay đối chứng có phạm vi suy luận hạn chế. [Pilot](../week3/pilot/per-dataset.csv) · [Hai mô phỏng 10 seed](../week3/hy-simulation-replay.csv).

Trên hai snapshot ngoài phát triển đã khóa, PCA giảm AP, mạnh nhất ở HTRU2. PCA-only đạt AP 0,33338 so với original-only 0,74658 trên HTRU2 và 0,41487 so với 0,46388 trên PageBlocks. Dữ liệu thứ hạng cho thấy điểm PCA làm giảm lượng mẫu dương ở đầu bảng. Khi ghép cứng 50/50, nhánh chiếu có thể lấn át tín hiệu mạnh theo từng cột. Vai trò riêng của phép xoay, chuẩn hóa và trọng số chưa được cô lập trên hai split. Chi phí thêm từ SVD `O(nd min(n,d))`, phép chiếu `O(ndr + mdr)` và ECDF của `r` trục. Tuần 3 ghi riêng thời gian PCA mới và đối chứng tái sử dụng. Tuần 4 đo cả ba model cùng máy trong một lượt. [Kết luận, điểm và thời gian tuần 4](../week4/README.md).

## Dữ liệu, leakage và độ nhạy

Đã tải công khai và kiểm SHA-256 của 36 entry Main6/Extended30, gồm raw và member ARFF có hash ghim. Kiểm kê 330 split, đủ train/val/test và 0 giao row ID. `row_id` là vị trí 0-based trong snapshot. ODDS Shuttle dùng tập lấy mẫu ngẫu nhiên 10.000/49.097 với seed 2026, giữ ID dòng gốc. MAT/NPZ thiếu từ điển tên cột dùng `feature_0`, …, còn ARFF giữ tên nguồn sau khi bỏ ID và nhãn `Outlier`. AI4I dùng allowlist 5 biến vận hành, bỏ `UDI`, `Product ID`, `Type`, `Machine failure` và năm cờ nguyên nhân khỏi X. Bảng I của paper không có AI4I. Không thấy ô thiếu trong các snapshot dùng. Cột hằng có ở ODDS Arrhythmia, ODDS Optdigits và DAMI KDDCup99. Pipeline phát hiện và loại cột hằng từ train của từng fold. [Kiểm kê](data-inventory.json) · [330 bảng chỉ số và overlap](split-overlap.csv) · [Danh sách paper](https://arxiv.org/html/2201.00382v3#S4.T1).

**Exact-feature overlap.** Breastw dư 234 dòng và các fold Main6 có 24–31 vector chung giữa train/validation, 24–26 giữa train/test. Mammography dư 3.335 dòng và có một nhóm vector với nhãn mâu thuẫn. Chỉ 1–3 vector chung giữa train/validation nhưng chứa 642–693 dòng validation, và có hai vector chung giữa train/test. DAMI Cardiotocography cũng có hai nhóm mâu thuẫn nhãn. Điều này có thể tạo phụ thuộc giữa các split dù ID hàng tách biệt. Entity ID cho cá thể gốc thường không có trong snapshot. Upstream đã chuẩn hóa, bỏ trùng hoặc nhị phân hóa ở một số bản, nên không thể kiểm độc lập quy trình tiền xử lý upstream. [Manifest và giới hạn nguồn](../week2/datasets.md).

**Overlap giữa dataset.** Năm bộ Main6 ngoài AI4I có cùng snapshot trong Extended30. Tất cả 5.801 vector phân biệt của Satimage-2 xuất hiện trong ODDS Satellite. Trên các vector chung có 1.333 nhãn `0` ở Satimage-2 và `1` ở Satellite. Hai suite và các entry cùng nguồn không cung cấp bằng chứng độc lập như khi có dataset mới. So khớp vector nguồn dùng cùng thứ tự cột, vì thế có thể bỏ sót quan hệ sau khi đổi thang đo hay cột. [Kết quả so trùng](data-inventory.json).

**Độ nhạy theo nhóm vector.** Giữ ngoài test cố định, dùng lại development pool và chia train/validation theo nhóm exact vector. Năm seed cho mỗi bộ, 0 nhóm chung giữa train/validation. Breastw vẫn ổn định. Mammography đổi đáng kể thành phần validation và thứ hạng. Kích thước validation Mammography tăng từ 2.237 lên 2.697, vẫn có 52 dương. Một vài nhóm lớn quyết định nhiều hàng đi cùng nhau, do đó đây là phép kiểm độ nhạy theo giao thức và thành phần mẫu. [Kết quả từng seed](mechanism-per-run.csv) · [Thiết kế](../../docs/audit-protocols.md#độ-nhạy-với-các-vector-trùng).

| Dataset | Split | AP Paper | AP Background | AP PCA | ROC-AUC Paper / Background / PCA |
| --- | --- | ---: | ---: | ---: | ---: |
| Breastw | Row-wise | 0,97984 | 0,98756 | 0,99081 | 0,98839 / 0,99391 / 0,99513 |
| Breastw | Nhóm tách giữa train/validation | 0,98751 | 0,99071 | 0,99403 | 0,99331 / 0,99541 / 0,99682 |
| Mammography | Row-wise | 0,42811 | 0,45174 | 0,42076 | 0,90910 / 0,91367 / 0,90326 |
| Mammography | Nhóm tách giữa train/validation | 0,01769 | 0,34343 | 0,57593 | 0,06538 / 0,39231 / 0,62692 |

### Độ nhạy khi tách cả ba phần

Audit tiếp theo đăng ký trước phép chia theo vector trên toàn snapshot của hai bộ đã dùng phát triển. Test nhóm mới cố định qua năm seed. Mười tệp điểm qua kiểm checksum, ID không giao, vector không giao giữa cả ba phần, nhãn và AP/ROC-AUC tính lại độc lập. Bảng là mean ± sample SD của AP và mean của ROC-AUC. [Thiết kế](../../docs/audit-protocols.md#chia-nhóm-xuyên-suốt-train-validation-và-test) · [60 dòng theo seed](group-holdout-per-run.csv) · [Hash và trạng thái tiền xử lý](group-holdout-provenance.json).

| Dataset | Phần | AP Paper | AP Background | AP PCA | ROC-AUC Paper / Background / PCA |
| --- | --- | ---: | ---: | ---: | ---: |
| Breastw | Validation | 0,97650 ± 0,00670 | 0,98943 ± 0,00729 | 0,98695 ± 0,00622 | 0,98500 / 0,99464 / 0,99328 |
| Breastw | Test | 0,97086 ± 0,00079 | 0,97927 ± 0,00058 | 0,98772 ± 0,00131 | 0,98188 / 0,99012 / 0,99359 |
| Mammography | Validation | 0,30125 ± 0,10764 | 0,47861 ± 0,10367 | 0,34597 ± 0,10282 | 0,84898 / 0,90217 / 0,87965 |
| Mammography | Test | 0,02724 ± 0,00000 | 0,34553 ± 0,02901 | 0,58226 ± 0,00000 | 0,08654 / 0,40577 / 0,64423 |

Mammography có 52/1.953 mẫu dương ở validation và 52/3.374 ở test. Nhóm vector lớn nhất có 3.329 dòng đi cùng nhau vào test, chiếm 98,7% số dòng test. ΔAP ghép cặp PCA − Background đổi dấu từ −0,13264 ± 0,01031 ở validation (giảm cả 5 seed) sang +0,23673 ± 0,02901 ở test (tăng cả 5 seed). Breastw có 48/137 dương ở test, và mọi model giữ AP trên 0,97. Kết quả Mammography phản ánh độ nhạy với cấu trúc nhóm và tần suất lớp của các phần đã chia. Năm seed dùng chung test và hai snapshot đã phục vụ phát triển. Vì vậy kết luận ở mức độ nhạy theo split, với dữ liệu ở cấp vector thay cho entity ID.

## Đánh giá tương đương Bảng IV

Kiểm SHA-256 CSV, đủ 25 cặp model–dataset và 10 trial mỗi cặp. Đối chiếu mean/sample SD khi làm tròn theo bảng bàn giao. Chạy lại từ nguồn `91dce1b` với CPython 3.12.6 và PyOD 3.6.7. Tính lại AUC trên 250 file score của replay, khớp đủ 250 AUC bàn giao trong `1e-12` trên macOS. Không tìm được đủ 250 raw scores của lần bàn giao ban đầu trong repository, releases, PR và checkout hiện có. Báo cáo kiểm chéo cũ còn ghi chênh lệch 9/10 trial LOF/Breastw giữa Windows và macOS, tối đa 0,00375. Paper dùng split 60/40 trên tập của tác giả, nhóm dùng 60/40 trong development pool 80%, với nguồn mirror, tiền xử lý và hai bản ECOD khác nhau. [Phân tích reproduction](../reproduction-analysis.md) · [Trials gốc](../../artifacts/reproduction-table4/trials.csv).

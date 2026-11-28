# Issue #19 — Ghi chú kiểm chứng PCA và đối chứng ECODBackground

- **Thời gian:** Tuần 3, từ 23/11 đến 29/11/2026 (UTC+7).
- **Người phụ trách:** Khang Hy.
- **Người kiểm tra chéo:** Khiêm.
- **Issue liên quan:** #18.
- **PR triển khai PCA được review:** #22.

## 1. Mục tiêu

Kiểm chứng độc lập khi nào PCA có thể cải thiện ECODBackground, đồng thời xác nhận các phương pháp trong benchmark được đánh giá trên cùng điều kiện dữ liệu, cách chia tập, tiền xử lý và chiều điểm.

ECODBackground là phương pháp đối chứng chính để đo tác động tăng thêm của PCA.

## 2. Review triển khai PCA — PR #22

Đã review triển khai `ECODBackgroundPCA` trong PR #22 của Khiêm.

Các nội dung được kiểm tra gồm:

- PCA được fit trên tập train.
- Xử lý numerical rank và giữ các trục có hạng hợp lệ.
- Chuẩn hóa theo số trục PCA được giữ lại.
- Kết hợp điểm ECODBackground ở không gian gốc và không gian PCA theo tỷ trọng 50/50.
- Kiểm tra tính ổn định của điểm một mẫu khi thay đổi batch chấm điểm.

Người phụ trách đã gửi approving review cho PR #22. PR vẫn đang mở tại thời điểm ghi chú này.

Phần cần đối chiếu thêm nếu có artifact phù hợp: numerical rank, chuẩn hóa tọa độ và cách xử lý tie so với thử nghiệm pilot của Phúc.

## 3. Mô phỏng cơ chế PCA

Đã triển khai hai kịch bản trên dữ liệu hai chiều có tương quan:

1. **Phá vỡ quan hệ giữa hai cột:** hoán vị một cột ở các mẫu bất thường, giữ phân phối biên nhưng phá vỡ quan hệ giữa hai cột.
2. **Lệch một cột:** tạo bất thường bằng cách dịch chuyển rõ rệt một cột.

Hai phương pháp được chạy trên cùng mẫu và cùng seed. Mỗi kịch bản có 10 seed.

Kết quả tổng hợp:

| Kịch bản | Phương pháp | AP trung bình | ROC-AUC trung bình |
|---|---|---:|---:|
| Phá vỡ tương quan | ECODBackground | 0.1085 | 0.5465 |
| Phá vỡ tương quan | ECODBackground + PCA | 0.2373 | 0.7164 |
| Lệch một cột | ECODBackground | 0.6365 | 0.9733 |
| Lệch một cột | ECODBackground + PCA | 0.9335 | 0.9956 |

Chênh lệch ghép cặp PCA trừ ECODBackground:

- Phá vỡ tương quan: AP trung bình +0.128770; ROC-AUC trung bình +0.169860.
- Lệch một cột: AP trung bình +0.296998; ROC-AUC trung bình +0.022338.
- PCA có kết quả cao hơn baseline ở cả 10/10 seed trong từng kịch bản và từng chỉ số.

**Giới hạn diễn giải:** Đây là mô phỏng minh họa cơ chế, không phải benchmark thực nghiệm trên Main6 hoặc Extended30. Không dùng kết quả này để kết luận PCA luôn tốt hơn.

## 4. Benchmark Main6 và Extended30

### 4.1. Các phương pháp

**Main6 — 6 phương pháp:**

- ECODBackground + PCA.
- ECODBackground.
- ECODPaper.
- Isolation Forest.
- LOF.
- HBOS NumPy.

Tổng số lượt: 6 bộ dữ liệu × 5 seed × 6 phương pháp = 180.

**Extended30 — 3 phương pháp:**

- ECODBackground + PCA.
- ECODBackground.
- ECODPaper.

Tổng số lượt: 30 bộ dữ liệu × 10 seed × 3 phương pháp = 900.

### 4.2. Kết quả chạy

- Main6: 180/180 lượt hoàn tất, không có run lỗi.
- Extended30: 900/900 lượt hoàn tất, không có run lỗi.
- Không chấm điểm trên tập test.
- Kết quả được lưu trong các thư mục `results/issue19-main6-pca-20261126/` và `results/issue19-extended30-pca-20261126/`.

### 4.3. So sánh ghép cặp PCA với ECODBackground

Ghép cặp theo dataset và seed, tính chênh lệch điểm PCA trừ ECODBackground.

**Main6:**

- 30 cặp quan sát.
- AP: chênh lệch trung bình +0.058513; 21 thắng, 0 hòa, 9 thua.
- ROC-AUC: chênh lệch trung bình +0.038347; 24 thắng, 0 hòa, 6 thua.

**Extended30:**

- 300 cặp quan sát.
- AP: chênh lệch trung bình −0.010593; 107 thắng, 27 hòa, 166 thua.
- ROC-AUC: chênh lệch trung bình +0.003869; 109 thắng, 29 hòa, 162 thua.

Kết quả cho thấy tác động của PCA phụ thuộc bộ dữ liệu. Main6 có cải thiện trung bình ở cả hai chỉ số; Extended30 có AP trung bình giảm nhẹ và ROC-AUC chỉ tăng rất nhỏ.

Không kết luận PCA luôn cải thiện ECODBackground.

## 5. Đối chiếu kết quả Week 2

Đã kiểm tra điều kiện tái sử dụng kết quả cũ theo tài liệu bàn giao Week 2, tập trung vào:

- Bộ dữ liệu và row ID gốc.
- Seed và split.
- Tiền xử lý.
- Các mẫu được dùng để đánh giá và nhãn thật.
- Cấu hình, backend và chiều điểm.
- Raw scores, AP và ROC-AUC.

Các đối chiếu raw score đã thực hiện:

- Main6 Ionosphere, seed 0: 5 phương pháp baseline khớp raw scores.
- Main6 Mammography, seed 0: 5 phương pháp baseline khớp raw scores.
- Extended30 Arrhythmia, seed 0: hai biến thể `odds-arrhythmia` và `dami-arrhythmia`, mỗi biến thể có ECODBackground và ECODPaper, tổng cộng 4 trường hợp.

Ở các trường hợp trên, row IDs, nhãn, dữ liệu validation và raw scores khớp chính xác; chênh lệch raw score lớn nhất bằng 0. AP và ROC-AUC tính lại cũng khớp.

**Phạm vi:** Đây là các trường hợp đối chiếu trực tiếp đã thực hiện, không đồng nghĩa toàn bộ seed của hai benchmark đã được so sánh raw score với Week 2.

## 6. Kiểm tra PCA state và split

Đã kiểm tra 330 PCA state:

- Hash file state khớp metadata.
- Kích thước mean, components, scales và singular values hợp lệ.
- Giá trị hữu hạn và scales dương.
- Numerical rank và số thành phần giữ lại nhất quán.
- Các thành phần PCA trực chuẩn trong sai số số học.
- Cấu hình tham chiếu train và tỷ trọng kết hợp được ghi đúng.
- Không có lỗi trong 330 state.

Đã kiểm tra tiếp mối liên hệ giữa PCA state và split archive:

- 330/330 PCA train row IDs khớp chính xác train row IDs trong split tương ứng.
- Số lượng train và validation khớp metadata.
- Không phát hiện trùng lặp hoặc giao nhau giữa train, validation và test theo row IDs và split indices.
- Metadata xác nhận không chấm test set.

Kết quả: **330/330 PCA train/split mappings đạt, 0 lỗi.**

## 7. Related work và phạm vi khảo sát

Hai tài liệu liên quan cần được tích hợp vào phần tổng quan:

1. **SPAD+ (2019):** https://arxiv.org/abs/1909.12702
   - Tiền lệ sử dụng principal components cùng feature gốc trong phát hiện bất thường dựa trên histogram.
   - Liên quan tới khả năng phát hiện bất thường do phá vỡ quan hệ giữa các feature.
   - Không phải phương pháp ECODBackground + PCA.

2. **ECOD trên PCA/ICA:** https://doi.org/10.1016/j.gexplo.2024.107662
   - Nghiên cứu áp dụng ECOD trong không gian PCA và ICA trên dữ liệu địa hóa.
   - Là tiền lệ gần hơn với việc kết hợp ECOD và biến đổi không gian.
   - Bối cảnh dữ liệu và cách triển khai không đồng nhất với benchmark Issue #19.

Nhóm không tuyên bố PCA kết hợp anomaly detection hoặc ECOD trên PCA/ICA là ý tưởng mới. Phạm vi kiểm chứng của Issue #19 là cách kết hợp ECODBackground ở không gian gốc và không gian PCA, chuẩn hóa và ghép điểm, xử lý numerical rank, cùng đánh giá có kiểm soát trên Main6 và Extended30.

## 8. Việc còn lại

- Đối chiếu với artifact pilot của Phúc nếu có để làm rõ khác biệt về numerical rank, chuẩn hóa tọa độ và tie handling.
- Hoàn thiện discrepancy note và gửi Phúc nếu phát hiện sai khác.
- Tích hợp bảng benchmark và related work vào bản báo cáo chung.
- Tiếp tục cập nhật tài liệu khi có kết quả kiểm tra chéo mới.

## 9. Phạm vi và khả năng tái lập

Mã chạy benchmark, cấu hình, mô phỏng và kiểm thử liên quan nằm trong `experiments/` và `tests/`.

Các kết quả chi tiết và metadata chạy được lưu trong thư mục `results/` cục bộ. Khi chia sẻ hoặc tái lập, cần sử dụng đúng cấu hình, dữ liệu, môi trường và split tương ứng; không suy rộng các đối chiếu raw score đã chọn thành xác nhận cho mọi seed.

## 10. Kiểm chứng độc lập artifact PCA đã khôi phục — PR #24 và #25

Sau khi Hưng bàn giao benchmark chạy trên revision PCA đã khôi phục, đã thực hiện kiểm tra độc lập hai fold mẫu từ release `hung-issue20-pca-fixed-20261128`.

### 10.1. Xác nhận revision triển khai

- PR #24 khôi phục file `ecod_background_pca.py` từ revision `f0cb6f2f465fcffabd7ef2cd82d06eab6abddf05`.
- SHA-256 file triển khai đối chiếu được: `a0358b3eb281ba8141bb33a19e7c275ca9470f51ef0980c57a93d0264f40f1c1`.
- File trong PR #24 khớp chính xác file tại revision được Hưng công bố.
- Đã đọc phần projection và scoring: phép chiếu sử dụng thứ tự tính toán ổn định theo từng hàng; `decision_function` lấy điểm từ `explain`.

### 10.2. Kiểm tra checksum release

Đã tải release `hung-issue20-pca-fixed-20261128` và xác minh SHA-256SUMS.

Cả bốn artifact đều có checksum hợp lệ:

- `week3-pca-fixed-main6.tar.gz`
- `week3-pca-fixed-extended30.tar.gz`
- `week3-pca-fixed-handoff.tar.gz`
- `ecod-lab03-hung-week3-pca-fixed-source.zip`

### 10.3. Đối chiếu độc lập hai fold mẫu

| Nội dung | Main6 — AI4I, seed 0 | Extended30 — DAMI InternetAds, seed 0 |
|---|---:|---:|
| Train rows | 6.000 | 1.179 |
| Validation rows | 2.000 | 393 |
| PCA rank | 5 | 638 |
| Số mẫu dương validation | 68 | 73 |
| AP tính lại | 0.230564207608366 | 0.637613738069139 |
| ROC-AUC tính lại | 0.847141030325174 | 0.841395547945206 |
| Fusion max absolute difference | 0 | 0 |
| Train row ID hash | Khớp | Khớp |
| Validation row ID hash | Khớp | Khớp |
| PCA state hash | Khớp | Khớp |
| Train-validation overlap | 0 | 0 |

AP và ROC-AUC được tính lại độc lập từ `y_true` và `scores` bằng scikit-learn. Kết quả khớp với `per_run.csv` trong sai số số học.

Công thức fusion được kiểm tra lại trực tiếp; sai khác lớn nhất giữa điểm tái tạo và `scores` bằng 0 ở cả hai fold.

Row ID hash được tính theo đúng hàm `array_hash()` trong `src/ecod_lab/data/benchmark.py`, bao gồm chuẩn hóa dtype, shape và bytes. Hash tính lại khớp metadata `run.json` cho cả train và validation.

Ngoài ra:

- Train IDs và validation IDs đều duy nhất trong từng fold.
- Không có giao nhau giữa train và validation.
- `learned_state_before_score_sha256` và `learned_state_after_score_sha256` giống nhau.
- Metadata ghi `reference_mode=train`, `test_scored=False`.
- PCA state hash trong metadata khớp hash file `pca_state.npz`.

### 10.4. Kết luận và giới hạn

Hai fold mẫu AI4I và DAMI InternetAds đã vượt qua kiểm tra độc lập về metrics, công thức fusion, row IDs, split separation và PCA state.

Đây là kiểm chứng mẫu trên hai fold, không phải xác minh lại toàn bộ 1.080 lượt benchmark. Các thống kê tổng thể Main6 và Extended30 ở Mục 4 là kết quả bàn giao của Hưng; không được diễn giải thành toàn bộ đã được người phụ trách Issue #19 tính lại độc lập.

Đã có đối chiếu mã nguồn và kết quả pilot của Phúc tại PR #26; chi tiết xem Mục 10.5. Phạm vi đối chiếu pilot được giới hạn ở 30 split Main6 được báo cáo, không thay thế việc kiểm chứng toàn bộ benchmark.


### 10.5. Đối chiếu pilot Phúc (PR #26)

Đối chiếu `reports/week3/pilot.py` trong PR #26 với implementation PCA được khôi phục tại commit `f0cb6f2` cho thấy các quy tắc cốt lõi thống nhất:

- **Numerical rank:** cả hai dùng ngưỡng `s_max × max(n_samples, n_features) × eps` và giữ singular values lớn hơn ngưỡng.
- **Chuẩn hóa tọa độ:** cả hai chia tọa độ PCA cho `singular_value / sqrt(n_train - 1)`.
- **Ổn định số học:** cả hai làm tròn tọa độ PCA đến 12 chữ số thập phân trước khi tính ECODBackground.
- **Tie trong báo cáo thứ hạng:** README của pilot mô tả dùng average rank cho các trường hợp tie. Việc làm tròn tọa độ trong code nhằm ổn định phép tính số học; không đồng nhất hai cơ chế này.

Pilot dùng `sklearn.PCA(svd_solver="full").transform()`, trong khi implementation được khôi phục tính phép chiếu bằng `einsum` với thứ tự cộng cố định nhằm hạn chế sai khác theo batch. Vì vậy, công thức và quy tắc xử lý chính tương đương, nhưng không khẳng định mọi tọa độ trung gian phải giống tuyệt đối trên mọi nền tảng.

Theo README và evidence của PR #26, 30 split pilot Main6 có row IDs và labels khớp; AP và ROC-AUC khớp trong sai số `1e-12`; sai khác fusion lớn nhất được báo cáo là `2.22e-16`. Đây là kết quả đối chiếu do Phúc báo cáo trong PR #26, không phải 30 split được người phụ trách Issue #19 tự chạy lại độc lập.

`random_axes` trong pilot là một control dùng random rotation, không phải implementation PCA; không dùng kết quả control này để kết luận về tính tương đương của PCA.

**Kết luận:** không thấy sai khác về công thức numerical rank, chuẩn hóa tọa độ và làm tròn tọa độ giữa pilot và implementation được khôi phục. Kết luận này dựa trên đối chiếu mã nguồn và kết quả pilot được bàn giao; phạm vi kết quả pilot được báo cáo là 30 split Main6.

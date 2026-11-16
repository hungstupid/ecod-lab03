# Đánh giá tương đương Bảng 4 của paper ECOD (Issue #2)

Trạng thái: đã hoàn thành 250 lượt đánh giá tương đương. Kết quả, protocol, cấu hình và giới hạn được trình bày tại mục 1–7; tài liệu chờ kiểm tra chéo và tích hợp vào báo cáo chung.

## 1. Kết quả được chọn từ paper

- Nguồn: Bảng 4, ROC-AUC, paper ECOD (arXiv:2201.00382v3).
- Dataset: Breastw, Cardio, Ionosphere, Mammography, Satimage-2, lựa chọn theo các dataset tương ứng trong Bảng 4 của paper. Định dạng file dữ liệu nhóm sử dụng được ghi trong metadata của từng dataset.
- Phương pháp: ECOD, Isolation Forest, HBOS, LOF.
- Chỉ số: ROC-AUC.
- Giá trị trong paper (test 40%, trung bình 10 lần chạy):

| Dataset | ECOD | IForest | HBOS | LOF |
|---|---:|---:|---:|---:|
| Breastw | 0.994 | 0.987 | 0.983 | 0.47 |
| Cardio | 0.897 | 0.923 | 0.835 | 0.574 |
| Ionosphere | 0.831 | 0.847 | 0.561 | 0.875 |
| Mammography | 0.894 | 0.86 | 0.834 | 0.729 |
| Satimage-2 | 0.985 | 0.995 | 0.98 | 0.458 |

Lưu ý khi dẫn paper: Bảng 1 ghi Breastw 683 mẫu nhưng mục 3.3.1 ghi 369 mẫu; hàng
"Ionosphere (arff)" trong Bảng 1 có kích thước 768×8, giống Pima, nên chỉ dùng hàng `(mat)`.

## 2. Protocol: paper và nhóm

Đây là **đánh giá tương đương**, không phải tái hiện y hệt.

| | Paper | Nhóm |
|---|---|---|
| Tập chấm | 40% test | 40% của phần dữ liệu ngoài test cố định (seed 2026); pool = 80% số dòng nên train ≈ 48% và đánh giá ≈ 32% tổng số dòng |
| Số lần | 10 | 10 |
| Cách chia | không nói rõ | phân tầng, seed = số thứ tự lần chạy |
| Tiền xử lý | không mô tả trong phần đã đọc | median, bỏ cột hằng, StandardScaler, fit trên train |
| Tham số | không nêu trong phần đã đọc | mặc định, không chọn theo kết quả |
| Phiên bản ECOD | PyOD (theo paper) | `ecod-paper` (bản theo paper) và `ecod-pyod` (PyOD nguyên bản) |

Script có đọc metadata chỉ số dòng của tập test cố định để kiểm tra rằng pool không giao với test. Tuy nhiên, các mẫu thuộc test cố định không được sử dụng để fit preprocessing, huấn luyện mô hình hoặc tính ROC-AUC trong thực nghiệm này. Trường `test_scored=false` trong `run.json` là thông tin cấu hình của lần chạy, không phải phép đo độc lập; việc không sử dụng test được xác định từ protocol và cách triển khai script.

## 3. Kết quả của nhóm

### 3.1. Kết quả thực nghiệm

Nhóm đã hoàn thành đánh giá tương đương trên 5 dataset và 5 mô hình, với 10 trials cho mỗi cặp dataset–mô hình, tổng cộng **250 lượt chạy**.

- Số lượt chạy: 250.
- Số lượt thành công: 250.
- Số lượt lỗi: 0.
- Test cố định: không được sử dụng để tính điểm (`test_scored = false`).
- Chỉ số: ROC-AUC.
- Kết quả được trình bày dưới dạng trung bình ± độ lệch chuẩn mẫu.

Bảng dưới đây đối chiếu kết quả paper và kết quả thực nghiệm của nhóm. Δ = kết quả nhóm − kết quả paper.

| Dataset | Mô hình | Paper | Nhóm (TB ± std) | Δ | Trials |
|---|---|---:|---:|---:|---:|
| breastw | ecod-paper | 0.994 | 0.988 ± 0.006 | -0.006 | 10 |
| breastw | ecod-pyod | 0.994 | 0.991 ± 0.004 | -0.003 | 10 |
| breastw | hbos | 0.983 | 0.981 ± 0.009 | -0.002 | 10 |
| breastw | isolation-forest | 0.987 | 0.989 ± 0.007 | +0.002 | 10 |
| breastw | lof | 0.470 | 0.470 ± 0.048 | 0.000 | 10 |
| cardio | ecod-paper | 0.897 | 0.874 ± 0.016 | -0.023 | 10 |
| cardio | ecod-pyod | 0.897 | 0.928 ± 0.010 | +0.031 | 10 |
| cardio | hbos | 0.835 | 0.823 ± 0.030 | -0.012 | 10 |
| cardio | isolation-forest | 0.923 | 0.926 ± 0.015 | +0.003 | 10 |
| cardio | lof | 0.574 | 0.610 ± 0.029 | +0.036 | 10 |
| ionosphere | ecod-paper | 0.831 | 0.738 ± 0.033 | -0.093 | 10 |
| ionosphere | ecod-pyod | 0.831 | 0.780 ± 0.031 | -0.051 | 10 |
| ionosphere | hbos | 0.561 | 0.587 ± 0.039 | +0.026 | 10 |
| ionosphere | isolation-forest | 0.847 | 0.876 ± 0.024 | +0.029 | 10 |
| ionosphere | lof | 0.875 | 0.906 ± 0.027 | +0.031 | 10 |
| mammography | ecod-paper | 0.894 | 0.899 ± 0.012 | +0.005 | 10 |
| mammography | ecod-pyod | 0.894 | 0.904 ± 0.011 | +0.010 | 10 |
| mammography | hbos | 0.834 | 0.825 ± 0.016 | -0.009 | 10 |
| mammography | isolation-forest | 0.860 | 0.851 ± 0.013 | -0.009 | 10 |
| mammography | lof | 0.729 | 0.721 ± 0.025 | -0.008 | 10 |
| satimage-2 | ecod-paper | 0.985 | 0.883 ± 0.026 | -0.102 | 10 |
| satimage-2 | ecod-pyod | 0.985 | 0.964 ± 0.017 | -0.021 | 10 |
| satimage-2 | hbos | 0.980 | 0.976 ± 0.017 | -0.004 | 10 |
| satimage-2 | isolation-forest | 0.995 | 0.994 ± 0.006 | -0.001 | 10 |
| satimage-2 | lof | 0.458 | 0.410 ± 0.071 | -0.048 | 10 |

Lưu ý: Giá trị Paper trên hai dòng `ecod-paper` và `ecod-pyod` là cùng một giá trị tham chiếu ECOD từ Table IV, được lặp lại để thuận tiện đối chiếu; không phải hai kết quả ECOD riêng biệt được paper báo cáo.

### 3.2. Nhận xét kết quả

- **Breastw:** ECOD theo paper đạt 0.988, gần với giá trị paper 0.994. ECOD PyOD đạt 0.991. Các baseline cũng cho kết quả gần số liệu tham chiếu.
- **Cardio:** ECOD theo paper đạt 0.874, thấp hơn paper 0.897; ECOD PyOD đạt 0.928. Isolation Forest đạt 0.926, gần paper 0.923.
- **Ionosphere:** ECOD theo paper đạt 0.738, thấp hơn paper 0.831. ECOD PyOD đạt 0.780. LOF đạt 0.906, cao hơn giá trị paper 0.875.
- **Mammography:** Hai triển khai ECOD đạt 0.899 và 0.904, tương đối gần giá trị paper 0.894.
- **Satimage-2:** ECOD theo paper đạt 0.883, thấp hơn đáng kể so với paper 0.985; ECOD PyOD đạt 0.964. Isolation Forest đạt 0.994, gần paper 0.995.

Nhìn chung, mức độ phù hợp với số liệu paper khác nhau tùy dataset và cách triển khai. Đặc biệt, chênh lệch của ECOD trên Ionosphere và Satimage-2 cần được lưu ý khi diễn giải kết quả.

Hai triển khai ECOD cũng cho kết quả khác nhau trên Cardio, Ionosphere và Satimage-2. Điều này cho thấy cần phân biệt triển khai theo paper trong repository với ECOD nguyên bản của PyOD, thay vì mặc định hai phiên bản cho kết quả giống nhau.

Các chênh lệch trên chỉ mang tính mô tả. Không thể kết luận khác biệt có ý nghĩa thống kê chỉ dựa trên trung bình và độ lệch chuẩn.

## 4. Cấu hình, phiên bản, seed và lệnh chạy lại

### 4.1. Môi trường thực nghiệm

| Thành phần | Phiên bản |
|---|---|
| Python | 3.12.6 |
| NumPy | 2.5.4 |
| SciPy | 1.18.1 |
| scikit-learn | 1.9.1 |
| PyOD | 3.6.7 |

### 4.2. Cấu hình mô hình

| Mô hình | Cấu hình |
|---|---|
| ecod-paper | Tham số mặc định |
| ecod-pyod | Tham số mặc định |
| Isolation Forest | `n_estimators=100`, `max_samples="auto"` |
| LOF | `n_neighbors=20` |
| HBOS | `n_bins=10`, `alpha=0.1`, `tol=0.5`, `use_pyod=true` |

Backend HBOS thực tế được xác nhận là **PyOD** qua cột `backend` trong `trials.csv`.

### 4.3. Seed và tiền xử lý

- Test cố định sử dụng seed 2026 và không được chấm điểm trong thí nghiệm này.
- Các trial sử dụng seed từ 0 đến 9 cho phép chia phân tầng trong pool.
- Isolation Forest sử dụng `random_state` tương ứng với seed của trial.
- Tiền xử lý: median imputation, loại bỏ cột có phương sai bằng 0 và StandardScaler.
- Preprocessor chỉ được fit trên tập train của từng trial.
- Tỷ lệ train trong pool: 60%; phần còn lại dùng để đánh giá.

### 4.4. Thông tin mã nguồn

- Git commit nguồn: `e651deaa9d041e01d7760036e571696657ed4c19`.
- Trạng thái worktree khi chạy: dirty (`worktree_dirty=true`).
- Script `experiments/reproduce_table4.py` chưa được Git track tại thời điểm chạy.
- SHA-256 script:

`548847a6337bb7071ee242141ae0b765089b76f3f8c5b17a26c96e0c973e5baa`

Do đó, commit nguồn và hash script cần được lưu cùng nhau để nhận diện chính xác phiên bản đã chạy.

Lưu ý: sau lần chạy bàn giao, script chỉ được sửa để chỉ định `encoding="utf-8"` khi ghi các file văn bản (`trials.csv`, `comparison.md`, `run.json`); logic chạy thực nghiệm không thay đổi. Hash SHA-256 ở trên là của phiên bản script đã dùng để chạy 250 lượt, nên khác hash của phiên bản đã sửa.

### 4.5. Lệnh chạy lại

Từ thư mục repository, với môi trường Python đã cài các dependency:

```bash
export PYTHONPATH=src

python experiments/reproduce_table4.py \
  --data-dir ~/Documents/ecod-lab03-data \
  --trials 10 \
  --output ~/Documents/ecod-lab03-validation-evidence/repro-001
```

Trong đó:
- --data-dir: đường dẫn đến thư mục chứa dữ liệu đầu vào.
- --trials 10: chạy 10 lần chia dữ liệu cho mỗi cặp dataset–mô hình.
- --output: thư mục lưu kết quả thực nghiệm và raw score artifacts.
Thư mục output phải là thư mục mới, chưa tồn tại.

Artifact kết quả của lần chạy:

- `comparison.md`: bảng đối chiếu paper và kết quả nhóm.
- `run.json`: protocol, cấu hình, môi trường và thông tin Git.
- `trials.csv`: kết quả chi tiết từng trial.
- `scores/`: điểm anomaly, nhãn và chỉ số dòng của từng lượt chạy.

### 4.6. Quy ước chiều anomaly score

Toàn bộ mô hình sử dụng cùng quy ước: **điểm càng cao thì mẫu càng bất thường**. Với Isolation Forest và LOF, triển khai đảo dấu `score_samples()` của scikit-learn. Với HBOS, backend PyOD sử dụng trực tiếp `decision_function()`; bản NumPy tính điểm từ nghịch đảo mật độ. ECOD paper sử dụng công thức negative log-tail probability và lấy giá trị lớn nhất trong ba thành phần điểm. Vì vậy, các mô hình có thể được so sánh bằng ROC-AUC mà không cần đảo dấu thêm ở bước đánh giá.

## 5. Chênh lệch và giới hạn

Đây là đánh giá tương đương, không phải tái hiện chính xác Table IV.

### 5.1. Khác biệt về protocol

Paper sử dụng 40% test và báo cáo trung bình 10 lần chạy. Nhóm sử dụng pool gồm 80% dữ liệu, sau đó chia mỗi trial thành 60% train và 40% đánh giá. Tính trên toàn bộ dataset, tỷ lệ tương ứng xấp xỉ 48% train, 32% đánh giá và 20% test cố định không được chấm điểm.

Ngoài ra:

- Paper không mô tả đầy đủ cách chia dữ liệu trong phần thông tin đã đối chiếu.
- Nhóm sử dụng chia phân tầng với seed từ 0 đến 9.
- Paper không mô tả đầy đủ pipeline tiền xử lý trong phần thông tin đã đối chiếu.
- Nhóm sử dụng pipeline tiền xử lý chung của repository, fit trên train.
- Tham số mặc định được sử dụng trong thí nghiệm nhóm; chưa xác nhận được toàn bộ tham số gốc của paper.

Vì vậy, không nên xem chênh lệch giữa hai cột là sai số tái hiện trực tiếp.

### 5.2. Những chênh lệch cần lưu ý

Chênh lệch lớn nhất của ECOD theo paper xuất hiện trên Satimage-2 (0.883 so với 0.985) và Ionosphere (0.738 so với 0.831).

Trên Cardio, ECOD theo paper đạt 0.874 trong khi ECOD PyOD đạt 0.928. Trên Ionosphere, hai phiên bản lần lượt đạt 0.738 và 0.780.

Các khác biệt này có thể liên quan đến triển khai, tiền xử lý, cách chia dữ liệu hoặc tham số. Tuy nhiên, thí nghiệm hiện tại chưa cô lập từng yếu tố để xác định nguyên nhân cụ thể.

### 5.3. Giới hạn diễn giải

- Kết quả chỉ áp dụng cho năm dataset được chọn trong Table IV.
- Kết quả không phải phép kiểm định thống kê so với paper.
- Không sử dụng test cố định để tính điểm trong thí nghiệm này.
- Chưa thực hiện phân tích ablation để xác định ảnh hưởng riêng của từng bước tiền xử lý hoặc tham số.
- Các số liệu paper được dùng làm giá trị tham chiếu, không phải kết quả chạy lại từ mã nguồn gốc của tác giả.

Vì vậy, kết luận phù hợp là nhóm đã hoàn thành một đánh giá tương đương có thể chạy lại và đối chiếu với Table IV, không khẳng định tái hiện chính xác toàn bộ kết quả paper.

### 5.4. Giới hạn tái lập: LOF trên Breastw

Khi kiểm tra chéo, người review chạy lại toàn bộ 250 lượt trên Windows 11 (Python 3.12.6 và các phiên bản thư viện ở mục 4.1). Không có lỗi, checker tính lại ROC-AUC từ raw score khớp với CSV của lần chạy lại, và bảng trung bình ± độ lệch chuẩn ở mục 3.1 cũng khớp với CSV bàn giao. Riêng LOF trên Breastw có **9/10 trial cho ROC-AUC khác `trials.csv` bàn giao**, chênh lệch lớn nhất khoảng **0.00375** ROC-AUC. Một trial LOF/Breastw còn lại và 240 lượt chạy thuộc các cặp dataset–mô hình khác khớp với kết quả bàn giao. Ví dụ trial 1: bàn giao 0.4787817816, chạy lại trên Windows 0.4750320102. Mức chênh này nhỏ hơn độ lệch chuẩn giữa các trial của cặp này (0.048).

Những điểm đã được đối chiếu và xác nhận giống nhau giữa hai môi trường cho trial 1:

- nội dung 5 file mã nguồn trên đường chạy (cùng kết quả `git hash-object`);
- `row_indices`, `y_true`, `Xtrain` và `Xeval` (cùng SHA-256);
- cấu hình `LOFBaseline` (`n_neighbors=20`, `novelty=True`, các tham số khác là mặc định của scikit-learn).

Dù vậy, điểm anomaly thô của trial 1 vẫn khác nhau (|Δ| lớn nhất 0.04235875, 22 dòng đổi thứ hạng), và chạy LOF trên macOS với đúng `Xtrain`/`Xeval` lấy từ Windows vẫn cho AUC 0.4787817816, trong khi Windows cho 0.4750320102.

**Nguyên nhân sai khác chưa được xác định.** Hiện chưa có bằng chứng đây là lỗi thuật toán hay lỗi thiếu dependency. Đây được ghi nhận là một giới hạn tái lập của bản bàn giao và sẽ tiếp tục được theo dõi sau bàn giao. Khi dùng kết quả LOF trên Breastw, cần lưu ý sai lệch này giữa các môi trường chạy. Kết quả bàn giao (`trials.csv`, `scores/`) được giữ nguyên, không chạy lại 250 lượt.

## 6. Đoạn cho báo cáo IEEE

ECOD (Empirical Cumulative Distribution-based Outlier Detection) là phương pháp phát hiện bất thường dựa trên phân phối thực nghiệm của từng đặc trưng. Để đánh giá ECOD trong bối cảnh so sánh với các phương pháp phát hiện bất thường phổ biến, nhóm tích hợp ba mô hình đối chứng gồm Isolation Forest, Local Outlier Factor (LOF) và Histogram-based Outlier Score (HBOS). Isolation Forest phát hiện điểm bất thường thông qua quá trình cô lập ngẫu nhiên các quan sát; LOF đánh giá mức độ bất thường dựa trên mật độ lân cận tương đối; trong khi HBOS sử dụng histogram của từng đặc trưng để ước lượng mức độ bất thường.

Nhóm thực hiện đánh giá tương đương với Table IV của paper ECOD trên năm bộ dữ liệu Breastw, Cardio, Ionosphere, Mammography và Satimage-2, sử dụng ROC-AUC làm chỉ số đánh giá. Mỗi mô hình được chạy trên mười lần chia dữ liệu phân tầng. Để bảo đảm tập test cố định không bị sử dụng trong quá trình đánh giá này, nhóm chỉ chia lại phần dữ liệu ngoài test thành tập train và tập đánh giá. Tiền xử lý gồm điền giá trị thiếu bằng median, loại bỏ đặc trưng có phương sai bằng không và chuẩn hóa StandardScaler; các bước tiền xử lý được fit trên tập train của từng lần chạy.

Kết quả cho thấy mức độ phù hợp với số liệu trong paper thay đổi theo bộ dữ liệu. ECOD theo paper đạt kết quả gần giá trị tham chiếu trên Breastw và Mammography, nhưng có chênh lệch lớn hơn trên Ionosphere và Satimage-2. ECOD nguyên bản của PyOD cũng cho kết quả khác với triển khai theo paper trên một số bộ dữ liệu. Ba mô hình đối chứng cung cấp các mức hiệu năng khác nhau tùy đặc điểm dữ liệu. Do khác biệt về protocol chia dữ liệu và tiền xử lý, kết quả này được xem là đánh giá tương đương thay vì tái hiện chính xác thực nghiệm gốc. Các số liệu được báo cáo nhằm cung cấp đối chiếu thực nghiệm và không được diễn giải như kiểm định thống kê giữa kết quả nhóm và paper.

## 7. Kiểm chứng raw score artifacts

Sau khi hoàn thành 250 lượt thực nghiệm, các score và nhãn đánh giá được lưu thành 250 file `.npz`. Một bước kiểm chứng độc lập đã đọc trực tiếp các file này, tính lại ROC-AUC bằng `sklearn.metrics.roc_auc_score` và đối chiếu với `trials.csv`.

Có thể chạy lại bước kiểm chứng bằng lệnh:

```bash
python experiments/verify_reproduction_scores.py \
  ~/Documents/ecod-lab03-validation-evidence/repro-001
```

Kết quả kiểm chứng:

- Số lượt được kiểm tra: 250.
- Sai lệch ROC-AUC lớn nhất giữa kết quả tính lại từ raw score và `trials.csv`: `0.00e+00`.
- Số vấn đề phát hiện: 0.

Như vậy, cả 250 kết quả ROC-AUC trong `trials.csv` đều khớp với kết quả tính lại độc lập từ raw score artifacts.
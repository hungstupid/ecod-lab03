# Dữ liệu toàn tập

Đã tải và kiểm tra sáu artifact dưới đây. Thống kê là của **phiên bản thực sự
đọc**, không phải mọi bản gốc cùng tên. X và nhãn y luôn tách riêng.
`y=1` là ngoại lệ/hỏng, `y=0` là bình thường theo nhãn benchmark.

| Bộ | Dòng × đặc trưng X | y=1 | Tỷ lệ | Thiếu trong X | Cột hằng trong X | Nguồn đọc |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Breastw | 683 × 9 | 239 | 34.9927% | 0 | 0 | ADBench NPZ |
| Cardio | 1831 × 21 | 176 | 9.6122% | 0 | 0 | PyOD MAT |
| Mammography | 11183 × 6 | 260 | 2.3250% | 0 | 0 | ADBench NPZ |
| Satimage-2 | 5803 × 36 | 71 | 1.2235% | 0 | 0 | PyOD MAT |
| Ionosphere | 351 × 33 | 126 | 35.8974% | 0 | 0 | PyOD MAT |
| AI4I | 10000 × 5 | 339 | 3.3900% | 0 | 0 | UCI ZIP/CSV |

Đặc trưng và nhãn:

- Breastw: 9 thuộc tính tế bào của Wisconsin breast cancer; nhãn ngoại lệ
  tương ứng mẫu ác tính. Bản 683 dòng này đã được nguồn chuẩn bị; không phải
  bản UCI 699 dòng chưa xử lý.
- Cardio: 21 đại lượng cardiotocography; giữ nguyên nhãn nhị phân ngoại lệ
  của artifact, không tự gộp lại các lớp trong dữ liệu UCI gốc.
- Mammography: 6 thuộc tính số của benchmark mammography; giữ nguyên nhãn
  lớp hiếm. Không nhầm với bộ Mammographic Mass có kích thước khác.
- Satimage-2: 36 đặc trưng ảnh vệ tinh; giữ nguyên nhãn benchmark đã nhị phân
  hóa (lớp ngoại lệ Satimage-2), không dùng toàn bộ nhãn đa lớp Satimage gốc.
- Ionosphere: 33 đặc trưng tín hiệu radar trong artifact. Không nạp bản UCI
  34 cột rồi mặc định xem là cùng phiên bản.
- Với MAT/NPZ, cột X giữ nguyên thứ tự nguồn, tên nội bộ `feature_0`, …;
  artifact không cung cấp từ điển tên cột. Đọc `X` và `y` riêng, không nối y vào X.
- AI4I: đúng 5 cột `Air temperature [K]`, `Process temperature [K]`,
  `Rotational speed [rpm]`, `Torque [Nm]`, `Tool wear [min]` làm X;
  `Machine failure` làm y. Loại `UDI`/UID, `Product ID`, `Type`,
  `TWF`, `HDF`, `PWF`, `OSF`, `RNF` khỏi X bằng allowlist tên cột.
  Giữ nguyên nhãn mục tiêu, không suy lại nó từ các cờ nguyên nhân hỏng.

## Nguồn, giấy phép và phiên bản

- [ODDS](https://odds.cs.stonybrook.edu/) là nguồn benchmark được paper dẫn.
  Trang ODDS không truy cập được trong lần chuẩn bị này; dùng các bản mirror
  công khai dưới đây và ghi rõ định dạng, không khẳng định chúng giống từng
  byte với file mà tác giả paper đã chạy.
- [Dữ liệu PyOD, commit bd110115](https://github.com/yzhao062/pyod/tree/bd110115c680d29561dd7e05d8f4b7af4f3512f7/notebooks/data):
  `cardio.mat`, `satimage-2.mat`, `ionosphere.mat`.
- [Dữ liệu ADBench, commit 3dac8221](https://github.com/Minqi824/ADBench/tree/3dac8221081e190f157d78e93bfa8867f90d0965/adbench/datasets/Classical):
  `4_breastw.npz`, `23_mammography.npz`.
- [AI4I, UCI #601](https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset),
  DOI [10.24432/C5HS5C](https://doi.org/10.24432/C5HS5C), dữ liệu tổng hợp;
  giấy phép **CC BY 4.0** theo UCI. Cần giữ trích dẫn khi sử dụng.
- Chưa xác minh giấy phép dữ liệu riêng cho năm artifact mirror; không suy
  giấy phép dataset từ giấy phép code PyOD/ADBench. Kho chỉ chứa bộ đọc và
  nguồn tải, không phân phối lại dữ liệu.

URL tải và SHA-256 đầy đủ nằm trong
[`SOURCES`](../src/ecod_lab/data/datasets.py); sai hash thì dừng, không ghi đè.

## Extended30 và hai bộ bổ sung

[Manifest](../experiments/extended30-manifest.json) giữ cả SHA-256 archive, member và nội dung sau đọc. ODDS Shuttle giữ 10.000 dòng được chọn đều không hoàn lại từ 49.097 dòng bằng default_rng(2026), sắp lại theo chỉ số gốc. DAMI Shuttle giữ đủ 1.013 hàng. Benchmark dùng toàn bộ mỗi snapshot. Bốn khác biệt kích thước in trong bảng cần lưu ý là ODDS WBC, DAMI Ionosphere, KDDCup99 và Shuttle.

| Entry | Kích thước dùng | Bất thường | Kích thước in trong paper | Nguồn / member |
| --- | --- | --- | --- | --- |
| odds-arrhythmia | 452×274 | 66 | 452×274 | https://raw.githubusercontent.com/yzhao062/pyod/bd110115c680d29561dd7e05d8f4b7af4f3512f7/notebooks/data/arrhythmia.mat |
| odds-breastw | 683×9 | 239 | 683×9 | xem Main6 ở trên |
| odds-cardio | 1831×21 | 176 | 1831×21 | xem Main6 ở trên |
| odds-ionosphere | 351×33 | 126 | 351×33 | xem Main6 ở trên |
| odds-lympho | 148×18 | 6 | 148×18 | https://raw.githubusercontent.com/yzhao062/pyod/bd110115c680d29561dd7e05d8f4b7af4f3512f7/notebooks/data/lympho.mat |
| odds-mammography | 11183×6 | 260 | 11183×6 | xem Main6 ở trên |
| odds-optdigits | 5216×64 | 150 | 5216×64 | https://raw.githubusercontent.com/yzhao062/pyod/bd110115c680d29561dd7e05d8f4b7af4f3512f7/notebooks/data/optdigits.mat |
| odds-pima | 768×8 | 268 | 768×8 | https://raw.githubusercontent.com/yzhao062/pyod/bd110115c680d29561dd7e05d8f4b7af4f3512f7/notebooks/data/pima.mat |
| odds-satellite | 6435×36 | 2036 | 6435×36 | https://raw.githubusercontent.com/yzhao062/pyod/bd110115c680d29561dd7e05d8f4b7af4f3512f7/notebooks/data/satellite.mat |
| odds-satimage-2 | 5803×36 | 71 | 5803×36 | xem Main6 ở trên |
| odds-shuttle | 10000×9 | 715 | 10000×9 | https://raw.githubusercontent.com/yzhao062/pyod/bd110115c680d29561dd7e05d8f4b7af4f3512f7/notebooks/data/shuttle.mat |
| odds-speech | 3686×400 | 61 | 3686×400 | https://raw.githubusercontent.com/Minqi824/ADBench/3dac8221081e190f157d78e93bfa8867f90d0965/adbench/datasets/Classical/36_speech.npz |
| odds-wbc | 378×30 | 21 | 278×30 | https://raw.githubusercontent.com/yzhao062/pyod/bd110115c680d29561dd7e05d8f4b7af4f3512f7/notebooks/data/wbc.mat |
| odds-wine | 129×13 | 10 | 129×13 | https://raw.githubusercontent.com/Minqi824/ADBench/3dac8221081e190f157d78e93bfa8867f90d0965/adbench/datasets/Classical/45_wine.npz |
| dami-arrhythmia | 450×259 | 206 | 450×259 | semantic/Arrhythmia/Arrhythmia_withoutdupl_norm_46.arff |
| dami-cardiotocography | 2114×21 | 466 | 2114×21 | semantic/Cardiotocography/Cardiotocography_withoutdupl_norm_22.arff |
| dami-heartdisease | 270×13 | 120 | 270×13 | semantic/HeartDisease/HeartDisease_withoutdupl_norm_44.arff |
| dami-hepatitis | 80×19 | 13 | 80×19 | semantic/Hepatitis/Hepatitis_withoutdupl_norm_16.arff |
| dami-internetads | 1966×1555 | 368 | 1966×1555 | semantic/InternetAds/InternetAds_withoutdupl_norm_19.arff |
| dami-pima | 768×8 | 268 | 768×8 | semantic/Pima/Pima_withoutdupl_norm_35.arff |
| dami-spambase | 4207×57 | 1679 | 4207×57 | semantic/SpamBase/SpamBase_withoutdupl_norm_40.arff |
| dami-stamps | 340×9 | 31 | 340×9 | semantic/Stamps/Stamps_withoutdupl_norm_09.arff |
| dami-ionosphere | 351×32 | 126 | 768×8 | literature/Ionosphere/Ionosphere_withoutdupl_norm.arff |
| dami-kddcup99 | 48113×40 | 200 | 4207×57 | literature/KDDCup99/KDDCup99_withoutdupl_norm_idf.arff |
| dami-lymphography | 148×18 | 6 | 148×18 | literature/Lymphography/Lymphography_withoutdupl_norm_idf.arff |
| dami-shuttle | 1013×9 | 13 | 10000×41 | literature/Shuttle/Shuttle_withoutdupl_norm_v01.arff |
| dami-waveform | 3443×21 | 100 | 3443×21 | literature/Waveform/Waveform_withoutdupl_norm_v01.arff |
| dami-wbc | 223×9 | 10 | 223×9 | literature/WBC/WBC_withoutdupl_norm_v01.arff |
| dami-wdbc | 367×30 | 10 | 367×30 | literature/WDBC/WDBC_withoutdupl_norm_v01.arff |
| dami-wpbc | 198×33 | 47 | 198×33 | literature/WPBC/WPBC_withoutdupl_norm.arff |


ARFF đã qua chuẩn hóa và xử lý trùng ở nguồn. Loại ID và cột outlier, ánh xạ yes thành 1 và no thành 0. Tất cả đặc trưng sau khi đọc là số. Dùng cùng bước chuẩn hóa độ lệch chuẩn cho các phương pháp để hạn chế ảnh hưởng đơn vị đo lên khoảng cách và PCA. Không chuẩn hóa lại đầu vào trong hai nhánh. Tọa độ PCA được chia cho độ lệch chuẩn riêng sau chiếu.

[HTRU2 và PageBlocks](../experiments/additional.json) dùng UCI ZIP và ADBench NPZ đã ghim. Bản HTRU2 tách nhãn cột cuối. PageBlocks giữ X, y nhị phân của ADBench. [Kiểm kê thực tế](../artifacts/transductive/tables/groups.csv) ghi số cột còn lại, số hàng trùng dư, tỷ lệ nhãn, tỷ lệ ties và trường hợp mẫu số bằng 0. Giữ nguyên vector trùng vì chưa đủ căn cứ xem đó là cùng đối tượng.

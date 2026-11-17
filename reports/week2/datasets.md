# Benchmark mở rộng: nguồn và ánh xạ 30 mục

Danh sách Bảng I được khóa trước benchmark, seed 0–9. Manifest máy đọc được: [extended30-manifest.json](../../experiments/extended30-manifest.json). Manifest lưu URL cụ thể, raw/member/content SHA-256, số nhãn, kích thước nguồn và sau lấy mẫu. Các mục ODDS và DAMI trùng tên vẫn là hai entry/version, không coi là 30 nguồn độc lập. Không khẳng định byte-identical với dữ liệu tác giả.

| Entry | Kích thước dùng | Bất thường | Kích thước in trong paper | Nguồn / member |
| --- | --- | --- | --- | --- |
| odds-arrhythmia | 452×274 | 66 | 452×274 | https://raw.githubusercontent.com/yzhao062/pyod/bd110115c680d29561dd7e05d8f4b7af4f3512f7/notebooks/data/arrhythmia.mat |
| odds-breastw | 683×9 | 239 | 683×9 | week1 manifest (data/README.md) |
| odds-cardio | 1831×21 | 176 | 1831×21 | week1 manifest (data/README.md) |
| odds-ionosphere | 351×33 | 126 | 351×33 | week1 manifest (data/README.md) |
| odds-lympho | 148×18 | 6 | 148×18 | https://raw.githubusercontent.com/yzhao062/pyod/bd110115c680d29561dd7e05d8f4b7af4f3512f7/notebooks/data/lympho.mat |
| odds-mammography | 11183×6 | 260 | 11183×6 | week1 manifest (data/README.md) |
| odds-optdigits | 5216×64 | 150 | 5216×64 | https://raw.githubusercontent.com/yzhao062/pyod/bd110115c680d29561dd7e05d8f4b7af4f3512f7/notebooks/data/optdigits.mat |
| odds-pima | 768×8 | 268 | 768×8 | https://raw.githubusercontent.com/yzhao062/pyod/bd110115c680d29561dd7e05d8f4b7af4f3512f7/notebooks/data/pima.mat |
| odds-satellite | 6435×36 | 2036 | 6435×36 | https://raw.githubusercontent.com/yzhao062/pyod/bd110115c680d29561dd7e05d8f4b7af4f3512f7/notebooks/data/satellite.mat |
| odds-satimage-2 | 5803×36 | 71 | 5803×36 | week1 manifest (data/README.md) |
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

Các khác biệt được giữ nguyên và khai báo:

- ODDS WBC dùng 378×30, paper in 278×30.
- DAMI Ionosphere dùng 351×32, paper in 768×8; DAMI KDDCup99 dùng bản IDF 48113×40, paper in 4207×57; DAMI Shuttle dùng bản v01 1013×9, paper in 10000×41. Đây là các biến thể được chỉ rõ, chưa xác nhận tái hiện đúng file tác giả.
- ODDS Shuttle có nguồn 49097×9; lấy đúng 10000 dòng không hoàn lại bằng `default_rng(2026)`, sắp theo vị trí nguồn trước chia tập. Giữ original row IDs; không gọi là toàn bộ nguồn. DAMI Shuttle nhỏ dùng toàn bộ 1013 dòng, không áp cap ngầm.
- Các bản DAMI đã normalized/withoutdupl từ bên cung cấp. Phép biến đổi bên ngoài có trước dự án và không được xác nhận là train-only; chỉ preprocessing bổ sung của dự án fit trên train. Đây là giới hạn của phép so sánh và khả năng khái quát, không giấu thành tái hiện paper.
- ARFF bỏ ID và `outlier` khỏi X, `yes`→1, `no`→0. MAT/NPZ dùng X/y nguồn với 1 là bất thường. Mọi nguồn của 30 entry hiện có 0 ô thiếu; cột hằng được loại theo train từng fold và ghi lại trong artifacts.
- License của từng artifact chưa xác minh độc lập được ghi `not independently verified`; bàn giao URL và checksum, không phân phối lại các archive nguồn trong release. Kho nguồn/mirror không đồng nghĩa với license dữ liệu.
- Kết quả 30 entry là benchmark validation cố định train, tách khỏi bảng reproduction/tuần 1; các mismatch ngăn gọi đây là tái hiện chính xác Bảng I.

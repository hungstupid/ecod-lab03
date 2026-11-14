> Source: @hungstupid, PR #6, commit e651deaa9d041e01d7760036e571696657ed4c19. Snapshot for report integration; historical status statements belong to the source author.

# Dữ liệu — phần Hưng, issue #3

Đã tải và kiểm tra sáu artifact dưới đây. Thống kê là của **phiên bản thực sự
đọc**, không phải mọi bản gốc cùng tên. X và nhãn y luôn tách riêng;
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
  giấy phép dataset từ giấy phép code PyOD/ADBench. PR chỉ chứa bộ đọc và
  nguồn tải, không phân phối lại dữ liệu.

URL tải và SHA-256 đầy đủ nằm trong
[`SOURCES`](https://github.com/hungstupid/ecod-lab03/blob/e651deaa9d041e01d7760036e571696657ed4c19/src/ecod_lab/data/datasets.py); sai hash thì dừng, không ghi đè.
[Audit nhỏ](https://github.com/hungstupid/ecod-lab03/blob/e651deaa9d041e01d7760036e571696657ed4c19/docs/data-audit.json) ghi số đo thật, nguồn, phiên bản môi trường
và mô tả các lần chia; dữ liệu và vector chỉ số lưu cục bộ.

## Chất lượng nguồn kiểm tra bổ sung ngày 14/11/2026

| Bộ | Hàng dư do vector X trùng | Vector X có cả hai nhãn |
| --- | ---: | ---: |
| Breastw | 234 | 0 |
| Cardio | 9 | 0 |
| Mammography | 3335 | 1 |
| Satimage-2 | 2 | 0 |
| Ionosphere | 1 | 0 |
| AI4I | 0 | 0 |

Số hàng dư = số hàng đầy đủ đặc trưng trừ số vector X phân biệt; đây là
kiểm kê, không phải bước loại mẫu. Không có giá trị thiếu trong sáu bản này.
Trùng vector có thể do độ phân giải đặc trưng hoặc lặp nguồn; chưa có căn cứ
coi chúng là cùng đối tượng. Một nhóm Mammography có nhãn mâu thuẫn nên cùng
X không thể luôn cho dự đoán đúng cả hai nhãn. Giữ nguyên dữ liệu/nhãn và
protocol đã thống nhất; chia theo hàng chưa loại mọi phụ thuộc giữa các mẫu.
Nguồn số và kiểm tra loader/splits/output ở [validation-check.json](https://github.com/hungstupid/ecod-lab03/blob/e651deaa9d041e01d7760036e571696657ed4c19/docs/validation-check.json).

## Bộ mới so với paper

Đối chiếu **Bảng I, 30 datasets** của
[ECOD arXiv:2201.00382v3](https://arxiv.org/html/2201.00382v3#S4.T1):
Breastw, Cardio, Mammography, Satimage-2 và Ionosphere nằm trong bảng;
**AI4I 2020 Predictive Maintenance Dataset không có trong danh sách đó**.
Do đó AI4I đáp ứng điều kiện ít nhất một bộ khác danh sách thực nghiệm của
paper. Đây là mở rộng lựa chọn dữ liệu, không phải cải tiến thuật toán.

## Tải và lưu chỉ số dòng

Xem [cài/chạy](https://github.com/hungstupid/ecod-lab03/blob/e651deaa9d041e01d7760036e571696657ed4c19/experiments/README.md). Lệnh chuẩn bị:

```bash
PYTHONPATH=src python3 -m ecod_lab.data.prepare --download
```

Đầu ra cục bộ, đã bị `.gitignore` loại khỏi Git:

- `data/raw/`: artifact gốc đúng SHA-256.
- `data/metadata/<dataset>.json`: chất lượng X, nhãn, nguồn và phiên bản.
- `data/splits/<dataset>/seed_0.npz` … `seed_4.npz`: mảng `train`,
  `validation`, `test`, là chỉ số **0-based theo thứ tự hàng trong artifact**.
- `data/splits/<dataset>/manifest.json`: nguồn/hash từng file chia, seed,
  kích thước và số nhãn ở mỗi tập. File chia khác đã có sẽ bị từ chối ghi đè.

Test 20% cố định, stratified, seed 2026. Mỗi seed 0–4 chia phần 80% còn lại
thành train/validation 3:1, stratified. Kiểm tra hợp đủ hàng và không giao
chỉ số; năm lần chia **không phải năm bộ test độc lập**. Làm tròn theo
`train_test_split`, nên tỷ lệ xấp xỉ 60/20/20.

Hash byte của NPZ bảo vệ toàn vẹn file, nhưng có thể đổi do header ZIP.
Runner còn ghi `split_content_sha256` từ tên tập, độ dài và vector int64
little-endian, giữ nguyên thứ tự hàng. Dùng hash này để đối chiếu nội dung
qua cách đóng gói khác nhau; không thay thuật toán chia hoặc ghi đè manifest.

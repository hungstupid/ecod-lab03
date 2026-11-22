# Đối chứng bổ sung cho báo cáo tuần 2

Kế hoạch tuần 2 yêu cầu đối chiếu ECOD gốc, tỷ lệ cũ và hiệu chỉnh nền.
Hai bộ chính thức tiếp tục dùng ma trận và lock đã nghiệm thu. Bảng bổ sung
dùng tỷ lệ cũ A-only từ lần validation v2 lịch sử, cùng đối chứng trọng số
0,5 trên Main6. Hiện chưa có điểm held-out từ issue #12.

## Phép so sánh

`ECODRatio` dùng trọng số trái
`(mean_left_A + epsilon) / (mean_left_A + mean_right_A + 2*epsilon)`.
`ECODBackground` chia trung bình từng đuôi ở nhóm A cho trung bình tương
ứng ở nhóm N trước khi chuẩn hóa hai trọng số. Hai bản dùng cùng làm trơn
đuôi, tham chiếu train cố định, cách tạo A/N, xử lý nhóm nhỏ và cách cộng
điểm. So sánh cặp này đo tác dụng của bước chuẩn hóa theo N trong cùng
pipeline. So với `ECODPaper`, chênh lệch còn bao gồm thay đổi làm trơn và
tổng hợp điểm. So với trọng số 0,5, chênh lệch phản ánh việc học trọng số.
Nguồn code A-only và trọng số 0,5 được ghim theo revision lịch sử
[`fa3afd4`](https://github.com/hungstupid/ecod-lab03/blob/fa3afd44e80da8653782239bd52c6482fb044a6a/src/ecod_lab/models/ecod_ratio.py).

| Bộ validation | Đối chứng | Chênh lệch macro AP | AP tăng/hòa/giảm | Chênh lệch macro ROC-AUC | AUC tăng/hòa/giảm |
|---|---|---:|---:|---:|---:|
| Main6 | ECODPaper | +0.1524 | 6/0/0 | +0.0325 | 5/0/1 |
| Main6 | A-only | −0.0025 | 2/0/4 | −0.0059 | 1/0/5 |
| Main6 | Trọng số 0,5 | +0.0252 | 4/0/2 | −0.0118 | 2/0/4 |
| Extended30 | ECODPaper | +0.0643 | 22/1/7 | +0.0362 | 20/1/9 |
| Extended30 | A-only | +0.0012 | 14/3/13 | −0.0010 | 16/4/10 |

Mỗi chênh lệch lấy ECODBackground trừ đối chứng. AP macro giảm nhẹ trên
Main6 so với A-only và tăng nhẹ trên Extended30. ROC-AUC macro giảm nhẹ
trên cả hai bộ. So với A-only, Satimage-2 tăng AP 0,0081, Mammography giảm
AP 0,0115 và Ionosphere giảm AUC 0,0219 trong Main6. Các chênh lệch mô tả
hiệu quả trên tập validation, với ngưỡng hòa tuyệt đối `1e-12`. Chưa có phép
kiểm định ý nghĩa thống kê. Đọc [CSV tổng hợp từng entry](control-comparison.csv)
và [delta từng entry](control-deltas.json). CSV giữ mean và sample SD trên
mỗi entry, kèm timing gốc và cột nguồn gói. Timing có thể khác giữa hai lần
chạy, nên phần trên chỉ so AP và ROC-AUC.

## Bằng chứng và lệnh tái tạo

Đã tải và kiểm SHA-256 năm asset của [bản chính thức](artifacts.md) và hai
archive raw của [bản lịch sử v2](https://github.com/hungstupid/ecod-lab03/releases/tag/untagged-923e0ffff5734bb41e24).
Đối chiếu source, indices và row IDs của **330 split**, preprocessing, nhãn và
ma trận validation sau transform. Tính lại AP/AUC từ raw scores, kiểm timing,
mean và sample SD của **750 lượt chính thức và 1.110 lượt lịch sử**. Cả **660
vector ECODPaper/ECODBackground** trùng chính xác giữa hai bản. Nhóm A/N và
các thống kê trước khi tính trọng số trùng giữa ECODBackground và các
đối chứng cùng fold. [Proof và hash](control-verification.json).

Từ thư mục gốc, chạy với môi trường có NumPy và scikit-learn. Đặt năm asset
chính thức trong `results/week2-review/assets/official/`, và
`week2-main6-v2.tar.gz`, `week2-extended30-v2.tar.gz` trong
`results/week2-review/assets/historical/`. Kiểm checksum khi tải, rồi giải
nén bốn gói raw vào hai thư mục tương ứng dưới `results/week2-review/unpacked/`,
giữ thư mục gốc bên trong mỗi gói.

```bash
PYTHONPATH=src python reports/week2/compare_controls.py \
  --assets results/week2-review/assets \
  --unpacked results/week2-review/unpacked \
  --output reports/week2 \
  --tex reports/ieee/week2-controls.tex
```

Script đối chiếu đúng checksum và code fingerprint của lock hiện hành,
đọc các file validation và không refit. Final test theo dõi riêng tại
[issue #12](https://github.com/hungstupid/ecod-lab03/issues/12). Ở thời điểm
rà soát, lock còn chờ xác nhận của bốn tài khoản. Báo cáo bổ sung sẽ dùng
bảng test riêng khi nhóm có artifacts hợp lệ của chính lock đó.

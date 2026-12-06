# Đánh giá tương đương Bảng 4 — bàn giao Khang Hy, PR #9

Đồng bộ ngày 16/11/2026 với [PR #9](https://github.com/hungstupid/ecod-lab03/pull/9),
commit cuối được Khiêm approve `018abb4e879b5360bb66e20007e327a4ff15191f`.
[Bản nguồn của Hy](../docs/reproduction-table4.md),
[250 dòng trials.csv](../artifacts/reproduction-table4/trials.csv) và
[checksum bàn giao](../artifacts/reproduction-table4/SHA256SUMS) giữ nguyên byte
theo revision đó. Trạng thái trong bản nguồn phản ánh lúc tác giả viết.

## Đã kiểm điều gì, còn giới hạn gì?

Phúc đã kiểm SHA-256 CSV là
`7598532459e2a3d073c800beb407ff376208581d933e0463c4046d4b4c81648a`,
khớp `SHA256SUMS`. Importer kiểm đủ 25 cặp dataset–model × trial 0–9,
250 trạng thái `ok`, không trùng/thiếu trial, metric hữu hạn, số mẫu nhất quán
giữa các model cùng split. Tính lại mean, sample SD (`ddof=1`) và delta so paper
từ các AUC lưu trong CSV: **cả 25 nhóm khớp bảng Hy ở precision ba chữ số**.
Không chọn lượt tốt nhất hoặc gõ lại số thủ công.

[`reported-comparison.csv`](reproduction-table4/reported-comparison.csv) giữ
cả giá trị tác giả làm tròn và các cột `csv_mean`, `csv_sample_sd`, `csv_delta`
chưa làm tròn. LaTeX sinh từ các cột CSV, chỉ làm tròn khi hiển thị.
[Provenance](reproduction-table4/provenance.json) ghi revision, hash của nguồn/CSV,
`table_verified_from_csv_by_phuc=true` và `raw_trials_verified_by_phuc=false`.

**Kiểm bảng tổng hợp từ trial CSV khác với tính lại ROC-AUC từ raw scores.**
CSV chứa kết quả từng trial, không chứa các vector điểm/nhãn/row IDs để tính lại
AUC. Phúc chưa nhận 250 raw score artifacts nên chưa tự thực hiện bước đó.
Mục 7 nguồn Hy báo cáo đã kiểm 250 NPZ, AUC delta tối đa bằng 0, không có vấn đề;
review Khiêm cũng xác nhận checker trên bộ chạy lại của mình. Đây là bằng chứng
do các thành viên báo cáo, được giữ riêng khỏi kiểm tra CSV của Phúc.
CSV có thời gian fit/score nhưng báo cáo so paper chỉ dùng ROC-AUC; không suy
ra AP hoặc gộp runtime với thí nghiệm validation khác môi trường/backend.

Audit ngày 03/12/2026 chạy lại với PyOD 3.6.7 ở hai revision `91dce1b` và `1b81a41`. Từng lượt tạo 250 raw score files mới. Tính lại ROC-AUC của cả hai lượt và đối chiếu đủ 250 AUC bàn giao trong dung sai `1e-12`. Các nguồn đã rà gồm Git, PR #9, draft release và thư mục bàn giao local. Chưa tìm được bộ raw scores của lần chạy ban đầu. [Kết quả kiểm độc lập](audit/score-audit.json) · [Lệnh replay](../docs/reproducibility.md#đánh-giá-tương-đương-bảng-iv).

## Giới hạn tái lập LOF/Breastw

Theo mục 5.4 nguồn PR #9 và review Khiêm, khi chạy giữa hai môi trường có
**9/10 trial LOF/Breastw khác ROC-AUC**, chênh lệch tuyệt đối tối đa khoảng
**0.00375**. Các hash mã nguồn, dữ liệu, row indices, nhãn và cấu hình được
hai bên đối chiếu nhưng chưa xác định nguyên nhân chênh raw scores.
Theo [review Hưng ở PR #8](https://github.com/hungstupid/ecod-lab03/pull/8),
chạy lại validation khớp AP/AUC **115/120 lượt**; **5 lượt khác đều LOF/Breastw**.
Đây là kiểm tra giữa môi trường do reviewer báo cáo, khác với đối chiếu cùng
môi trường của Phúc trước đó (120 vector khớp với lần tích hợp trước).

Nguyên nhân chưa xác định. Không quy thành lỗi thuật toán, thiếu dependency
hay khẳng định bảng bàn giao sai. Giữ nguyên CSV và bảng gốc, ghi rõ giới hạn
khi diễn giải LOF/Breastw. Không chạy lại hoặc thay chọn lọc các lượt benchmark
đã được kiểm đạt trong cập nhật này.

## Tách khỏi 120 lượt validation chính

| Thiết lập | Validation fixed-train chính | Đánh giá tương đương PR #9 |
|---|---|---|
| Dataset | 6, có AI4I | 5 benchmark, không AI4I |
| Phương pháp | 4 | 5, thêm ECOD PyOD |
| Số lần chia | 5, seed 0–4 | 10, seed 0–9 |
| Tỷ lệ toàn dữ liệu | Khoảng 60% train / 20% val / 20% test khóa | Khoảng 48% train / 32% eval / 20% test khóa |
| HBOS | NumPy | PyOD theo tác giả xác nhận |
| Metric trong bảng | AP, ROC-AUC, fit/score runtime | ROC-AUC mean và sample SD |
| Kiểm tra của Phúc | Tính lại metric từ raw scores/metadata | Kiểm checksum, tính lại bảng từ AUC trong trial CSV; chưa kiểm raw-score AUC |

ECODPaper giữ tham chiếu train; ECOD PyOD có cách tổng hợp/tham chiếu khác,
không gộp hai model. Hai dòng dùng chung một giá trị ECOD tham chiếu của paper,
không phải hai kết quả ECOD paper khác nhau. Paper dùng 60% train/40% test,
10 trials; nhóm khóa final test 20% rồi chia 60/40 trong pool 80%, nên chỉ
gọi là đánh giá tương đương. `test_scored=false` là metadata cấu hình, không
tự nó chứng minh độc lập việc không chấm test.

## Đối chiếu với IEEE

ECODPaper gần tham chiếu trên Breastw (0.988 so 0.994), Mammography (0.899 so
0.894), thấp hơn trên Ionosphere (0.738 so 0.831), Satimage-2 (0.883 so 0.985).
ECOD PyOD có AUC 0.780 và 0.964 trên hai bộ sau; trên Cardio hai implementation
lần lượt 0.874 và 0.928. Không cô lập được tác động của split, preprocessing,
backend, thư viện hay công thức, nên không kết luận nguyên nhân hoặc ý nghĩa
thống kê từ SD. Không nhận chênh lệch giữa hai protocol là hiệu quả cải tiến.

Phần III và VII của [IEEE report tuần 2](ieee/main.pdf) tóm tắt thí nghiệm
gốc và phân tích giới hạn của đối chiếu tương đương. Bảng ở đây dựng lại
từ 250 trial đã lưu. Đối chiếu raw ở trên áp dụng cho hai lượt replay.
Tuần 2 có quy trình kiểm raw scores riêng cho validation và held-out.
[Validation](week2/artifacts.md) · [Held-out](week2/heldout-artifacts.md).

## Tạo lại bảng mà không chạy benchmark

```bash
PYTHONPATH=src python -m ecod_lab.evaluation.reproduction_handoff \
  --source docs/reproduction-table4.md \
  --trials artifacts/reproduction-table4/trials.csv \
  --checksum artifacts/reproduction-table4/SHA256SUMS \
  --revision 018abb4e879b5360bb66e20007e327a4ff15191f \
  --output results/reproduction-csv-check
```

Dùng output directory trống. Lệnh chỉ đọc snapshot bàn giao và tạo bảng/proof;
không fit model hoặc chạm vào final test.

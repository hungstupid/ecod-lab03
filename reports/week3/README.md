# Tuần 3 · Bàn giao Issue #21 của Phúc

[IEEE PDF](../ieee/main.pdf) · [Bản rà video trong lịch sử](../../docs/history.md#báo-cáo-và-bản-rà).

## Kết quả validation

| Suite | Đã tính lại | Macro AP Background → PCA | Macro AUC Background → PCA | ΔAP | Entry AP tăng/hòa/giảm |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main6 | 180/180 | 0,597003 → 0,655516 | 0,880451 → 0,918799 | +0,058513 | 5/0/1 |
| Extended30 | 900/900 | 0,573747 → 0,563154 | 0,820820 → 0,824689 | −0,010593 | 11/1/18 |

- **Main6** có sáu phương pháp và năm seed. Main6 đã tham gia phát triển
  pilot. Mức tăng AP lớn nhất thuộc Ionosphere (+0,1850), Satimage-2
  (+0,1175) và AI4I (+0,0665). Mammography giảm 0,0310 qua cả năm seed.
  [Bảng từng bộ, mean và sample SD](main6-by-entry.csv) ·
  [ΔAP/ΔAUC từng split](main6-paired.csv).
- **Extended30** có ba phương pháp và mười seed. AP macro giảm nhẹ trong
  khi ROC-AUC macro tăng 0,003869. Theo 300 cặp entry–seed, AP tăng/hòa/giảm
  107/27/166. Tính hòa khi trị tuyệt đối ΔAP ≤ 1e-12.
  [Bảng từng entry, mean và sample SD](extended30-by-entry.csv) ·
  [ΔAP/ΔAUC từng split](extended30-paired.csv).
- **Hai ca seed 0 từ raw scores** gồm AI4I dòng dương 1123 lên hạng
  145 → 50 và Mammography dòng dương 2229 xuống 38 → 68. Hạng theo nhánh
  PCA riêng lần lượt 40 và 138. Ties dùng hạng trung bình.
  [Row ID, điểm hai nhánh, hạng và đường dẫn raw](rank-cases.csv).

Cả hai suite là validation. Held-out của mô hình tuần 2 dùng tập riêng
và có bảng riêng trong IEEE. Timing đối chứng từ lượt tuần 2, vì vậy báo
cáo tuần 3 tập trung vào AP và AUC. Macro lấy trung bình đều các mean
theo entry. Sample SD đo biến động qua seed trên các split chồng lấn.

## Nguồn và cách kiểm lại

- Khiêm bàn giao phương pháp, mô hình, ca batch và ví dụ tính tay.
  Bản PCA phục hồi ở `f0cb6f2`. [Issue #18](https://github.com/hungstupid/ecod-lab03/issues/18) ·
  [PR khôi phục #24](https://github.com/hungstupid/ecod-lab03/pull/24).
- Hy bàn giao related work và hai mô phỏng. Replay cục bộ 10 seed mỗi
  kịch bản trên mã của Hy và bản PCA phục hồi. Với hoán vị một cột trong
  nhóm bất thường, mean AP Background → PCA là 0,10854 → 0,23731.
  Với dịch một cột 5 đơn vị, mean AP là 0,63646 → 0,93346.
  [CSV replay](hy-simulation-replay.csv) · [PR #23](https://github.com/hungstupid/ecod-lab03/pull/23).
- Hưng bàn giao raw validation tại runner `e494c86`, mã nguồn bàn giao
  `7a1ff16`. Bốn file release tải được qua GitHub Credential Manager và
  khớp SHA-256. Có 330 PCA mới và 750 đối chứng dùng lại lock validation
  tuần 2. [PR #25](https://github.com/hungstupid/ecod-lab03/pull/25) ·
  [Release](https://github.com/hungstupid/ecod-lab03/releases/tag/untagged-71c26c9957bae6735a2e) ·
  [Checksum đã đối chiếu](source-SHA256SUMS).

Phúc tính lại AP/AUC của 1.080 lượt và đối chiếu bảng nguồn với dung sai
tuyệt đối 1e-12. Script kiểm hash theo lượt, cùng row ID, nhãn, tiền xử lý,
điểm gốc, công thức ghép và train row IDs trong 330 PCA state. Lượt này
kiểm chứng từ artifacts. Hưng đã chạy verifier từ nguồn dữ liệu và môi
trường khóa trên macOS.
[Provenance](provenance.json) · [Verifier của Hưng](https://github.com/hungstupid/ecod-lab03/blob/7a1ff16c09ba3c0bfa68c3fde8b69e0dede0585b/docs/week3-handoff.md).

Giải nén hai gói đã đối chiếu SHA-256 vào `results/`, sau đó ghi
bảng kiểm và LaTeX lịch sử vào hai thư mục mới.

```bash
PYTHONPATH=src python reports/week3/build_results.py \
  --main6 results/week3-pca-fixed-main6 \
  --extended30 results/week3-pca-fixed-extended30 \
  --output results/week3-review-csv \
  --latex results/week3-review-tex
```

[Sinh bảng, hình và build IEEE hiện hành](../ieee/README.md).

## Pilot tuần 3

[Script gốc](pilot.py) · [CSV theo bộ](pilot/per-dataset.csv) ·
[CSV theo split](pilot/per-split.csv) · [Evidence](pilot/evidence.json).
Đây là gói thăm dò Main6 trên Windows có A-only, fixed-weight và phép xoay
ngẫu nhiên. Dùng benchmark Issue #20 cho bảng IEEE. Cả 30 split pilot
cùng row ID và nhãn với gói mới. AP/AUC của Background và PCA khớp trong
1e-12. Chênh lệch tối đa của điểm ghép là 2,22 × 10⁻¹⁶.

Để chạy lại pilot, chuẩn bị dữ liệu và split Main6 cùng hai gói Main6
validation tuần 2 (chính thức và lịch sử v2). Truyền thư mục giải nén
bằng `--official` và `--historical`. Dùng `--output results/week3-pilot-replay`
để ghi CSV và raw score replay. Truyền `--pilot-scores results/week3-pilot-replay/scores`
cho script sinh bảng để tái tạo phần so với pilot trong provenance.

## Mốc tuần 4

Trong bàn giao tuần 3, Phúc đề xuất dùng HTRU2 và PageBlocks, split cố định gần 80/20, seed
2026, cấu hình PCA 50/50 và mốc ECODBackground. AP là chỉ số chính.
Đề xuất đưa PCA vào kết quả chính nếu ΔAP dương trên cả hai bộ và trung
bình đều đạt ≥ 0,01. Các trường hợp còn lại trình bày PCA như khảo sát
có điều kiện. Pilot của Phúc dùng Main6 và dữ liệu mô phỏng. Nhóm
xác nhận lịch sử sử dụng ngoài repo trước khi chấm hai bộ. Chạy lại
khối kiểm dữ liệu/split của Hưng cho thấy HTRU2 có 14.318/3.580 dòng
train/đánh giá và PageBlocks có 4.314/1.079. Checksum snapshot, nhãn, tỷ lệ
chia và split đều khớp protocol. [Protocol tại `7a1ff16`](https://github.com/hungstupid/ecod-lab03/blob/7a1ff16c09ba3c0bfa68c3fde8b69e0dede0585b/docs/week4-pca-protocol.md) ·
[Kết quả xác nhận tuần 4](../week4/README.md).

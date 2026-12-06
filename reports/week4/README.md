# Bàn giao tuần 4 · Kiểm chứng ECODBackgroundPCA

Lượt đánh giá ngày 03/12/2026 đo phần đóng góp của PCA 50/50 so với ECODBackground trên hai snapshot ngoài Main6/Extended30. Dùng cùng split stratified khoảng 80/20, seed 2026 cho mọi mô hình. Preprocessing, PCA full SVD, ECDF và trọng số hai đuôi fit từ train. Nhãn dùng để chia và tính metric. ECODPaper fixed-train và PCA-only là hai đối chiếu phụ ghi trước khi chấm tại `511733d`. Lịch sử ngoài repository trước ngày chấm cần thành viên xác nhận. [Protocol gốc](../../docs/week4-pca-protocol.md) · [Đối chiếu ghi trước](../../docs/audit-protocols.md).

| Dataset | Train (dương) | Eval (dương) | AP Paper | AP Background | AP PCA 50/50 | AP PCA-only | ΔAP PCA − Background |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| HTRU2 | 14.318 (1.311) | 3.580 (328) | 0,663148 | 0,746575 | 0,570780 | 0,333380 | −0,175795 |
| PageBlocks | 4.314 (408) | 1.079 (102) | 0,292550 | 0,463881 | 0,444487 | 0,414872 | −0,019394 |

| Dataset | ROC-AUC Paper | ROC-AUC Background | ROC-AUC PCA 50/50 | ROC-AUC PCA-only | ΔROC-AUC PCA − Background |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTRU2 | 0,929371 | 0,948849 | 0,926073 | 0,861125 | −0,022777 |
| PageBlocks | 0,822666 | 0,908875 | 0,906416 | 0,892869 | −0,002459 |

**PCA 50/50 không đạt tiêu chí định trước.** Tiêu chí yêu cầu ΔAP dương ở cả hai bộ và trung bình đều ít nhất +0,01. Hai ΔAP đều âm, trung bình −0,097595. ECODBackground vẫn là cải tiến chính. PCA là khảo sát bổ sung cho thấy nhánh chiếu có thể làm giảm chất lượng xếp hạng khi ghép 50/50. Có một split trên mỗi bộ và kết quả mang tính mô tả. PageBlocks thiếu ID tài liệu, nên train và evaluation có thể chứa khối từ cùng tài liệu.

| Dataset | ΔAP Background − Paper | ΔROC-AUC Background − Paper | ΔAP PCA − Paper | ΔROC-AUC PCA − Paper |
| --- | ---: | ---: | ---: | ---: |
| HTRU2 | +0,083427 | +0,019479 | −0,092368 | −0,003298 |
| PageBlocks | +0,171331 | +0,086208 | +0,151937 | +0,083750 |

## Ca đổi hạng

Hạng 1 là điểm cao nhất. Giữ nguyên nhãn UCI/ADBench của các hàng được chọn và dùng hạng trung bình khi hòa. Các ca dưới đây mô tả cách điểm PCA làm thay đổi thứ hạng sau khi ghép.

So với Background, điểm ghép làm 278/328 mẫu dương HTRU2 tụt hạng, 49 tăng và 1 giữ nguyên. Trung vị tụt 66 hạng. PageBlocks có 53/102 tụt, 47 tăng và 2 giữ nguyên, trung vị tụt 1 hạng. Số mẫu dương PageBlocks trong 100 hạng đầu tăng từ 43 lên 45, trong khi giảm trong 20 hạng đầu. AP phản ánh thay đổi precision ở mọi mốc recall. Hạng tại biên top-k dùng phần đều của nhóm đồng điểm nếu có. [Phép tính từ raw](../../experiments/audit_scores.py).

- **HTRU2, dòng 2074, nhãn pulsar.** Background xếp 92, PCA-only xếp 558 và ghép xếp 212. Điểm gốc chia theo số chiều là 2,3849, điểm PCA chia theo số trục là 1,2262. Điểm ghép là 1,8056. Trong 100 hạng đầu, Background thu được 92 pulsar, điểm ghép thu được 67. Nhánh PCA làm suy giảm tín hiệu tập trung ở đầu bảng.
- **PageBlocks, dòng 4369, nhãn non-text.** Background xếp 217, PCA-only xếp 21 và ghép xếp 89. Điểm gốc chia theo số chiều là 1,1627, điểm PCA chia theo số trục là 2,0158. Điểm ghép là 1,5892. Dòng 4925 rơi từ hạng 32 xuống 94 khi điểm PCA-only xếp hạng 133. Trong 20 hạng đầu, Background có 13 dương và điểm ghép có 10. AP tính trên toàn bộ thứ hạng.

## Nguồn và kiểm chứng

- HTRU2 UCI giữ 17.898 vector phân biệt và 8 đặc trưng, nhãn `1` là pulsar. PageBlocks ADBench giữ 5.393 vector phân biệt và 10 đặc trưng, nhãn `1` là non-text. Đối chiếu bản PageBlocks UCI 5.473 dòng cho thấy tất cả vector ADBench xuất hiện trong UCI. Có 10 nhóm vector với nhãn nhị phân mâu thuẫn trong bản UCI. Nhãn của ADBench đều thuộc tập nhãn tương ứng của vector gốc. [HTRU2 UCI](https://archive.ics.uci.edu/dataset/372/htru2) · [PageBlocks UCI](https://archive.ics.uci.edu/dataset/78/page+blocks+classification) · [Snapshot và split hashes](../../experiments/week4-pca-plan.json).
- Đối chiếu HTRU2 với hai entry 8 cột ODDS Pima và DAMI Pima cho 0 vector trùng. Main6/Extended30 không có entry 10 cột. Cả hai dataset dùng stratified 80/20 seed 2026, giữ thứ tự row ID. Các cột hằng, nhãn, SHA-256, vector trùng và chỉ số split được kiểm trước khi fit.
- Lượt chạy dùng Python 3.14.0, macOS 14.6.1 arm64, NumPy 2.3.5, SciPy 1.18.1 và scikit-learn 1.9.1. Hai nhánh đều fit train, PCA dùng full SVD. Hạng giữ lại 8 và 10. Một lượt fit Background/PCA mất 0,038/0,151 s trên HTRU2 và 0,011/0,042 s trên PageBlocks. Đây là thời gian của một lượt đo. [Trạng thái, phiên bản và timing](provenance.json).

Điểm thô của Paper, Background và PCA 50/50, cùng điểm PCA-only đã chia theo hạng, có trong [HTRU2 CSV](htru2-scores.csv) và [PageBlocks CSV](page-blocks-scores.csv). Dùng `row_id` để tra điểm và nhãn. Train IDs là phần bù theo thứ tự tăng dần của evaluation IDs. [Bảng metric](summary.csv) · [SHA256SUMS](SHA256SUMS) · [Lệnh chạy lại và kiểm độc lập](../../docs/reproducibility.md#tuần-4-và-audit-bổ-sung).

Plan và bản PCA được khóa tại `7a1ff16` và `f0cb6f2`. Runner nguồn gốc ở
`511733d`, artifact công bố tại `5f8d729`. Provenance lịch sử ghim hash từng
file nguồn. Replay hiện hành ghi commit, trạng thái checkout và danh sách
hash đã đổi. Cả hai replay cho hai CSV điểm và `summary.csv` khớp từng byte
với bản công bố trong môi trường khóa. [Provenance gốc](provenance.json).

Sau khi cài `requirements-week2.lock` trong Python 3.14.0, chạy từ checkout
audit. Các output dùng tên mới trong `results/`. Tạo worktree `511733d`
theo hướng dẫn tái lập để chạy chế độ nguồn gốc.

```bash
export PYTHONPATH=src
python -m experiments.week4_pca --current-source --download --output results/week4-replay
(cd reports/week4 && shasum -a 256 -c SHA256SUMS)
python -m experiments.audit_scores --output results/week4-verified
python -m experiments.audit_scores --week4 results/week4-replay --week4-replay \
  --output results/week4-replay-verified
```

## Việc bàn giao

- **Phúc** cập nhật IEEE với bốn đối chiếu, hai bảng metric, Δ so với Background, tiêu chí âm và ca đổi hạng. Ghi rõ một split mỗi bộ, giới hạn ID tài liệu, và giữ riêng kết quả validation tuần 3 với held-out tuần 2.
- **Khang Hy** kiểm độc lập snapshot SHA-256, row IDs và nhãn, fit chỉ trên train, hạng PCA, fusion, metric theo nhóm đồng điểm và provenance của hai replay.
- **Khiêm** đối chiếu công thức chuẩn hóa và triển khai với phần phương pháp nếu review phát sinh thay đổi ảnh hưởng mô hình.

# Tuần 4 · Xác nhận ECODBackgroundPCA

Lượt đánh giá ngày 03/12/2026 dùng HTRU2 và PageBlocks theo plan đã khóa. Lịch sử Git và PR ghi chuẩn bị dữ liệu/split. Nhóm xác nhận trong phiên audit rằng chưa xem kết quả của Background hoặc PCA trên cả hai bộ trước lượt chấm. ECODPaper fixed-train và PCA-only là hai đối chiếu phụ ghi trước khi chấm tại `511733d`. Tiêu chí xác nhận dùng PCA 50/50 so với Background. [Protocol gốc](../../docs/week4-pca-protocol.md) · [Đối chiếu bổ sung ghi trước](../../docs/audit-protocols.md).

| Dataset | Train (dương) | Eval (dương) | AP Paper | AP Background | AP PCA 50/50 | AP PCA-only | ΔAP PCA − Background |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| HTRU2 | 14.318 (1.311) | 3.580 (328) | 0,66315 | 0,74658 | 0,57078 | 0,33338 | −0,17580 |
| PageBlocks | 4.314 (408) | 1.079 (102) | 0,29255 | 0,46388 | 0,44449 | 0,41487 | −0,01939 |

| Dataset | ROC-AUC Paper | ROC-AUC Background | ROC-AUC PCA 50/50 | ROC-AUC PCA-only | ΔROC-AUC PCA − Background |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTRU2 | 0,92937 | 0,94885 | 0,92607 | 0,86112 | −0,02278 |
| PageBlocks | 0,82267 | 0,90887 | 0,90642 | 0,89287 | −0,00246 |

**Tiêu chí định trước không đạt.** Cả hai ΔAP âm, trung bình −0,09759, thấp hơn ngưỡng +0,01. Background so với Paper tăng AP +0,08343 trên HTRU2 và +0,17133 trên PageBlocks. So với Paper, cả hai cải tiến cộng lại giảm AP −0,09237 trên HTRU2 và tăng +0,15194 trên PageBlocks. Kết quả có một split trên mỗi bộ. PageBlocks thiếu ID tài liệu, nên hai split có thể chứa các khối từ cùng tài liệu.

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

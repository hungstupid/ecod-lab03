# Kế hoạch đánh giá PCA tuần 4

Lượt đánh giá theo kế hoạch đã hoàn tất. [Kết quả HTRU2 và PageBlocks, điểm từng dòng và kết luận](../reports/week4/README.md).

Bản chuẩn bị ngày 28/11/2026 theo mục “Kiểm chứng trong hai tuần”, trang 6
của `ECOD_Tai_lieu_nghien_cuu_Background_PCA.pdf`. Nguồn dữ liệu và split đã
kiểm ở thời điểm lập kế hoạch, trước khi fit mô hình và tính chỉ số.
[Issue #20](https://github.com/hungstupid/ecod-lab03/issues/20) ·
[Issue #21](https://github.com/hungstupid/ecod-lab03/issues/21) ·
[Cấu hình và checksum](../experiments/week4-pca-plan.json).

## Nguồn và nhãn

| Bộ dữ liệu | Snapshot dùng | Nhãn dương và phân bố |
| --- | --- | --- |
| HTRU2 | UCI #372, `HTRU_2.csv` trong `htru2.zip`, 17.898 dòng × 8 biến. | `1` là pulsar thật, lớp hiếm dùng làm anomaly cho bài xếp hạng. `0` là tín hiệu giả/nhiễu. Có 1.639 dương (9,16%) và 16.259 âm. [UCI / DOI](https://doi.org/10.24432/C5DK6R). |
| PageBlocks | ADBench `27_PageBlocks.npz` tại revision `3dac822`, 5.393 dòng × 10 biến. | Dùng trực tiếp `y` đã phát hành. `0` là khối văn bản, `1` là khối thuộc nhóm không phải văn bản. Có 510 dương (9,46%) và 4.883 âm. [ADBench](https://github.com/Minqi824/ADBench/tree/3dac8221081e190f157d78e93bfa8867f90d0965/adbench/datasets/Classical) · [Nguồn UCI / DOI](https://doi.org/10.24432/C5J590). |

- HTRU2 có bốn thống kê của integrated pulse profile và bốn thống kê của
  đường DM-SNR. Thứ tự trong CSV của mỗi nhóm là trung bình, độ lệch chuẩn,
  excess kurtosis, skewness. Cột cuối là nhãn.
- PageBlocks có các biến `height`, `length`, `area`, `eccen`, `p_black`,
  `p_and`, `mean_tr`, `blackpix`, `blackand`, `wb_trans`. Đối chiếu với bản UCI
  gốc 5.473 dòng, mỗi dòng ADBench khớp đúng một vector đặc trưng duy nhất
  trong UCI. Lớp UCI 1 (text) ứng với 0 và các lớp 2–5 (dòng ngang, đồ họa,
  dòng dọc, hình ảnh) ứng với 1. Có 10 nhóm vector gốc có cả hai nhãn nhị
  phân theo quy tắc này. Với các nhóm đó dùng nhãn trong file ADBench.
- Hai snapshot dùng để đánh giá đều có đặc trưng hữu hạn, không có cột
  hằng và không có vector đặc trưng trùng chính xác. Giữ thứ tự nguồn và
  lấy ID dòng bắt đầu từ 0. Checksum trong cấu hình khóa cả file nguồn
  lẫn nội dung `X, y, row_ids`. HTRU2 và PageBlocks gốc được UCI công bố theo
  CC BY 4.0, cần ghi công cho Lyon và Malerba. Với PageBlocks nhị phân, ghi
  thêm nguồn ADBench và revision. Repository ADBench có giấy phép BSD
  2-Clause. Hướng dẫn dùng link nguồn để tải đúng snapshot.
  [UCI HTRU2](https://archive.ics.uci.edu/dataset/372/htru2) ·
  [UCI Page Blocks Classification](https://archive.ics.uci.edu/dataset/78/page+blocks+classification) ·
  [Giấy phép repository ADBench](https://github.com/Minqi824/ADBench/blob/3dac8221081e190f157d78e93bfa8867f90d0965/LICENSE).

## Đối chiếu lịch sử

Hai bộ vắng mặt trong cấu hình Main6, manifest Extended30 và lịch sử
tài liệu/cấu hình Git đã fetch (main trước tích hợp `7992bc3`, các nhánh
remote và PR #22/#23). Soát dữ liệu gốc của Main6/Extended30 không thấy
vector HTRU2 trùng chính xác với hai entry cùng 8 cột (ODDS Pima, DAMI
Pima). Các entry hiện có đều khác số chiều so với PageBlocks. Tài liệu
nhóm ghi pilot trên Main6 validation với 5 seed. Hai bộ ngoài xuất hiện
ở mục dự kiến tuần 4. Hồ sơ Git và PR đã rà ghi kế hoạch và chuẩn bị split.
Lịch sử làm việc ngoài repository trước lượt chấm cần từng thành viên xác
nhận. Đối chiếu nguồn và vector vẫn có giới hạn khi các collection có thông
tin xuất xứ thiếu.
[Main6](../experiments/week2-background-main6.json) ·
[Extended30](../experiments/extended30-manifest.json) · [Pilot Main6](../reports/week3/README.md#pilot-tuần-3).

## Split và quy tắc kết luận

Dùng một split xấp xỉ 80% train và 20% đánh giá cho mỗi bộ.
Dùng stratified split theo nhãn nhị phân, seed 2026, rồi sắp ID tăng dần
trong từng phần. Kiểm cả hai lớp có mặt, không trùng ID hoặc vector giữa
hai phần. Với snapshot cố định, mỗi nhóm vector trùng chỉ có một dòng.
File PageBlocks không cung cấp ID tài liệu cho từng khối. Vì vậy phép chia
đánh giá ở mức khối, và các khối từ một tài liệu có thể nằm ở cả hai phía.

| Bộ | Train (dương) | Đánh giá (dương) |
| --- | ---: | ---: |
| HTRU2 | 14.318 (1.311) | 3.580 (328) |
| PageBlocks | 4.314 (408) | 1.079 (102) |

Dùng chung pipeline tiền xử lý tuần 2 và fit lại chỉ trên train.
ECODBackground là đối chứng chính. Cấu hình PCA giữ công thức
`0.5 × S_original/d + 0.5 × S_PCA/r` với full SVD và toàn bộ trục qua ngưỡng
numerical rank. Kế hoạch ghim revision `f0cb6f2f465fcffabd7ef2cd82d06eab6abddf05` và SHA-256 chuẩn
LF của module từ PR khôi phục #24. Revision này đã qua kiểm chứng tuần 3.
Fit PCA, hai ECDF và nhóm A/N chỉ trên train. Nhãn dùng
để stratify và tính chỉ số, nằm ngoài đầu vào detector. Giữ cả điểm thô,
điểm từng nhánh, row ID, nhãn, checksum và thông tin phiên chạy. Nếu so
thời gian, chạy lặp trong cùng môi trường và ghi cấu hình máy.
[Phương pháp PCA của Khiêm](ecod-background-pca.md).

AP là chỉ số chính, ROC-AUC bổ sung. Tính ΔAP = AP(PCA) − AP(Background)
trên cùng tập đánh giá cho từng bộ. Tiêu chí xác nhận là ΔAP dương trên cả
hai bộ **và** trung bình đều của hai ΔAP đạt ít nhất 0,01. Phạm vi nghiên cứu
gồm cả hai cải tiến và báo đủ kết quả của từng bộ. Hai split ngoại bộ cung
cấp bằng chứng trong phạm vi các snapshot này.

## Revision và chạy lại

`92b0ecf` lưu bản dự thảo. `7a1ff16` ghim source PCA và plan cuối. `511733d`
chứa runner và bổ sung hai đối chiếu phụ trước khi chấm. Kết quả được công bố
tại `5f8d729`, với source, split và hash từng file trong provenance. Runner
tải hai snapshot đã ghim, kiểm nội dung rồi tái tạo split khi chạy.
[Lệnh cho source lịch sử và replay mới](reproducibility.md#tuần-4-và-audit-bổ-sung)
· [Bản hướng dẫn chuẩn bị trước khi chấm](https://github.com/hungstupid/ecod-lab03/blob/7a1ff16c09ba3c0bfa68c3fde8b69e0dede0585b/docs/week4-pca-protocol.md).

# Nghiệm thu kỹ thuật Issue #20 và kiểm chéo PR #26

Ngày 05/12/2026, đối chiếu `main` tại `8e6e161` và tám commit audit của Hưng
đến `92d1ee7`. Các kết quả bên dưới dùng source lịch sử tương ứng hoặc replay
tách riêng. PR #22–#26 đã merge. Kiểm 63 đường dẫn archive ở revision gốc.
Hai CSV điểm tuần 4, summary, provenance và manifest công bố giữ nguyên.
[Issue #20](https://github.com/hungstupid/ecod-lab03/issues/20) ·
[Lịch sử](../../docs/history.md) · [Lệnh tái lập](../../docs/reproducibility.md).

## Nghiệm thu phần Hưng

| Yêu cầu | Trạng thái | Bằng chứng |
| --- | --- | --- |
| Runner đã tích hợp | PASS | PR #24 khôi phục PCA `f0cb6f2`, PR #25 tích hợp runner và suite. AI4I seed 0 fit và verify 6/6 trên source audit. |
| Main6 và Extended30 đầy đủ | PASS | 180/180 và 900/900, lỗi hoặc thiếu 0. Verifier `7a1ff16` kiểm đủ 330 PCA state, train IDs, tham chiếu train, preprocessing, nhãn, hai nhánh và fusion. |
| Raw, runtime và provenance truy được | PASS | SHA-256 gói #25 khớp release và [checksum Phúc lưu](../week3/source-SHA256SUMS). Raw NPZ, `run.json`, `pca_state.npz`, manifest và thời gian nằm trong hai suite. Runner lịch sử `e494c86`, nguồn kiểm `7a1ff16`. [Cách lấy archive](../../docs/week3-handoff.md#tải-kiểm-chứng-và-dựng-bảng). |
| Tái dùng baseline hợp lệ | PASS | 150 Main6 + 600 Extended30 đối chứng khớp raw và proof validation tuần 2. 30 + 300 là các lượt PCA mới. Timing tuần 2 và tuần 3 thuộc các lượt khác nhau. |
| Demo và lệnh từ checkout sạch | PASS | Demo tổng hợp 20 lượt và báo cáo tạo được. AI4I tải snapshot UCI, tái tạo split seed 0, chấm 2.000 hàng validation, verify đủ sáu model. [Lệnh README](../../README.md#cài-đặt-và-chạy). |
| Khóa protocol và bàn giao tuần 4 | PASS | Snapshot, split, kết quả từng model, Δ, hai loại replay và phân công nằm trong [bàn giao tuần 4](../week4/README.md). PCA 50/50 có ΔAP trung bình −0,097595. |
| Phúc và Hy kiểm lại được kết quả | PASS cho bằng chứng tuần 3, NOT VERIFIED cho xác nhận mới | Phúc báo cáo kiểm 1.080 lượt ở [PR #26](https://github.com/hungstupid/ecod-lab03/pull/26). Hy xác minh bốn checksum và hai fold PCA đã phục hồi trong [PR #23](https://github.com/hungstupid/ecod-lab03/pull/23), cùng 330 state và các mẫu đối chứng trong phạm vi PR đó. Nhóm cần xác nhận nhận bàn giao mới và Hy kiểm độc lập tuần 4. |
| ZIP nộp và điều kiện chung của nhóm | PARTIAL | Demo, gói nguồn lịch sử và protocol có đường dẫn. IEEE tích hợp tuần 4, duyệt của nhóm, lịch sử sử dụng ngoài Git và ZIP nộp chính thức còn chờ. Issue #20 giữ mở. |

## Kiểm chéo phần của Phúc

| Hạng mục Issue #21 / PR #26 | Trạng thái | Kết quả kiểm |
| --- | --- | --- |
| Ma trận, AP và ROC-AUC | PASS | Tính lại 1.080 lượt từ raw, kể cả nhóm đồng điểm. Main6 macro AP Background → PCA 0,597003 → 0,655516, ROC-AUC 0,880451 → 0,918799. Extended30 AP 0,573747 → 0,563154, ROC-AUC 0,820820 → 0,824689. |
| Tổng hợp, sample SD và paired | PASS | Tính lại mean, sample SD với mẫu số seed − 1, macro đều theo entry và Δ cùng split. Main6 ΔAP +0,058513, ΔROC-AUC +0,038347, tăng/hòa/giảm 5/0/1 theo entry và 21/0/9 theo seed–entry. Extended30 −0,010593 và +0,003869, lần lượt 11/1/18 và 107/27/166. Dung sai hòa `1e-12`. |
| Hai ca seed 0 và các bảng | PASS | AI4I 1123 nhãn 1, hạng Background → PCA-only → ghép là 145 → 40 → 50. Mammography 2229 nhãn 1 có hạng 38 → 138 → 68. Hai CSV per-entry, hai CSV paired, CSV ca đổi hạng và ba bảng LaTeX dựng lại khớp từng byte. README dùng cùng số liệu. [CSV điểm và hạng](../week3/rank-cases.csv). |
| Pilot và ranh giới split | PASS | Replay 30 fold Main6 từ hai gói validation tuần 2 đối chiếu được row IDs, nhãn, AP và ROC-AUC cho Background và PCA. Sai khác điểm ghép tối đa 0 trong replay này, so với `2,22e-16` đã ghi ở gói Phúc. Provenance mới khác đúng trường sai khác tối đa. README và IEEE ghi Main6 dùng phát triển, tuần 3 dùng validation và bảng held-out tuần 2 trình bày riêng. |
| Lệnh tái tạo bằng chứng | PARTIAL | Lệnh ở [README tuần 3](../week3/README.md#nguồn-và-cách-kiểm-lại), dòng 59–63, dùng đường dẫn mặc định. [Generator](../week3/build_results.py), dòng 278–296, ghi đè CSV, LaTeX và `provenance.json`. Thiếu `--pilot-scores` làm bản provenance dựng lại thiếu khối pilot. Phúc có thể sửa ví dụ để luôn truyền `--output` và `--latex` vào hai thư mục làm việc, thêm `--pilot-scores` khi đối chiếu pilot. |
| Diễn giải PCA và IEEE | PASS cho tuần 3, PARTIAL cho bàn giao tuần 4 | Báo cáo nêu cả lợi ích, ca giảm điểm và giới hạn do split chồng lấn. `latexmk` build bản ở #26 thành PDF 8 trang. [main.tex](../ieee/main.tex), dòng 500–504 và 525–530, còn nói phép đánh giá ngoài là kế hoạch. Phúc cập nhật kết quả, tiêu chí định trước và giới hạn theo [bàn giao tuần 4](../week4/README.md). |
| Duyệt cuối và xác nhận ngoài Git | NOT VERIFIED | Cần nhóm xác nhận sử dụng hai tập ngoài trước ngày chấm, rà IEEE sau cập nhật, duyệt video nộp và ghép gói chính thức. Bằng chứng trên ghi kết quả kiểm kỹ thuật. |

Ví dụ dựng bảng trong thư mục làm việc riêng từ repo root, sau khi kiểm
SHA-256 và giải nén hai suite. Bổ sung `--pilot-scores` với thư mục score
của lượt replay pilot để phục hồi bằng chứng so sánh 30 fold.

```bash
PYTHONPATH=src python reports/week3/build_results.py \
  --main6 results/week3-pca-fixed-main6 --extended30 results/week3-pca-fixed-extended30 \
  --output results/week3-review-csv --latex results/week3-review-tex
```

## Kiểm chứng bổ sung

- 750 validation và 750 held-out tuần 2 đã qua verifier `7992bc3`. Verifier độc lập đọc lại cả 1.500 và 1.080 lượt tuần 3 cùng 250 trial Table IV replay. Replay Table IV hiện hành cho AUC khớp 250/250 dòng đã ghi. Raw của lần bàn giao Table IV ban đầu còn thiếu.
- Kiểm kê lại 36 entry, 330 split, row IDs, nhóm vector trùng và nhóm xung đột nhãn. 150 lượt mechanism và 60 lượt group-disjoint tái tạo bảng, kèm tính lại AP/ROC-AUC. Nhóm vector tách hoàn toàn giữa train, validation và test ở protocol ba phần. Các seed dùng chung test theo entry, nguồn dataset có quan hệ và nhiều snapshot thiếu ID thực thể. [Phân tích và dữ liệu kiểm kê](experimental-analysis.md).
- Hai snapshot tuần 4 tải lại khớp SHA-256. Kiểm 4.659 evaluation row IDs, nhãn, PCA rank 8/10, fusion và 8 cặp chỉ số. Frozen replay `511733d` và current replay khớp từng byte ở hai CSV điểm và summary. `audit_scores` tính lại numerical rank và xác minh preprocessing, PCA scales và axes từ đúng train. Kiểm cả kích thước trọng số và số mẫu A/N của mỗi nhánh. [Artifact và giới hạn](../week4/README.md).

Phúc phụ trách cập nhật IEEE, Hy phụ trách kiểm độc lập tuần 4, Khiêm đối
chiếu công thức nếu review dẫn tới thay đổi mô hình. [Issue #18](https://github.com/hungstupid/ecod-lab03/issues/18) ·
[Issue #19](https://github.com/hungstupid/ecod-lab03/issues/19) ·
[Issue #21](https://github.com/hungstupid/ecod-lab03/issues/21).

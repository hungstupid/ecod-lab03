# Issue #11 — Bàn giao cấu hình đối chứng ECOD

Các mục 1–10 ghi lại snapshot đối chứng lúc bàn giao. Dùng
[hướng dẫn tuần 2](week2-handoff.md) cho bản tích hợp hiện tại.

## 1. Mục đích

Tài liệu này bàn giao cấu hình và hướng dẫn tái chạy bộ đối chứng validation-only của Issue #11, nhằm so sánh:

- ECOD theo paper (`ECODPaper`).
- ECOD hiệu chỉnh nền (`ECODBackground`) từ phần code của Khiêm.
- Các baseline Isolation Forest, LOF và HBOS.

Đây là gói tích hợp phục vụ đối chứng của Issue #11. Không đồng nghĩa toàn bộ dependency đã được merge vào `main`.

## 2. Phiên bản mã nguồn và dependency

- Nhánh nền: `origin/main`, commit `0045bfd`.
- ECOD theo paper: `ECODPaper` từ nhánh nền.
- ECOD hiệu chỉnh nền: snapshot từ PR #14 của Khiêm, commit `976fbb8ac64ccb1c9e1460fcc490e7a7a8382709`.
- Metrics và bộ đọc artifact: snapshot từ PR #4, commit `a119ef5`.

Tại thời điểm bàn giao, PR #4 và PR #14 chưa nằm trong lịch sử của `origin/main`. Worktree tích hợp đã lấy các snapshot cần thiết để chạy và kiểm chứng chung.

Do đó, khi checkout mới từ `main`, cần tích hợp các dependency này trước khi chạy đầy đủ cấu hình và verifier.

## 3. Cấu hình đối chứng

File cấu hình:

`experiments/issue11-control.json`

Protocol:

- 6 dataset: `breastw`, `cardio`, `mammography`, `satimage-2`, `ionosphere`, `ai4i`.
- 5 seed: `0, 1, 2, 3, 4`.
- 5 model:
  - `ecod-paper`: `ECODPaper`, implementation ECOD theo paper, không phải PyOD ECOD.
  - `ecod-background-train`: `ECODBackground(reference_mode="train")`.
  - `isolation-forest`: sklearn IsolationForest.
  - `lof`: sklearn LocalOutlierFactor ở chế độ novelty.
  - `hbos-numpy`: HBOS sử dụng implementation NumPy.
- Tổng số lượt: 6 × 5 × 5 = 150.
- Dùng train/validation/test split cố định; chỉ chấm điểm trên validation, không chấm test.

Hai implementation ECOD sử dụng cùng dataset đã chuẩn bị, split, các hàng validation và metric xếp hạng. Tuy nhiên, cần ghi nhận khác biệt implementation, bao gồm cách làm trơn tail ECDF, khi diễn giải so sánh công thức.

## 4. Hướng dẫn chạy

Nếu dữ liệu và split chưa được chuẩn bị, chạy:

    PYTHONPATH=src python -m ecod_lab.data.prepare \
      --datasets breastw cardio mammography satimage-2 ionosphere ai4i \
      --download

Chạy benchmark:

    PYTHONPATH=src python experiments/run_validation.py \
      --config experiments/issue11-control.json \
      --datasets breastw cardio mammography satimage-2 ionosphere ai4i \
      --data-dir data \
      --output results/issue11-control-YYYYMMDD

Kiểm chứng kết quả:

    PYTHONPATH=src python experiments/verify_issue11_control.py \
      --input results/issue11-control-YYYYMMDD \
      --datasets breastw cardio mammography satimage-2 ionosphere ai4i \
      --data-dir data \
      --output results/issue11-control-YYYYMMDD/issue11-verification.json

Thay `YYYYMMDD` bằng hậu tố mới để tránh ghi đè thư mục kết quả đã tồn tại.

## 5. Kết quả chạy và kiểm chứng đã ghi nhận

Thư mục kết quả:

`results/issue11-control-20261117`

Kết quả:

- 150/150 lượt hoàn tất.
- Không có fatal error.
- `test_scored = false`.
- Verifier Issue #11 PASS:
  - 150 lượt.
  - 30 nhóm dataset/seed dùng chung split.
  - 5 model.
  - Chỉ đánh giá validation.

Backend thực tế:

| Model | Backend |
|---|---|
| ECODPaper | NumPy |
| ECODBackground | NumPy |
| Isolation Forest | sklearn |
| LOF | sklearn |
| HBOS | NumPy |

File bằng chứng kiểm chứng:

`results/issue11-control-20261117/issue11-verification.json`

Kết quả và dữ liệu tải về hiện được giữ local, không tự động đưa toàn bộ vào PR mã nguồn.

## 6. Kiểm tra chéo raw scores

Đã kiểm tra ECODPaper và ECODBackground trên validation của Breastw và Cardio, seed 0.

Ở cả hai dataset:

- `row_indices`, `y_true` và `X_validation` giống nhau giữa hai model.
- Raw scores và scores sau định hướng đều hữu hạn.
- `raw_scores` và `scores` trùng khớp chính xác.
- Split hash giữa hai model giống nhau.
- Đã đối chiếu metric với artifact của từng lượt chạy.

Đây là kiểm tra tính nhất quán của artifact và sự căn chỉnh dữ liệu ở các lượt được chọn; không phải refit độc lập toàn bộ 150 lượt.

## 7. Kết quả validation sơ bộ

Chênh lệch trung bình ghép cặp (ECODBackground trừ ECODPaper) qua 5 seed:

| Dataset | Δ AP | Δ ROC-AUC |
|---|---:|---:|
| Breastw | +0.007720 | +0.005524 |
| Cardio | +0.106467 | +0.014415 |
| Mammography | +0.023626 | +0.004573 |
| Satimage-2 | +0.686561 | +0.120800 |
| Ionosphere | +0.011353 | -0.015111 |
| AI4I | +0.078926 | +0.064828 |

Trên 30 nhóm dataset/seed:

- AP: chênh lệch trung bình +0.152442; thắng 29, thua 1.
- ROC-AUC: chênh lệch trung bình +0.032505; thắng 24, thua 6.

Đây là kết quả validation sơ bộ, không chứng minh ý nghĩa thống kê hoặc ưu thế tổng quát. Các nhóm dataset/seed không nhất thiết độc lập. Mức tăng rất lớn trên Satimage-2 cần được điều tra thêm. Không đưa ra kết luận về khả năng tổng quát hóa trên test.

## 8. Review code và nghiên cứu liên quan

Review độc lập PR #14 đã được đăng tại:

https://github.com/hungstupid/ecod-lab03/pull/14#pullrequestreview-5931686030

Review chưa xác nhận blocker nghiêm trọng trong snapshot đã kiểm tra, nhưng có nêu các trường hợp biên và đề xuất kiểm thử bổ sung. Unit test và ví dụ tính tay không đủ để chứng minh hiệu quả thực nghiệm.

Related Work của IEEE tuần 2 đối chiếu EC-GKDE của Wang và cộng sự. EC-GKDE
dùng ước lượng mật độ Gaussian để gán trọng số đuôi. ECODBackground dùng
trung bình điểm đuôi theo nhóm A/N. [ACOD, §2.2](https://doi.org/10.1145/3725472.3725480).

## 9. Giới hạn và lưu ý bàn giao

- Baseline ECOD gốc trong cấu hình là `ECODPaper`, không phải PyOD ECOD.
- Cấu hình dùng `ECODBackground(reference_mode="train")`. Không tự ý đổi sang `train_query` nếu chưa có thí nghiệm riêng.
- PR #14 chưa merge vào `main` tại thời điểm bàn giao.
- Phần evaluation của PR #4 cũng chưa merge vào `main`.
- Vì vậy, checkout mới từ `main` cần tích hợp các dependency trước khi chạy đầy đủ lệnh benchmark và verifier.
- Thí nghiệm hiện tại chỉ đánh giá validation; không chấm test.
- Chưa có ablation tách riêng tác động của seed aggregation và learned weights.
- Cần phân biệt số liệu paper, kết quả reproduction tuần 1 và benchmark validation cải tiến trong báo cáo.

## 10. Người phụ trách và các bước tại thời điểm bàn giao

- Phụ trách Issue #11: Khang Hy (`@nguyenkhanghy`).
- Kiểm tra chéo: Khiêm (`@TTKhiem`).

Bàn giao cho Hưng: file cấu hình, hướng dẫn chạy, bằng chứng verifier, kiểm tra chéo raw scores đã chọn và các lưu ý dependency nêu trên.

Các việc tiếp theo:

- Xử lý conflict tích hợp PR #14 trên nhánh do Khiêm phụ trách.
- Phối hợp tích hợp evaluation của PR #4 với nhánh phụ trách tương ứng.
- Tiếp tục viết related work và reproduction cho deadline T6.
- Rà soát bản báo cáo tích hợp vào ngày 22/11.

## Sau khi tích hợp tuần 2

PR #15, #14 và #8 đã merge. Bản tích hợp dùng cùng helper SHA-256 chuẩn LF
cho source trong runner, production verifier và test fixture. Dữ liệu và
artifact vẫn so theo hash byte. Test đã chạy trên checkout LF và bản sao
source CRLF thực tế trên macOS. Chưa chạy Windows OS.

Các pin và số liệu ở trên mô tả snapshot 150 lượt lịch sử. Xem
[hướng dẫn tuần 2](week2-handoff.md) cho benchmark chính thức và lock mới.
CSV reproduction 250 lượt giữ đúng checksum gốc. Tệp mang tên
`reproduction-table4-trials.csv` trong snapshot bàn giao. [CSV và checksum hiện hành](../artifacts/reproduction-table4/) ·
[Tên tệp trong lịch sử](history.md) · [Sai khác LOF/Breastw theo môi trường](../reports/reproduction-analysis.md).

Khiêm chạy 250 lượt reproduction trên Windows tại PR #9, kiểm lại ROC-AUC
từ raw scores và xác nhận đã xử lý lỗi UTF-8. Tại PR #15, Khiêm kiểm
snapshot `5ffedd6`, đối chiếu 150 lượt, tính lại Breastw/Cardio seed 0 và
ghi nhận scores, row IDs và metrics khớp.
[Review reproduction](https://github.com/hungstupid/ecod-lab03/pull/9) ·
[Review đối chứng](https://github.com/hungstupid/ecod-lab03/pull/15).

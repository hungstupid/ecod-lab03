# Bàn giao Phúc — PR #8, cập nhật tích hợp ngày 18/11/2026

Branch `feat/week1-evaluation-report`; [PR #8](https://github.com/hungstupid/ecod-lab03/pull/8),
[issue #4](https://github.com/hungstupid/ecod-lab03/issues/4). Reviewer Hưng (`@hungstupid`).

## Phạm vi đã hoàn thành

- Evaluation tính AP/ROC-AUC từ score vectors, kiểm schema/direction/metadata,
  tạo bảng mean ± sample SD, runtime, biểu đồ và ví dụ thật.
- Tích hợp native runner PR #6 `e651deaa9d041e01d7760036e571696657ed4c19`
  trong worktree tạm; 120 lượt, 24 nhóm bảng, 30 portable split hashes.
  Chỉ sửa nhánh Phúc. Config dùng chung `experiments/validation.json`.
- Đồng bộ reproduction PR #9 commit cuối `018abb4e879b5360bb66e20007e327a4ff15191f`
  được Khiêm approve: lưu nguyên byte tài liệu, `trials.csv`, `SHA256SUMS`.
  Checksum CSV khớp; tính lại mean/sample SD/delta từ 250 dòng, cả 25 nhóm
  khớp bảng Hy ở ba chữ số. Giữ aggregate chưa làm tròn trong CSV sinh.
- Phân biệt kiểm bảng từ AUC lưu trong CSV với tính lại AUC từ raw scores.
  Bước đầu Phúc đã làm; bước sau chỉ có kết quả tác giả/reviewer báo cáo,
  chưa nhận raw scores để Phúc tự kiểm. Provenance ghi hai trạng thái riêng.
- Ghi giới hạn LOF/Breastw: reviewer báo reproduction khác 9/10 trial,
  tối đa khoảng 0.00375 ROC-AUC; validation khác 5/120 lượt (115 khớp).
  Chưa rõ nguyên nhân, không kết luận lỗi thuật toán hoặc bảng sai.
- IEEE bổ sung tóm tắt thực nghiệm gốc: 30 dataset, 11 baseline, 60/40 và
  10 trials, phát hiện chính; giải thích phạm vi năm benchmark và AI4I
  tổng hợp mới so paper. Đoạn tóm tắt do Phúc biên tập từ paper chính,
  cần Khiêm/Hy rà phần ghép; không nhận hai bạn đã viết/duyệt đoạn mới.
- Giữ tên đầy đủ bốn tác giả và đơn vị HCMUS do người dùng xác nhận.
  README có phân công/issue thực tế, backend docs đã đúng native runner.

## Bằng chứng và kiểm tra

- [Bảng validation](week1-validation/summary.md), [phân tích](validation-analysis.md),
  [24 ví dụ](week1-cases/cases.md), [proof tích hợp](../docs/integration-check-hung-head.json),
  [runtime](runtime-update.csv), [cách tái lập](../docs/hung-integration.md).
- [Bảng reproduction](reproduction-table4/reported-comparison.csv),
  [provenance](reproduction-table4/provenance.json),
  [giới hạn và lệnh kiểm CSV](reproduction-analysis.md), [nguồn](sources/README.md).
- [PDF IEEE](ieee/main.pdf), [source/Overleaf](ieee/README.md),
  [đối chiếu tác giả](ieee/authors.md).
- Lần cập nhật 16/11: **40 tests** trên checkout Phúc PASS (thêm 3 test CSV),
  kiểm đủ 250 dòng/25 nhóm và checksum, build PDF thành công.
  Hưng đã xác nhận **56 tests tích hợp**, bảng validation 24 nhóm từ CSV
  120 dòng và ví dụ AI4I ở review trước. Không nhận 56 là bộ mới chạy trong
  lần này; không chạy lại benchmark 120/250 lượt đã được kiểm đạt.

Môi trường validation của Phúc: Windows x64, CPython 3.11.7, NumPy 2.3.5,
SciPy 1.17.1, scikit-learn 1.8.0, Matplotlib 3.10.8; HBOS NumPy.
Đối chiếu 120 vector khớp lần tích hợp trước là cùng môi trường này; kiểm
30 split hashes so proof Hưng không phải kiểm vector/timing macOS của Hưng.
Raw kết quả validation ở `results/week1-e651dea-raw`, không commit.

## Còn chờ

- Theo review mới của Hưng, phần tuần 1 ở `2e9833e` và issue #4 đã hoàn thành.
  Còn Hưng review commit tích hợp main để approve và merge PR #8.
- Cả nhóm rà phần viết/thư mục/nội dung ghép trước hồ sơ nộp cuối.
- Raw-score AUC audit riêng của Phúc còn là giới hạn công bố; không còn thiếu
  `trials.csv`. Nếu cần audit đó, phải nhận raw score vectors tương ứng.

Cải tiến/đối chứng tuần 2 thực hiện theo mốc riêng. Final test vẫn khóa;
chưa tự đóng issue hoặc approve/merge PR của người khác.

## Giải quyết conflict với main — 18/11

- Gộp main `861f7978fd69c5be58cd1989e781482b3876a1c7` vào nhánh Phúc,
  giữ cả runner/data, reproduction và model ECODBackground đã merge trên main.
- Resolve bốn README bằng cách ghép hướng dẫn runner, evaluation và model;
  sửa trạng thái cũ về metrics/worktree. Không đổi cấu hình tuần 1 hoặc ghép
  kết quả cải tiến tuần 2 vào báo cáo này; phần tuần 2 theo issue #13.
- **74 file được bảo vệ giữ nguyên SHA-256** so với `2e9833e`: code evaluation,
  model/baseline gốc, config, bảng/hình/cases, nguồn reproduction, provenance,
  source IEEE và bằng chứng tuần 1. Runner/preprocessing giống `e651dea`.
- Verifier tính lại AP/AUC từ **120 score artifacts đã lưu**, kiểm ID/nhãn,
  30 split hashes, preprocessing train-only, backend/tham số/timing;
  bảng 24 nhóm tái sinh giống nguyên byte bảng đã duyệt. Không fit lại model.
- Kiểm lại checksum và 25 nhóm/250 dòng reproduction CSV: CSV/LaTeX/provenance
  sinh lại giống nguyên byte. Giới hạn chưa kiểm raw-score AUC của Phúc giữ nguyên.
- **78 unit tests PASS**, compileall đạt. PDF 6 trang build lại thành công;
  text trích xuất không đổi, không overfull hoặc thiếu citation/reference.

Bằng chứng chi tiết và hash nằm ở
[`docs/pr8-main-integration-check.json`](../docs/pr8-main-integration-check.json).

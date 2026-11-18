Refs #4

Bổ sung phần đánh giá và báo cáo tuần 1 cho ECOD 2022: tính AP/ROC-AUC từ
scores đã lưu, tạo bảng mean ± sample SD/runtime, biểu đồ, 24 ví dụ có
đóng góp từng đặc trưng và bản nháp IEEE theo mẫu Moodle.

- Native runner PR #6 `e651dea`: 120 validation runs, 24 nhóm bảng,
  30 portable split hashes; reader kiểm metric/timing/backend và dùng config chung.
- Đồng bộ reproduction PR #9 commit cuối `018abb4` được Khiêm approve.
  Giữ snapshot tài liệu, 250 dòng `trials.csv` và checksum. Tính lại mean/sample
  SD/delta, cả 25 nhóm khớp bảng ba chữ số; CSV sinh giữ aggregate chưa làm tròn.
- Phân biệt rõ kiểm bảng từ CSV (Phúc đã làm) với tính lại ROC-AUC từ raw
  scores (Phúc chưa nhận raw artifacts; kết quả tác giả/reviewer được quy nguồn riêng).
- Ghi giới hạn LOF/Breastw giữa môi trường: reproduction khác 9/10 trial,
  tối đa khoảng 0.00375 AUC; Hưng báo validation khác 5/120 lượt.
  Chưa rõ nguyên nhân; giữ số gốc, không quy thành lỗi thuật toán hoặc bảng sai.
- IEEE có tóm tắt thực nghiệm gốc (30 dataset, 11 baseline, protocol, phát hiện),
  phạm vi năm benchmark cộng AI4I, tên đầy đủ bốn tác giả và đơn vị HCMUS.
  Giữ attribution nguồn từng thành viên; đoạn tóm tắt mới cần Khiêm/Hy rà bản ghép.

Đã tích hợp main `861f797` và xử lý conflict ở README gốc, experiments,
reports, tests; giữ cả hướng dẫn runner Hưng, evaluation Phúc và model mới
của Khiêm. Code/model/cấu hình tuần 1 và 74 file kết quả/nguồn/provenance
được bảo vệ giữ nguyên hash so với `2e9833e`.

Validation sau tích hợp: **78 unit tests PASS**, compileall đạt. Verifier
kiểm lại 120 score artifacts đã lưu, 30 split hashes, preprocessing/backend,
metrics/timing và 24 nhóm bảng; bảng tái sinh giống nguyên byte. 25 nhóm/250
trial CSV reproduction và checksum kiểm lại đạt, CSV/LaTeX/provenance không đổi.
PDF IEEE build lại từ source thành công, text không đổi, không overfull hay
thiếu reference/citation. Không fit lại benchmark 120/250 lượt.

Bằng chứng: `reports/reproduction-analysis.md`, `reports/reproduction-table4/provenance.json`,
`docs/integration-check-hung-head.json`, `docs/pr8-main-integration-check.json`;
source/PDF ở `reports/ieee/`.

Hưng đã xác nhận phần tuần 1 tại `2e9833e` và issue #4 hoàn thành; còn review
commit tích hợp main để approve PR #8. Raw-score AUC audit riêng của Phúc
vẫn là giới hạn đã công bố. Phân tích cải tiến tuần 2 theo issue #13;
các kết quả/PDF tuần 1 vẫn tách riêng và không chấm final test.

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

Validation: 40 tests checkout Phúc PASS, checksum và 25 nhóm/250 trial CSV
được kiểm; PDF build thành công. Hưng đã xác nhận 56 tests tích hợp, 24 nhóm
validation từ CSV 120 dòng và ví dụ AI4I ở review trước; không chạy lại
benchmark 120/250 lượt trong cập nhật này.

Bằng chứng: `reports/reproduction-analysis.md`, `reports/reproduction-table4/provenance.json`,
`docs/integration-check-hung-head.json`; source/PDF ở `reports/ieee/`.

Còn chờ Hưng rà source/PDF/bảng cuối để approve, Khiêm/Hy và nhóm xác nhận
nội dung ghép. Raw-score AUC audit riêng của Phúc vẫn là giới hạn đã công bố.
Cải tiến/đối chứng theo mốc tuần 2; chưa chấm final test hoặc tự đóng issue #4.

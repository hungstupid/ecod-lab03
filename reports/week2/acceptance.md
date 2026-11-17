# Issue #12 — đối chiếu điều kiện nghiệm thu

Snapshot v2: validation Main6 210/210, Extended30 900/900, không lỗi/missing; source hashes đúng code commit `fa3afd4`. [Integration review](integration-review.json), [equivalence](snapshot-equivalence.json), [clean/CRLF](fresh-checkout.json), [nguồn online](source-url-check.json), [packages](artifacts.md).

| Checkbox issue #12 | Trạng thái | Bằng chứng / phần còn thiếu |
| --- | --- | --- |
| Đủ phạm vi và số lượt, giữ rõ lượt lỗi | PARTIAL | Validation đủ 1110/1110; final test chưa được phép. Giữ checkbox tổng thể pending. |
| Phúc đọc artifacts, truy bảng về kết quả gốc | PENDING | CSV/proof/raw và quyền write đã có; chưa có xác nhận trực tiếp từ Phúc. |
| Không trộn protocol/backend hoặc gọi các tập liên quan là độc lập | PASS | Hai suite riêng, validation/test riêng, ghi backend thật; macro theo dataset; test cố định không độc lập; dữ liệu tên trùng/mismatch/cap công khai. |
| Test sau khi khóa, không dùng để chọn phương án | BLOCKED | 0 final-test runs; thiếu bốn xác nhận đúng lock. Guard thực tế exit 2 trước tải/chấm test. |
| Người kiểm tra chạy README trong môi trường mới | PENDING PHÚC | Agent đã cài venv mới, 98 tests cả LF/CRLF; main6 CRLF 210/210 và extended verify 900/900. Chưa thay cho người review chạy lại; Windows OS SKIP. |
| Nguồn dữ liệu, source và artifacts có thể truy cập | PASS sau kiểm gói | 17 URL nguồn HEAD 200/TLS; cached raw checksum được kiểm mỗi lần load; draft release private tải lại/checksum, Phúc write. Quyền cấu hình không được gọi là Phúc đã tải/nghiệm thu. |

## Thay đổi vừa làm

Nhập verifier/test Hy `5ffedd6`, giữ exact production verifier và attribution cho fixture test dùng canonical hash. Canonical source hash đi xuyên runner/factory/metrics và verifier Hưng; binary artifacts vẫn byte-hashed. `.gitattributes` dùng nguyên bản Phúc PR #8. Test mới từ chối nội dung/factory/hash giả mạo và kiểm guard trước data/output; pre-test refit kiểm cả hai weights và toàn bộ learned state.

Mã kiểm chứng đổi nên tạo snapshot v2 mới; không sửa hash/NPZ/proof của v1. 1110 scores và mọi learned state v2 khớp v1; checkout CRLF main6 khớp 210/210. Không thay model, metric, split, preprocessing, seed hoặc chọn tham số lại. Không lặp benchmark lịch sử v1.

PR #16 sạch với main; PR #8 vẫn cần Phúc phối hợp giải quyết README/experiments/reports/tests docs khi ghép. PR #14 không conflict. PR #15 còn add/add fixture test: giữ cách tính trusted hash canonical của Hưng cùng test/verifier Hy. Đây là kết quả merge-tree đọc, không merge vào nhánh nào. Không tự approve/merge PR #8/#14/#15 hoặc đánh dấu phối hợp hoàn tất.

## Để Hưng đạt 100%

1. Nhờ Phúc tải raw package, truy bảng về raw và chạy theo README, review PR #16/snapshot v2.
2. Sau khi tự review cấu hình, mỗi người tự xác nhận bằng tài khoản thật Hưng/Khiêm/Hy/Phúc cho đúng SHA trong [hướng dẫn](../../docs/week2-handoff.md); không xác nhận thay nhau.
3. Khi đủ cả bốn, chạy lệnh test đã khóa, verify/đóng gói bảng test riêng; không đổi công thức/seed/preprocessing theo test. Các model chấm cùng một test cố định, không là các test độc lập.
4. Phúc/nhóm nghiệm thu snapshot tích hợp và xử lý phối hợp merge; sau đó mới hoàn tất các checkbox còn pending. Không tự đóng issue hoặc merge trong lần bàn giao này.

# Nghiệm thu tuần 2, ngày 22/11/2026

Các trạng thái dưới đây ghi nhận kiểm chứng kỹ thuật của bản tích hợp.
Review và xác nhận của từng thành viên được theo dõi riêng.

| Issue | Trạng thái | Bằng chứng và phần cần xác nhận |
| --- | --- | --- |
| #10 Khiêm | DONE kỹ thuật | Giữ ECODBackground từ PR #14; kiểm ECDF/ties/quantile, nhóm A/N train-only, epsilon, fallback, giải thích và ví dụ tính tay đến dung sai 1e-12. Hy đã approve snapshot #14. Runner gọi chế độ train cố định. [Phương pháp](../../docs/ecod-background.md). |
| #11 Khang Hy | DONE kỹ thuật | Giữ config và protocol đã merge. Fixture, runner và verifier dùng chung canonical source hash. 97 tests đạt ở LF và bản sao CRLF thực tế trên macOS. Bộ test từ chối sai factory, hash thiếu/giả và source đổi. CSV reproduction 250 lượt giữ checksum gốc. [Handoff Hy](../../docs/issue11-control-handoff.md). |
| #12 Hưng | PARTIAL | Tích hợp PR #16, 150/150 Main6 và 600/600 Extended30 qua verifier, venv mới và tải nguồn sạch. [Artifacts](artifacts.md). Final test BLOCKED cho tới khi bốn người xác nhận SHA lock mới. Phúc còn cần xác nhận tự tải/chạy và nghiệm thu. |
| #13 Phúc | PARTIAL | Giữ evaluation API đã merge. [IEEE report](../ieee/main.pdf) có số liệu, đồ thị và ví dụ từ artifact đã kiểm. Nhóm cần rà lại bản ghép, final test còn chờ. |

Main6 và Extended30 chỉ là validation. Kết quả reproduction tuần 1 dùng
protocol riêng. Phạm vi hẹp chỉ nghiên cứu ECODBackground và dùng ECODPaper
để so sánh. Các checkbox cũ yêu cầu phép so sánh ngoài phạm vi được ghi là
đã thay đổi phạm vi, không tính là hạng mục đã thực hiện. Cả hai bảng vẫn
ghi rõ liên hệ nguồn, cap và các biến thể lệch kích thước paper.

## Kiểm tra

- 97 unittest LF, 97 unittest với các file Python thực tế CRLF, compileall,
  import smoke, pip check, ví dụ tính tay và SHA-256 reproduction đạt.
- Windows OS: không có môi trường để chạy. CRLF được kiểm trên macOS.
- Runner dùng Python 3.14.0 và gói chính xác trong dependency lock.
- So sánh dùng macro của mean theo entry; sample SD qua seed là độ biến
  thiên mô tả. Không suy rộng thành ý nghĩa thống kê.
- Điều kiện kỹ thuật không thay cho xác nhận cá nhân trên issue #12.

## Lock và trạng thái final test

`6b508e119d7ae51be769bfb94e7275bc9297763764bb2edbdf460efea72bc07f`

Lệnh test trả exit 2 vì thiếu xác nhận từ `hungstupid`, `TTKhiem`,
`nguyenkhanghy` và `phuctran33`. Chưa có thư mục test hoặc lượt test.
Mỗi người tự review rồi đăng đúng dòng dưới đây trên issue #12:

```text
APPROVE TEST 6b508e119d7ae51be769bfb94e7275bc9297763764bb2edbdf460efea72bc07f
```

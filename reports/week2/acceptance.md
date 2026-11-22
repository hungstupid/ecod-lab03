# Nghiệm thu tuần 2, ngày 22/11/2026

Hưng xác nhận nhóm đã nghiệm thu và duyệt lock final test trực tiếp.

| Issue | Trạng thái | Bằng chứng và phần cần xác nhận |
| --- | --- | --- |
| #10 Khiêm | DONE | `ECODBackground` dùng train cố định. Ví dụ độc lập khớp đến 1e-12, có kiểm weights hai phía, ties và fallback. Phương pháp và review PR #14 đã đối chiếu. [Phương pháp](../../docs/ecod-background.md). |
| #11 Khang Hy | DONE | Review PR #9 và #15 có kiểm raw. CSV reproduction 250 lượt giữ checksum và giới hạn LOF/Breastw. Canonical hash kiểm LF/CRLF. IEEE đã trích đối chiếu EC-GKDE. [Handoff Hy](../../docs/issue11-control-handoff.md). |
| #12 Hưng | DONE | Validation và held-out test đều verify đủ 750 lượt. [Held-out artifacts](heldout-artifacts.md). |
| #13 Phúc | DONE | IEEE có bảng validation và held-out riêng, hình, ví dụ, phân tích tăng/giảm, giới hạn và nguồn. [IEEE PDF](../ieee/main.pdf). |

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

## Lock và trạng thái final test

`6b508e119d7ae51be769bfb94e7275bc9297763764bb2edbdf460efea72bc07f`

Hưng chuyển xác nhận của cả nhóm trong cuộc trao đổi và xác nhận hình
thức này thay cho comment GitHub. Lượt chạy dùng runner khóa, giữ nguyên
source, config, môi trường và splits. Refit cùng train rồi so validation
predictions và learned state trước khi chấm test. 150/150 Main6 và 600/600
Extended30 qua kiểm từ raw scores. [Bằng chứng](heldout-verification.json).

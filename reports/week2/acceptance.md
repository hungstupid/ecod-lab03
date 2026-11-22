# Nghiệm thu tuần 2, ngày 22/11/2026

Hưng xác nhận nhóm đã nghiệm thu nội bộ phần công việc tuần 2. Xác nhận
riêng trên GitHub cho SHA của final test được theo dõi tại issue #12.

| Issue | Trạng thái | Bằng chứng và phần cần xác nhận |
| --- | --- | --- |
| #10 Khiêm | DONE | `ECODBackground` dùng train cố định. Ví dụ độc lập khớp đến 1e-12, có kiểm weights hai phía, ties và fallback. Phương pháp và review PR #14 đã đối chiếu. [Phương pháp](../../docs/ecod-background.md). |
| #11 Khang Hy | DONE | Review PR #9 và #15 có kiểm raw. CSV reproduction 250 lượt giữ checksum và giới hạn LOF/Breastw. Canonical hash kiểm LF/CRLF. IEEE đã trích đối chiếu EC-GKDE. [Handoff Hy](../../docs/issue11-control-handoff.md). |
| #12 Hưng | BLOCKED ở final test | PR #16 đã merge. Verify lại 150/150 Main6 và 600/600 Extended30, môi trường, lock và cả 5 asset sau tải/giải nén. Chờ bốn xác nhận đúng SHA. [Artifacts](artifacts.md). |
| #13 Phúc | DONE cho validation | IEEE có bảng, hình và ví dụ từ raw, phân tích tăng/giảm, giới hạn và nguồn. PDF đã build và nhóm đã nghiệm thu nội bộ theo Hưng. Bảng test sẽ cập nhật theo #12 khi có kết quả. [IEEE PDF](../ieee/main.pdf). |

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

Phúc đã đối chiếu các gói validation chính thức và gói lịch sử độc lập.
Phần [đối chứng bổ sung](control-comparison.md) ghép được 330 split và 660
vector điểm ECODPaper/ECODBackground trùng chính xác. PDF cập nhật bảng
tỷ lệ cũ, đối chứng trọng số 0,5 trên Main6 và phân tích tác dụng riêng của
chuẩn hóa nền trong cùng pipeline. Đây là kết quả bổ sung trên validation.

Lệnh test trả exit 2 vì thiếu xác nhận từ `hungstupid`, `TTKhiem`,
`nguyenkhanghy` và `phuctran33`. Chưa có thư mục test hoặc lượt test.
Mỗi người tự review rồi đăng đúng dòng dưới đây trên issue #12:

```text
APPROVE TEST 6b508e119d7ae51be769bfb94e7275bc9297763764bb2edbdf460efea72bc07f
```

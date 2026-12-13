# Đối chiếu đề Lab 03 · Option 2

Nguồn là *Lab 03: Machine Learning Research and Practical Application*, 7 trang, [bản đề trên Drive](https://drive.google.com/file/d/1Y0Y1B_FLOKMm6ZSVz_cM00twKVxI0NT-/view), SHA-256 `4857e27095dff6ffa6e347f73d94a9eb4c1321db47c7cfe87a2971a8318d643d`. Mục 3.3 cho phép đánh giá tương đương khi không thể tái lập trọn vẹn và yêu cầu ít nhất một bộ khác bài báo. AI4I đáp ứng điều kiện đó. Mục 3.4 cho phép kết quả cải tiến bất lợi nếu thiết kế và phân tích chặt chẽ.

| Tiêu chí chính thức, mục 5 | Tự đánh giá có điều kiện | Bằng chứng và phần cần bảo vệ |
|---|---:|---|
| Research Paper Understanding | 37/40 | [IEEE I–III](../reports/ieee/main.pdf) nêu venue, vấn đề, giả định, bài liên quan, công thức, ví dụ, bảng và thiết lập gốc. Cần trình bày trực tiếp tại sao hai thứ tự gộp khác nhau và chi tiết nào chưa thể xác minh. |
| Implementation and Evaluation | 18/20 | Mã nguồn riêng, 17 test, 33 snapshot, 10 mô hình, kiểm chứng điểm độc lập, ví dụ AI4I và [demo](../reports/demo.mp4). R1/R2 khác quy trình gốc. Khả năng giải thích mã của từng người cần đánh giá trực tiếp. |
| Experimental Analysis and Discussion | 37/40 | [Bảng kết quả](../reports/results.md), đối chứng, ablation, độ nhạy, mô phỏng, chi phí, lỗi theo hàng và kết quả âm. Nhiều phiên bản có quan hệ, chưa có kiểm định độc lập mới và thời gian chỉ đo một lần cho cấu hình tất định. |
| Tổng thường | **92/100** | Đây là ước lượng của người rà soát. Đề không quy định điểm con hay số điểm trừ cho từng hạn chế. |
| Bonus Model Improvement | Tối đa +10, chưa cộng | Lợi ích so với Paper đo được, nhưng cần bảo vệ tính mới của phần A/N khi so với A-only và ECOD-B. Giảng viên quyết định. |

## Kiểm chứng được bằng máy

Kiểm tra c/n hai phía, ties, phân phối đối xứng, cực trị, trọng số, PCA, hướng baseline, metric, số dòng, hash, bảng sinh từ CSV và khớp điểm khi chạy lại. [Lệnh chạy](reproducibility.md). Kết quả kiểm tra lịch sử giữ riêng theo [revision](history.md).

## Câu hỏi phản biện

- **Nhìn toàn bộ X có rò rỉ không?** Bài toán là xếp hạng chính lô đó. Nhãn bị tách khỏi tính điểm. Không dùng kết quả để tuyên bố dự đoán hàng mới. Giải thích vai trò của các tập huấn luyện, lựa chọn và đánh giá trong bài toán khái quát hóa ở IEEE IV-A.
- **R2 có phải tái lập đúng nguyên bản?** Chỉ thay hàng tính chỉ số sau khi đã có điểm. Gần tỷ lệ đánh giá công bố nhưng không xác nhận cách fit và tham chiếu của tác giả.
- **Nhóm nền tạo ra bao nhiêu lợi ích?** So với A-only, −0,0008 và +0,0025 AP trên hai suite. Mức tăng của cả phương pháp so với Paper còn chứa hiệu ứng gộp điểm và học hướng từ A.
- **Một bộ có chi phối không?** Có. Bỏ Satimage-2 vẫn còn +0,0526 và +0,0353 AP so với Paper. Trên Main6 khi bỏ bộ này, lợi thế so với PyOD đổi dấu.
- **PCA có luôn giúp không?** Cải thiện trên mô phỏng phá tương quan nhưng làm giảm AP khi ghép trên 18/30 bộ. HTRU2 và PageBlocks đã được quan sát trước.
- **Đã chứng minh tác dụng riêng của việc bỏ làm trơn chưa?** Chưa. Có chứng minh tính hữu hạn và kiểm tra xác suất. Không dùng phép so sánh chéo giao thức cũ và mới để gán nguyên nhân.

## Nộp bài

Theo mục 4, đại diện nhóm nộp ZIP theo mã nhóm, chứa mã hoặc liên kết truy cập được, báo cáo IEEE và video không quá 30 phút. [Video](../reports/demo.mp4) dùng giọng đọc tổng hợp và đầu ra thật. Nhóm cần tự giải thích được các lựa chọn. Mã, điểm và tài liệu được đóng gói cùng nhau. Nguồn dữ liệu ngoài phải tiếp tục truy cập được. Đề nêu thời hạn ít nhất hai năm cho dữ liệu lớn lưu ngoài và mức trừ 50% nếu không truy cập được dữ liệu hoặc mã. Kiểm tra tải tại một thời điểm không bảo đảm tính sẵn có trong tương lai.

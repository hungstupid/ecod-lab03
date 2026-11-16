@hungstupid Mình đã xử lý ba điểm review còn lại:

1. Đồng bộ tài liệu, bảng, citation và provenance với PR #9 commit cuối
   `018abb4` được Khiêm approve. Đã kiểm SHA-256 `trials.csv` và tính lại
   mean/sample SD/delta từ 250 dòng: cả 25 nhóm khớp bảng Hy ở ba chữ số;
   CSV sinh giữ cả số chưa làm tròn.
2. PDF/phân tích/provenance phân biệt rõ: mình đã kiểm **bảng tổng hợp từ CSV**,
   chưa tự kiểm **ROC-AUC từ raw score vectors**. Kết quả checker raw của Hy/Khiêm
   được ghi là bằng chứng phía bàn giao/reviewer, không nhận là mình tự làm.
   Đã ghi giới hạn LOF/Breastw: reproduction khác 9/10 trial, tối đa khoảng
   0.00375 AUC; validation Hưng chạy lại khác 5/120 lượt. Chưa rõ nguyên nhân,
   không quy thành lỗi thuật toán hay kết luận bảng sai; giữ nguyên kết quả gốc.
3. Bổ sung đoạn ngắn trong IEEE về thực nghiệm gốc: 30 dataset, 11 baseline,
   60% train/40% test, 10 trials, ROC-AUC/AP và phát hiện chính. Làm rõ phạm vi
   năm benchmark cộng AI4I tổng hợp mới so paper, không nhận là tái hiện đủ 30 bộ.

Source và PDF đã cập nhật. 40 tests checkout mình PASS (thêm kiểm CSV);
không mở rộng benchmark hoặc chạy lại 120/250 lượt Hưng/Khiêm đã kiểm đạt.
Phần backend docs giữ bản đã sửa đúng.

Nhờ Hưng rà source/PDF/bảng lần cuối để approve #8.
@TTKhiem @nguyenkhanghy nhờ hai bạn rà thêm đoạn tóm tắt thực nghiệm gốc và
phần ghép tương ứng trước khi nhóm chốt báo cáo. Hiện còn chờ xác nhận bản ghép;
raw-score audit riêng của Phúc vẫn là giới hạn công bố, không còn thiếu trial CSV.

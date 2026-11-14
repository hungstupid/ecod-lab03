@hungstupid Mình đã xử lý ba điểm review cuối:

1. README đã đổi sang phân công tuần 1 thực tế, có assignee/reviewer,
   issue #1–#4 và hạn bàn giao; đã bỏ câu issue/hạn sẽ tạo sau.
2. IEEE đã thay tên gọi ngắn bằng họ tên đầy đủ bốn tác giả, đối chiếu Git/profile.
   Đơn vị theo xác nhận của người dùng: Faculty of Information Technology,
   University of Science, VNU-HCM, Ho Chi Minh City, Vietnam.
3. Đã đối chiếu HEAD PR #9 mới nhất `948fc78`, cập nhật nguồn/citation/provenance.
   Cả 25 mean/SD/reference values và trial counts không đổi; script thực nghiệm
   cũng không đổi so với bản trước.

Nguồn mới báo cáo phía bàn giao đã kiểm 250 raw score files, AUC delta lớn nhất
bằng 0 và không có vấn đề. Mình đã giữ rõ đây là claim từ phía bàn giao;
Phúc chưa nhận raw artifacts để tự kiểm chứng độc lập. Giới hạn này có trong
PDF, caption bảng, phần phân tích và provenance (`raw_trials_verified_by_phuc=false`).

Bảng validation 120 lượt, split hashes và runtime đã kiểm ở cập nhật trước
được giữ nguyên. Nhờ Hưng rà PDF/bảng lần cuối để quyết định Approve PR #8;
mình chưa tự đóng issue #4 hoặc mở final test.

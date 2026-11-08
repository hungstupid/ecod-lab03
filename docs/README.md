# Lý thuyết và phương pháp

Nơi bổ sung ghi chú ECOD theo paper, ví dụ tính tay, đối chiếu PyOD và phương pháp đánh giá. Hiện chưa có phân tích chi tiết hoặc implementation.

Nhóm sẽ viết riêng hai quy trình trước khi chạy thực nghiệm:

- **Tái hiện:** nêu rõ mục tiêu tái hiện, nguồn và phiên bản tham chiếu, dữ liệu nào dùng để fit/tính thống kê/chấm điểm, cùng các khác biệt đã xác minh giữa paper và implementation.
- **Train làm tham chiếu cố định:** chỉ dùng train để fit và lập thống kê tham chiếu; giữ cố định tham chiếu khi chấm điểm các tập khác. Ghi rõ cách chia, tiền xử lý, chọn tham số và đánh giá test cuối cùng.

Không gộp hoặc coi kết quả hai quy trình là tương đương khi chưa giải thích. So sánh mô hình phải dùng cùng dữ liệu, cách chia và chỉ số trong từng quy trình. Không đưa nhãn vào detector hoặc dùng test để chọn tham số.

Ghi riêng PyOD nguyên bản, bản sát paper và cải tiến của nhóm. Sửa khác biệt giữa paper và implementation không phải ý tưởng mới. Code tái sử dụng phải trích nguồn và giữ giấy phép phù hợp.

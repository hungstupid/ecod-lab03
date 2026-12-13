# Lịch sử và đóng góp

[Bản trước khi đổi phương pháp](https://github.com/hungstupid/ecod-lab03/tree/09692d2cb6fd3ecd1103cf785421bf89e038df3f) giữ nguyên mã, báo cáo, phân tích, số liệu và hướng dẫn các tuần. Dùng `git show 09692d2:reports/README.md` để truy vết từng đợt. [Video cũ](https://drive.google.com/file/d/1F0qQ6wrvb6yq5Pcjudirg4_31UEfnBGS/view) thuộc giao thức cũ.

CSV tái lập ban đầu và SHA-256 vẫn ở [artifacts/reproduction-table4](../artifacts/reproduction-table4/). Các điểm thô bổ sung, tóm tắt và checksum gốc nằm trong [history/week4](../artifacts/history/week4/). Đường dẫn trong provenance lịch sử được hiểu theo revision gốc. Chương trình hiện hành chỉ đọc [transductive](../artifacts/transductive/).

Khi rà soát, các lệnh chia dữ liệu, phát điểm ngoài tập, ghép truy vấn và học trọng số từ tham chiếu cũ đều thuộc pipeline đã nghỉ. Tên test trong kiểm thử, tham số test_size của bộ lấy chỉ số R2, tên thuộc tính X_train trong test kiểm tra PyOD và mô tả phương pháp gốc có nghĩa khác. Bộ lọc hạng SVD dùng độ chính xác máy. Alpha của HBOS là tham số riêng của histogram. Không áp dụng hai đại lượng này cho xác suất ECDF.

## Đóng góp

| Thành viên | Phần phụ trách | Mốc bàn giao |
| --- | --- | --- |
| Tiết Trọng Khiêm (`@TTKhiem`) | Công thức, ví dụ tính tay, ECODPaper, Background và PCA. | [ECODPaper `a4b02f0`](https://github.com/hungstupid/ecod-lab03/commit/a4b02f0) · [Background #14](https://github.com/hungstupid/ecod-lab03/pull/14) · [PCA #22](https://github.com/hungstupid/ecod-lab03/pull/22) · [Khôi phục PCA #24](https://github.com/hungstupid/ecod-lab03/pull/24). |
| Nguyễn Khang Hy (`@nguyenkhanghy`) | Đối chứng, tái lập Bảng IV, bài liên quan và kiểm chứng PCA độc lập. | [PR #9, `018abb4`](https://github.com/hungstupid/ecod-lab03/pull/9) · [Mô phỏng và kiểm chứng #23](https://github.com/hungstupid/ecod-lab03/pull/23). |
| Nguyễn Đức Hưng (`@hungstupid`) | Nguồn dữ liệu, chia tập, runner, kiểm hash và quy trình tái lập. | [PR #6, `e651dea`](https://github.com/hungstupid/ecod-lab03/pull/6) · [Runner và artifacts tuần 3 #25](https://github.com/hungstupid/ecod-lab03/pull/25). |
| Trần Thiên Phúc (`@phuctran33`) | Metrics, reader, bảng, biểu đồ, ví dụ lỗi, pilot và kiểm chéo. Biên tập phần đối chiếu thiết lập gốc của paper trong bản IEEE tích hợp. | [Đánh giá tuần 1 #8, `a119ef5`](https://github.com/hungstupid/ecod-lab03/pull/8) · [Rà tuần 3 và IEEE #26, `3ebd94b`](https://github.com/hungstupid/ecod-lab03/pull/26). |

[Thông tin tác giả và đơn vị](../reports/ieee/authors.md) · [Audit tích hợp #27](https://github.com/hungstupid/ecod-lab03/pull/27) · [Bản IEEE tiếng Việt #28](https://github.com/hungstupid/ecod-lab03/pull/28).

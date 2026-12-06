# Lịch sử và đóng góp

## Báo cáo và bản rà

Các revision dưới đây giữ đường dẫn gốc. Có thể đọc từng file bằng `git show REVISION:PATH` hoặc tải mã nguồn của revision để chạy lại hướng dẫn cùng thời điểm.

| Tư liệu | Revision và đường dẫn |
| --- | --- |
| Demo tổng hợp và validation tuần 1 | [Snapshot `8e6e161`](https://github.com/hungstupid/ecod-lab03/tree/8e6e161e6b44b8c6311b2d94513f0de95736c866) chứa `reports/demo-validation/`, `reports/demo-analysis.md`, `reports/week1-validation/`, `reports/week1-handoff.md`, `reports/runtime-update.csv` và các proof tích hợp `docs/hung-integration.md`, `docs/integration-check-hung-head.json`, `docs/pr8-main-integration-check.json`. |
| IEEE tuần 2 và tuần 3 | [Nguồn và bảng cũ tại `8e6e161`](https://github.com/hungstupid/ecod-lab03/tree/8e6e161e6b44b8c6311b2d94513f0de95736c866/reports/ieee) chứa `generate_week2.py`, các đầu ra `week2-*`, `week3-*` và cách build đúng phiên bản. [Rà tuần 2 và rubric lịch sử](https://github.com/hungstupid/ecod-lab03/tree/8e6e161e6b44b8c6311b2d94513f0de95736c866/reports/week2). |
| Video bản rà tuần 3 | [MP4](https://github.com/hungstupid/ecod-lab03/blob/8e6e161e6b44b8c6311b2d94513f0de95736c866/reports/week3/week3-review.mp4) và [dàn ý bản rà](https://github.com/hungstupid/ecod-lab03/blob/8e6e161e6b44b8c6311b2d94513f0de95736c866/reports/week3/video-checklist.md) tại `8e6e161`. Đây là tư liệu nội bộ của tuần 3. |
| Phần viết dữ liệu và setup | [Các bản bàn giao tại `78b511f`](https://github.com/hungstupid/ecod-lab03/tree/78b511f308946d1174405f99cc219b669d3225f2/reports/sources) và [experimental setup tuần 1](https://github.com/hungstupid/ecod-lab03/blob/78b511f308946d1174405f99cc219b669d3225f2/reports/experimental-setup.md). Hướng dẫn hiện hành nằm ở [nguồn dữ liệu](../data/README.md) và [pipeline](week2-handoff.md#luồng-từ-dữ-liệu-đến-bảng). |
| Rà nghiệm thu và kiểm kê | [Hồ sơ tại `78b511f`](https://github.com/hungstupid/ecod-lab03/tree/78b511f308946d1174405f99cc219b669d3225f2/reports/audit) chứa `submission-readiness.md`, `issue20-acceptance.md`, `file-inventory.csv` và bảng rà IEEE chi tiết. [Đối chiếu đề đang dùng](../reports/audit/ieee-final-review.md). |

`experiments/week2-dependencies.json` ghi hash tại `source_revision` của
từng mục và hash sau tích hợp tại [`37f6b1f`](https://github.com/hungstupid/ecod-lab03/commit/37f6b1f709268174c5cf2e0202b14a24a0a7ef13).
Các tên cũ của phần tái lập Bảng IV còn trong [snapshot tuần 1](https://github.com/hungstupid/ecod-lab03/tree/8e6e161e6b44b8c6311b2d94513f0de95736c866/reports/sources).
Ba tệp đó giữ nguyên bản Git tại [ghi chú tái lập](reproduction-table4.md) và
[CSV cùng checksum](../artifacts/reproduction-table4/). [Kiểm chứng theo revision](reproducibility.md).

## Đóng góp

| Thành viên | Phần phụ trách | Mốc bàn giao |
| --- | --- | --- |
| Tiết Trọng Khiêm (`@TTKhiem`) | Công thức, ví dụ tính tay, ECODPaper, Background và PCA. | [ECODPaper `a4b02f0`](https://github.com/hungstupid/ecod-lab03/commit/a4b02f0) · [Background #14](https://github.com/hungstupid/ecod-lab03/pull/14) · [PCA #22](https://github.com/hungstupid/ecod-lab03/pull/22) · [Khôi phục PCA #24](https://github.com/hungstupid/ecod-lab03/pull/24). |
| Nguyễn Khang Hy (`@nguyenkhanghy`) | Đối chứng, tái lập Bảng IV, bài liên quan và kiểm chứng PCA độc lập. | [PR #9, `018abb4`](https://github.com/hungstupid/ecod-lab03/pull/9) · [Mô phỏng và kiểm chứng #23](https://github.com/hungstupid/ecod-lab03/pull/23). |
| Nguyễn Đức Hưng (`@hungstupid`) | Nguồn dữ liệu, chia tập, runner, kiểm hash và quy trình tái lập. | [PR #6, `e651dea`](https://github.com/hungstupid/ecod-lab03/pull/6) · [Runner và artifacts tuần 3 #25](https://github.com/hungstupid/ecod-lab03/pull/25). |
| Trần Thiên Phúc (`@phuctran33`) | Metrics, reader, bảng, biểu đồ, ví dụ lỗi, pilot và kiểm chéo. Biên tập phần đối chiếu thiết lập gốc của paper trong bản IEEE tích hợp. | [Đánh giá tuần 1 #8, `a119ef5`](https://github.com/hungstupid/ecod-lab03/pull/8) · [Rà tuần 3 và IEEE #26, `3ebd94b`](https://github.com/hungstupid/ecod-lab03/pull/26). |

[Thông tin tác giả và đơn vị](../reports/ieee/authors.md) · [Audit tích hợp #27](https://github.com/hungstupid/ecod-lab03/pull/27) · [Bản IEEE tiếng Việt #28](https://github.com/hungstupid/ecod-lab03/pull/28).

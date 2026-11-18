# Báo cáo

Mỗi thành viên viết phần mình phụ trách; người 4 tổng hợp và ghép báo cáo.

- [Experimental Setup — Hưng](experimental-setup.md): nguồn dữ liệu, chia tập,
  tiền xử lý học từ train, runner validation và dependency còn chờ (Refs #3).
- [Bằng chứng kiểm tra 120 lượt thật của Hưng](../docs/validation-check.json):
  đủ backend/tham số/timing và reader Phúc đọc được 24 nhóm, chưa chấm test.
- Metrics PR #8 vẫn chưa merge. Phúc phụ trách phân tích/bảng/IEEE và review
  bản cập nhật; không tự đánh dấu phối hợp hoàn thành.

Phần lý thuyết ECOD, trích dẫn xuất bản, công thức, ví dụ tính tay và đối chiếu
PyOD được chuẩn bị tại [`docs/ecod-paper.md`](../docs/ecod-paper.md), phù hợp
đưa vào báo cáo tuần 1. Phần lý thuyết đó tách khỏi lượt validation mới của Hưng
và phần phân tích do Phúc phụ trách.

Khi tổng hợp kết quả, ghi rõ mỗi bảng dùng PyOD, quy trình tái hiện theo lô
dữ liệu hay dùng tập huấn luyện làm tham chiếu cố định; nêu cách chia và chỉ số đánh giá.
Không trình bày điểm từ hai quy trình như kết quả tương đương.

## ECODPaper — tuần 1

- [x] Lệnh kiểm tra trong [`tests/README.md`](../tests/README.md) chạy hết, không có lỗi.
- [x] Ví dụ tính tay 8 × 2 cho điểm hàng cuối xấp xỉ `4.1588830833596715`.
- [x] Tài liệu nêu nguồn và xuất bản, công thức, giới hạn, khác biệt với PyOD,
      giá trị trùng, cột hằng/độ lệch 0 và cách chấm ngoài khoảng tham chiếu.
- [x] Hai quy trình được gọi riêng: khớp và chấm trên cùng lô dữ liệu, hoặc
      khớp một lần trên tập huấn luyện rồi chấm các tập khác.
- [ ] Khang Hy và Hưng đã thống nhất cách gọi `ECODPaper` trước khi ghép vào
      chương trình thực nghiệm chung.

## ECODBackground — tuần 2

Phần chạy được nằm trong
[`ECODBackground`](../src/ecod_lab/models/ecod_background.py); phần phương pháp
và API ở [`docs/ecod-background.md`](../docs/ecod-background.md), ví dụ tính
tay từng bước ở [`docs/ecod-background-example.md`](../docs/ecod-background-example.md).
`ECODPaper` vẫn giữ riêng để đối chiếu.

- [x] Làm trơn `(count+1)/(n+1)`, tạo A/N từ train không có nhãn thật, tính
      alpha và trọng số có epsilon theo tài liệu phương pháp của nhóm.
- [x] Phân biệt `train` cố định và `train_query`; học trọng số chỉ từ train,
      không cập nhật trọng số bằng query. Có API `fit`, `decision_function`,
      `params`, `get_params`, `decision_scores_` và `explain`.
- [x] Ví dụ 10 × 2 không đơn điệu, có giá trị trùng và hòa ngưỡng; tính cả
      skewness, số đếm, xác suất, điểm mồi, phân vị, A/N, trung bình, alpha,
      trọng số, đóng góp từng cột, điểm cuối và query vượt train.
- [x] Kiểm chứng độc lập và unit test xử lý cột hằng khác 0, skew bằng/gần 0,
      trọng số phải, nhóm nhỏ/rỗng, điểm hòa ngưỡng nhiều feature và query có
      trọng số khác 0.5 ở chế độ `train_query`.
- [x] Kiểm tra sklearn clone khi scikit-learn có sẵn; đây là dependency tùy chọn.
- [ ] Khang Hy kiểm tra chéo model hiệu chỉnh và ví dụ mới.
- [ ] Hưng xác nhận API/cấu hình tham chiếu và ghép vào runner chung.

Đây là bàn giao thuật toán/ví dụ, chưa phải kết quả benchmark 6 bộ hoặc 30 mục.
Không dùng số benchmark trong PDF như số đã chạy bằng code mới. Bản phương
pháp có thể dùng để Phúc ghép báo cáo; còn cần nhận góp ý và hoàn thiện phần
viết. Mỗi bảng thực nghiệm phải ghi rõ model, chế độ ECDF, nguồn
split, cấu hình và metric; không xem chênh lệch protocol là hiệu quả công thức.

Lệnh và đầu ra mong đợi ở [`tests/README.md`](../tests/README.md). Kiểm tra
cục bộ bằng Python 3.12.6/NumPy 2.5.4/scikit-learn 1.9.1: 19 test mới đạt,
tổng 27 test ECOD và toàn bộ 33 test hiện có đều đạt. Script tính độc lập khớp các giá trị
trung gian/điểm cuối ở sai số tuyệt đối `1e-12`; compile/import, các liên kết
tương đối và `git diff --check` đều đã được kiểm tra.

# Bàn giao Phúc — cập nhật 14/11/2026 cho phản hồi PR #8

Branch của Phúc: `feat/week1-evaluation-report`; [PR #8](https://github.com/hungstupid/ecod-lab03/pull/8),
[issue #4](https://github.com/hungstupid/ecod-lab03/issues/4). Reviewer Hưng
`@hungstupid`; hạn nghiệm thu 15/11/2026, 20:00 Việt Nam.

## Đã xử lý phản hồi Hưng

| Yêu cầu | Kết quả và bằng chứng |
|---|---|
| Kiểm lại HEAD mới PR #6 | Dùng native runner `e651deaa9d041e01d7760036e571696657ed4c19` trong worktree tạm ngoài workspace; không sửa nhánh Hưng |
| Schema, metric, split và bảng vẫn khớp | 120 lượt complete; 120 vector điểm/AP/AUC khớp lần trước, max delta=0; 30 portable split IDs khớp proof của Hưng |
| Đối chiếu AP/AUC/runtime | 24 nhóm × 5 seed, từng ô mean/SD metric và thời gian khớp raw runs mới; thời gian đo mới không nhận là bằng lượt cũ/macOS |
| Đồng bộ config/docs | `experiments/validation.json` cùng nội dung với Hưng; bỏ config trùng và patch cũ, cập nhật lệnh chạy và trạng thái |
| Ghép bàn giao Khang Hy | Đã đối chiếu HEAD PR #9 `948fc7877df5acf1093c68717d1c6a3ea3957f97`; 25 mean/SD/trial counts không đổi; claim kiểm raw của tác giả được giữ riêng, Phúc chưa kiểm chứng độc lập |
| Rà IEEE/contribution/pending | Ghép rõ nguồn cả bốn người, thêm bảng tương đương và giới hạn dữ liệu lặp; không còn ghi phần tái hiện chưa bàn giao |

Reader giữ requested/effective parameters, backend thực, portable content hash,
tên/thứ tự đặc trưng; kiểm `metrics.json` và `fit_plus_score`. Complete run thiếu
metric hoặc số đo không khớp bị từ chối. Ngưỡng train95 chỉ dùng phân tích lỗi.

## Sản phẩm

- [Bảng/hình validation cập nhật](week1-validation/summary.md),
  [phân tích](validation-analysis.md), [24 ví dụ thật](week1-cases/cases.md).
- [Proof integration](../docs/integration-check-hung-head.json),
  [runtime cũ/mới](runtime-update.csv), [cách tái lập](../docs/hung-integration.md).
- [Phần Khang Hy đã ghép](reproduction-analysis.md),
  [nguồn có attribution](sources/README.md),
  [bảng tương đương tự nhập](reproduction-table4/reported-comparison.csv).
- [PDF IEEE](ieee/main.pdf), [source/Overleaf](ieee/README.md).

## Xác minh và môi trường

37 tests trên checkout Phúc và 56 tests trong checkout tích hợp PASS ở lần
kiểm tra cập nhật. Verifier Hưng đã kiểm đủ nguồn/hash/ID/nhãn/X validation,
preprocessing, backend, timing và metric của 120 NPZ; final test không được
transform hoặc chấm. Test canonical split/content bảo vệ việc đối chiếu khác OS.

Môi trường thực tế: CPython 3.11.7, NumPy 2.3.5, SciPy 1.17.1,
scikit-learn 1.8.0, Matplotlib 3.10.8, Windows x64; HBOS NumPy.
Metadata ghi HEAD e651dea + dirty flag đúng vì evaluation Phúc chỉ ghép trong
worktree thử; metric source có hash được đối chiếu với commit a119ef5.
Peer raw outputs macOS của Hưng không có tại máy này, nên không nhận là đã
so trực tiếp vector/timing macOS. Đối chiếu cross-platform dùng proof 30 content hashes.

Raw outputs mới ở `results/week1-e651dea-raw`, dữ liệu/split ở `data/`, đều
không commit. Chỉ bảng/hình/proof và phần viết đã chọn được đưa vào Git.
37/56 là kiểm tra code; 250 reproduction trials là số Khang Hy báo cáo, không
nhận là lượt chạy hay kiểm chứng độc lập của Phúc.

## Còn chờ để nghiệm thu cả nhóm

- Hưng review bảng, preprocessing/thiết lập và PDF đã cập nhật để xác nhận.
- Nhận `trials.csv`/score artifacts của Khang Hy nếu cần kiểm chứng lại 250 trials;
  hiện báo cáo chỉ dùng số liệu bàn giao với giới hạn precision và provenance rõ.
- Cả nhóm rà tên/đơn vị, trích dẫn và nội dung ghép cuối trước khi chốt tuần.

## Chốt phản hồi tiếp theo của Hưng

- README đổi thành phân công tuần 1 thực tế, có issue #1–#4, assignee/reviewer
  và hạn bàn giao; đã bỏ câu thông tin issue sẽ tạo sau.
- IEEE có họ tên đầy đủ không dấu của cả bốn người theo Git/profile; đơn vị
  Faculty of Information Technology, University of Science, VNU-HCM,
  Ho Chi Minh City, Vietnam theo người dùng xác nhận. Xem `ieee/authors.md`.
- Nguồn reproduction/citation/provenance được ghim HEAD PR #9 `948fc78`.
  Source mới có báo cáo kiểm 250 raw files; không nhận claim đó là Phúc tự
  kiểm. Raw artifacts vẫn chưa được bàn giao tại checkout này.
- Còn chờ Hưng rà PDF/bảng lần cuối để quyết định Approve PR #8; chưa tự đóng issue.

Không tự approve/merge PR của người khác, đóng issue #3/#4, thử cải tiến tuần 2,
quay video hoặc mở final test trong lần cập nhật này.

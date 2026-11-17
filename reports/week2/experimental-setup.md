# Experimental Setup — phần Hưng, tuần 2

Phạm vi: validation theo tham chiếu train cố định; [6 bộ chính](main6.md) và [30 entry mở rộng](extended30.md) là hai bảng riêng. Kết quả reproduction và LOF sensitivity tuần 1 giữ nguyên tại các tài liệu/artifact cũ; không dùng chúng như lượt mới. Test dự trữ chưa chấm.

## Dữ liệu và chia tập

Sáu bộ chính: Breastw, Cardio, Mammography, Satimage-2, Ionosphere, AI4I; giữ nguyên raw checksum, row IDs và 30 file split tuần 1. Test stratified 20%, random_state=2026. Trên 80% còn lại, train/validation 3:1, stratified, seed 0–4: tổng thể xấp xỉ 60%/20%/20%, số nguyên theo sklearn. AI4I dùng đúng air temperature, process temperature, rotational speed, torque, tool wear; Machine failure chỉ là y. ID, product ID, type và các nguyên nhân hỏng không vào X. Thông tin nguồn/kiểm kê bộ 6 tại [data/README.md](../../data/README.md).

Không tìm thấy manifest 30 entry đã chốt trong các nguồn repo truy cập được; đã dựng [manifest](../../experiments/extended30-manifest.json) từ Bảng I, khóa seed 0–9 trước benchmark. Mỗi entry có version/URL/raw+member/content checksum/nhãn/mapping. [Bảng nguồn](datasets.md) nêu bốn mismatch kích thước và cap Shuttle; không khẳng định tái hiện chính xác file của paper. Áp dụng cùng 20% test seed2026, train/validation 3:1 trên phần còn lại cho mọi model của entry. DAMI có chuẩn hóa ngoài dự án trước chia tập: giới hạn nguồn được công khai, không gọi tất cả biến đổi là train-only.

Median imputation, loại cột hằng và StandardScaler của dự án chỉ fit X_train, rồi transform validation/test bằng trạng thái đó. y tách riêng, chỉ dùng stratification và metric. Saved splits có vị trí partition lẫn ID dòng nguồn; kiểm tra không giao train/validation/test, row IDs/labels/X_validation giống giữa model. A/N là nhóm suy ra từ điểm train, không phải nhãn thật. Train weights cố định khi chấm query.

## Đối chứng và hằng số

ECODPaper là bản sát paper đã có, **không gọi là PyOD**. Ba bản bắt buộc: ECODPaper, ecod-ratio-A (tỷ lệ cũ), ecod-background-train (hiệu chỉnh nền). Bộ 6 thêm IsolationForest, novelty LOF, HBOS NumPy và ablation tối thiểu ecod-neutral; 6×5×7=210 lượt. Bộ mở rộng 30×10×3=900 lượt. Cấu hình chính xác ở [main6](../../experiments/week2-main6.json), [extended30](../../experiments/week2-extended30.json); backend thực tế được kiểm lại sau fit.

A-only và background cùng lớp pipeline của Khiêm: ECDF smoothing `(count+1)/(n+1)`; seed theo gamma (gamma=0: L+R, gamma≠0: max(L,R)); quantile 0.9 linear, ties `>=`; cùng A/N, epsilon 1e-12, fallback 1/2 nếu |A|<2 hoặc |N|<3. Điểm cuối cộng theo feature `wL*L+wR*R` và wR=1−wL. Gọi mA_L/mA_R và mN_L/mN_R là mean điểm −log ở mỗi nhóm:

- A-only: `wL=(mA_L+eps)/(mA_L+mA_R+2eps)`.
- Background: `aL=(mA_L+eps)/(mN_L+eps)`, tương tự aR; `wL=aL/(aL+aR)` (source dùng tích chéo tương đương để ổn định).
- Neutral: cùng smoothing/pipeline, cố định wL=wR=1/2; giúp đọc tác động tổng thể của trọng số, không tối ưu trên validation/test.

Chỉ A-only và background khác công thức trọng số; verifier kiểm seed scores và masks bằng nhau từng run. So background với ECODPaper bao gồm khác biệt smoothing/seed aggregation/score aggregation, **không quy toàn bộ chênh lệch cho N**. Scalar hand test độc lập tính ECDF, A=[1,5], trọng số và query ngoài khoảng train; không dùng helper implementation tạo đáp án.

IsolationForest giữ 100 cây, max_samples auto, random_state=seed; LOF giữ n_neighbors=20/novelty/default leaf_size; HBOS NumPy giữ n_bins=10, alpha=.1, tol=.5. Không chọn leaf_size, thứ tự dòng hoặc tie theo nhãn để nâng AUC. Bằng chứng LOF/Breastw nhạy khoảng cách/neighbor của tuần 1 còn nguyên; không thay lịch sử hoặc gán khác biệt phiên bản thư viện là cải tiến thuật toán.

## Đánh giá và artifact

Mỗi run lưu config/seed/requested+effective params/backend/code/environment/source hashes, fit/score/fit+score timings, preprocessing time, row IDs/split và content hashes; NPZ chứa raw scores, oriented scores (cao=bất thường), y_true, X_validation. Model trọng số có seed/masksA/N, group means/counts/fallback/threshold/weights/training IDs và checksum. Full matrix sinh từ config; lỗi giữ rõ, không bỏ seed. AP/ROC-AUC tính lại từ raw bằng API của Phúc; không tính AP gộp nhiều dataset. Bảng per-dataset mean và **sample SD (ddof=1)**; macro là trung bình mean dataset, mỗi entry trọng số bằng nhau. Lượt/test trạng thái riêng, không có số giả.

Kết quả bộ 6: background macro AP .597003/AUC .880451, ratio .599463/.886303. Background giảm AP trên 4/6 và AUC trên 5/6 so ratio. Bộ 30: background .573747/.820820, ratio .572567/.821837; AP tăng/hòa/giảm 14/3/13, AUC 16/4/10. Các bảng chi tiết giữ cả ca âm. Không khẳng định thắng phổ quát hay có ý nghĩa thống kê; 30 entry còn có tên nguồn liên quan/trùng nhau và không là 30 mẫu độc lập.

## Khóa và giới hạn

[Lock](../../experiments/week2-lock.json) có code/config/data/splits/reference/fit rule và timestamp trước test. Refit lại 60% train cũ, tái tạo validation predictions/weights rồi mới chấm cùng test cố định; không refit train+validation. Mỗi actor Hưng/Khiêm/Hy/Phúc xác nhận SHA trước khi runner mở test. Hiện **0 lượt test** do thiếu xác nhận. Tham số/config không chọn lại dựa vào test. Khác môi trường/source cần validation/lock/xác nhận mới.

Kết quả chính chạy trên Python 3.14.0/macOS arm64; venv sạch đã tái lập đúng mọi vector scores của 210 lượt bộ 6, max |delta|=0. Bộ 30 chính đã verify 900 lượt nhưng chưa rerun toàn bộ ở máy Phúc. Quyền repo của Phúc kiểm được là write; việc Phúc trực tiếp tải/chạy/approve còn chờ, không thay bằng xác nhận của Hưng.

## Snapshot v2 và nghiệm thu

Verifier Hy cập nhật tới `5ffedd6`; source hashes chuẩn LF, raw artifacts vẫn hash byte. Cả hai suite chạy mới sau đổi fingerprint, score/state của 1110 lượt khớp v1 tuyệt đối; không sửa số lịch sử. Venv mới + checkout CRLF: 98 tests, hand example và main6 210/210 PASS; extended30 verify read-only 900/900 PASS. Chưa chạy Windows và chưa có nghiệm thu Phúc. [Acceptance](acceptance.md) phân biệt điều kiện kỹ thuật đã đạt và phần con người/test còn pending.

# Hưng — bàn giao tuần 2, issue #12

Validation đã hoàn thành: **210/210 lượt bộ 6**, **900/900 lượt bộ 30**, không lỗi/mất lượt. Chưa chấm test. Xem [bộ 6](../reports/week2/main6.md), [bộ 30](../reports/week2/extended30.md), [nguồn dữ liệu](../reports/week2/datasets.md), [Experimental Setup](../reports/week2/experimental-setup.md) và [artifacts](../reports/week2/artifacts.md). Các CSV, proof và raw artifacts cho phép Phúc truy số; đây là bàn giao kỹ thuật của Hưng, chưa thay xác nhận nghiệm thu của Phúc hoặc báo cáo IEEE của nhóm.

## Tích hợp và attribution

Nhánh `feat/hung-week2-benchmarks` bắt đầu từ main `0045bfd392ee0d66c705da77e8819ccf5cd45b33`. Phần import dùng đúng blob đã commit, hash từng file tại [week2-dependencies.json](../experiments/week2-dependencies.json):

- Phúc, PR #8, `2e9833ec29abee12637711f1f08ac207bf5c53c1`: evaluation/metrics và test liên quan; chỉ lấy nguồn báo cáo cần cho test, không làm lại toàn bộ IEEE.
- Khiêm, PR #14, `3b7534174d63b7f7efc7647cf0ac3f3ba397b7cc`: ECODBackground, tài liệu, test và ví dụ độc lập.
- Hy, PR #15, `c0cdfb642e8a26ffa0baf2bd5d97645040bc4b3b`: config/provenance/verifier issue #11 và test. Không gán kết quả 150 lượt lịch sử cho lần chạy mới.
- Hưng: tích hợp runner, manifest/loader 30 mục, đối chứng A-only/neutral nhỏ, thu trạng thái nhóm/trọng số, verification, lock/test guard và bàn giao.

Không thay thuật toán ECODPaper/ECODBackground của đồng đội. Không push nhánh đồng đội, merge PR/main, đóng issue hoặc gửi comment/message GitHub. API validation tuần 1 vẫn giữ guard chưa chấm test; seed 5–9 dùng verifier tuần 2 riêng thay vì nới guard của reader tuần 1.

Mã Python thực thi đúng commit `9ee5230e6b7b47cbd30e63385b6dae3f4472d5b7`, fingerprint `53bb9736474bb820ce727469d0ef5bb5e13b94ca1a0a503feb7bab42f11cd572`. Cờ dirty của run chính do có tài liệu bàn giao chưa commit; đã đối chiếu toàn bộ Python nguồn với blob commit, không thay hash để ép pass. Các commit tài liệu sau có cùng fingerprint. Kết quả ban đầu ở `32116c9` giữ riêng; sửa canonical path trên macOS rồi chạy lại toàn bộ hai suite vào thư mục mới, không ghi đè artifact cũ.

## Môi trường mới và chạy lại

Đã kiểm tra Python 3.14.0 trên macOS 14.6.1 arm64, venv cài mới từ PyPI, không dùng system-site-packages. Phiên bản đúng tại [requirements-week2.lock](../requirements-week2.lock): NumPy 2.3.5, SciPy 1.18.1, scikit-learn 1.9.1, Matplotlib 3.11.2, joblib 1.6.0, threadpoolctl 3.7.0; không cần PyOD cho các config này. Chưa kiểm chứng Windows hoặc Python khác.

Chạy tại root checkout, bash/zsh:

```bash
python3 -m venv .venv-week2
source .venv-week2/bin/activate
python -m pip install -r requirements-week2.lock
export PYTHONPATH=src
python -m ecod_lab.data.prepare --download
python -m unittest discover -s tests -q
python -m compileall -q src experiments tests
python tests/ecod_background_example.py
python experiments/week2.py run --config experiments/week2-main6.json --output results/week2-main6-rerun --download
python experiments/week2.py verify --input results/week2-main6-rerun
python experiments/week2.py run --config experiments/week2-extended30.json --output results/week2-extended30-rerun --download
python experiments/week2.py verify --input results/week2-extended30-rerun
```

Trên máy macOS đã kiểm tra, Python.org chưa tìm thấy CA mặc định khi tải HTTPS. Đã tải thành công cả sáu bộ với `export SSL_CERT_FILE=/etc/ssl/cert.pem` (bundle CA hệ thống có sẵn), TLS vẫn kiểm chứng. Chỉ đặt biến này nếu bundle tồn tại và gặp lỗi `CERTIFICATE_VERIFY_FAILED`; không tắt xác minh TLS. Dữ liệu tải mới và toàn bộ 30 split content hash khớp bản chính.

PowerShell: tạo venv bằng `python -m venv .venv-week2`, dùng `& .\.venv-week2\Scripts\python.exe -m pip install -r requirements-week2.lock`, đặt `$env:PYTHONPATH="src"`; các lệnh sau thay `python` bằng `& .\.venv-week2\Scripts\python.exe`. Không cần đổi execution policy để activate.

`prepare` tải/kiểm hash sáu bộ và sinh đúng splits tuần 1. Runner extended tải archive nguồn theo URL/checksum trong manifest; có thể mất thời gian khi tải DAMI lần đầu. Mỗi output phải là thư mục mới. Runner ghi summary từng fold để bàn giao từng phần; lượt lỗi vẫn có run.json/error. `verify` tính lại AP/AUC và **sinh lại** `per_run.csv`, `summary.csv`, `summary.json`, proof từ raw scores. Bảng gồm mean/sample SD theo seed mỗi dataset, macro của mean từng dataset, tăng/hòa/giảm; không nhập số tay hoặc gộp dòng nhiều bộ.

Checkout + venv mới đã chạy 93 unittest, ví dụ tính tay kiểm mọi điểm trung gian và toàn bộ bộ 6: 210/210; đối chiếu 210 raw score vectors với bản chính, sai khác tuyệt đối lớn nhất 0. Bằng chứng ở [fresh-checkout.json](../reports/week2/fresh-checkout.json). Chưa có lượt chạy lại toàn bộ bộ 30 trong venv mới; bộ 30 chính đã qua verification 900/900. Không nhận là Phúc đã chạy/approve.

## Khóa cấu hình và đường test riêng

[week2-lock.json](../experiments/week2-lock.json) khóa code hashes, môi trường, run/config/expected matrix/data/splits manifests và proof; có thời điểm trước test. Suite được unpack tại đúng đường dẫn tương đối `results/week2-main6-final` và `results/week2-extended30-final`.

Lock hiện tại yêu cầu mỗi thành viên Hưng, Khiêm, Hy và Phúc xác nhận đúng SHA trong issue #12. Runner đọc tác giả comment thực từ GitHub; không nhận file tự khai làm xác nhận. Quy tắc cụ thể là body đúng `APPROVE TEST <lock_sha256>`. Hiện không có xác nhận; **lệnh test đã được thử và bị chặn trước tải/chấm test, không tạo thư mục test**. Hưng không tự đăng xác nhận thay nhóm.

```bash
# Kiểm raw artifact đã khóa mà không sửa proof/timestamp:
python -c 'from pathlib import Path; from experiments.week2 import verify; verify(Path("results/week2-main6-final"), Path("data"), persist=False); verify(Path("results/week2-extended30-final"), Path("data"), persist=False)'
# Chỉ chạy sau khi đủ xác nhận live cho đúng lock (cần gh đã login):
python experiments/week2.py test --lock experiments/week2-lock.json --output results/week2-test
```

Không chạy `verify` dạng CLI trên gói đã khóa: nó sinh proof mới và làm hash trong lock thay đổi. Với một lần chạy validation mới, tạo **lock mới**, không sửa đè lock cũ:

```bash
python experiments/week2.py lock --input results/week2-main6-rerun results/week2-extended30-rerun --output results/week2-lock-rerun.json
```

Lock mới phải được nhóm xác nhận SHA riêng. Sau đủ xác nhận và đúng môi trường, test refit **chính 60% train cũ**, tái tạo predictions validation và weights đã lưu trước khi chấm test; không gộp train+validation. Trạng thái test lưu riêng `test_scores.npz`, protocol khác, không trộn bảng validation. Năm/mười model cùng chấm một tập test cố định, không phải năm/mười test độc lập. Không dùng test để chọn công thức, tham số, seed hay preprocessing.

## Còn chờ

Xác nhận lock từ bốn thành viên; sau đó mới đánh giá test và bàn giao bảng test riêng. Phúc cần kiểm quyền đọc artifacts, chạy lại độc lập và review snapshot; nhóm cần nghiệm thu phối hợp. Các điều kiện này chưa được đánh dấu hoàn thành. Video thuộc tuần 3.

SHA lock hiện tại: `c21380101d5c9dd64cbfec44eaa852760bc1e4bff1b28f96c3c0b1d9235f11de`.

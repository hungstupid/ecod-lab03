# Bàn giao tuần 3 · Issue #20

ECODPaper chấm điểm từ ba cách gộp đuôi ECDF. ECODBackground học trọng
số hai đuôi từ train. Biến thể PCA của Khiêm ghép hai điểm ECODBackground,
một trên các cột gốc và một trên các trục PCA còn hạng số. Công thức là
`0.5 × (S_gốc/d) + 0.5 × (S_PCA/r)`. [Phương pháp của Khiêm](ecod-background-pca.md).

[Issue #20](https://github.com/hungstupid/ecod-lab03/issues/20) chạy với mã PCA tại
`f0cb6f2f465fcffabd7ef2cd82d06eab6abddf05` trong checkout lịch sử `7a1ff16`. SHA-256 chuẩn LF là
`a0358b3eb281ba8141bb33a19e7c275ca9470f51ef0980c57a93d0264f40f1c1`. Khi chạy cùng gói đối chứng khóa, runner còn kiểm hash
của file export đã phục hồi vì file này thêm PCA vào package. Phần cài đặt
và hash của các mô hình đối chứng khớp lock tuần 2.

PR #24 khôi phục nguyên nội dung đã merge ở `7d57268`. Benchmark tuần 3
chấm mỗi validation fold trong một batch để đối chiếu với lịch sử. Tính
nhất quán theo batch được kiểm riêng bằng regression. Benchmark đã được
tích hợp vào main qua PR #25. [Nghiệm thu Issue #20 và kiểm chéo tại `78b511f`](https://github.com/hungstupid/ecod-lab03/blob/78b511f308946d1174405f99cc219b669d3225f2/reports/audit/issue20-acceptance.md).

Main6 dùng 6 bộ × 5 seed × 6 phương pháp. Extended30 dùng 30 entry × 10 seed
× 3 phương pháp. Cả hai kế thừa split, preprocessing và đối chứng từ tuần 2.
AP là chỉ số chính, ROC-AUC bổ sung. Main6 đã được xem trong pilot phát triển.
Held-out tuần 2 là phép đánh giá riêng. Runner tuần 3 chỉ chấm validation.
[Held-out tuần 2](../reports/week2/heldout-artifacts.md).

## Cài đặt và chạy một split

Các lệnh trong tài liệu này dùng Python 3.14.0 và source bàn giao `7a1ff16`.
Tạo worktree bằng `git worktree add --detach ../ecod-week3-frozen 7a1ff16`, rồi
chạy từ gốc worktree hoặc gốc ZIP mã nguồn của release bên dưới. Môi trường
đã dùng là macOS 14.6.1 arm64. Với source hiện hành, dùng quy trình chạy
mới ở [hướng dẫn tái lập](reproducibility.md#demo-và-benchmark-mới).

```bash
python3.14 -m venv .venv-week3
source .venv-week3/bin/activate
python -m pip install -r requirements-week2.lock
python -m pip check
export PYTHONPATH=src
python -m unittest discover -s tests -q
python -m compileall -q src experiments tests
python -m ecod_lab.data.prepare --download
```

```bash
python experiments/issue20_benchmark.py run --suite main6 \
  --dataset ai4i --seed 0 --output results/week3-demo-ai4i-seed0
python experiments/issue20_benchmark.py verify --suite main6 \
  --output results/week3-demo-ai4i-seed0
```

Lệnh demo fit sáu model trên train, rồi chấm validation. Output phải là
đường dẫn mới. Nguồn tải dữ liệu và cách cấu hình TLS khi cần có ở phần
chuẩn bị dữ liệu. [Bàn giao tuần 2](week2-handoff.md#kiểm-chứng-từ-checkout-sạch).

## Chạy hai bộ validation

Để tái dùng đối chứng, tải và giải nén hai gói validation tuần 2.
Việc tái dùng đòi hỏi đúng Python, gói thư viện, OS/kiến trúc và biến môi
trường luồng theo lock. Runner đối chiếu hash nguồn, backend, split,
preprocessing và proof từng run. [Gói validation tuần 2](../reports/week2/artifacts.md).

```bash
python experiments/issue20_benchmark.py run --suite main6 \
  --output results/week3-pca-fixed-main6 \
  --reuse-week2 results/week2-background-main6-20261122
python experiments/issue20_benchmark.py run --suite extended30 --download \
  --output results/week3-pca-fixed-extended30 \
  --reuse-week2 results/week2-background-extended30-20261122
```

Bỏ `--reuse-week2` để fit lại đối chứng từ dữ liệu công khai khi thiếu quyền
đọc artifacts. Chế độ reuse đòi hỏi source đã ghim. Timing fit/score của đối chứng
phản ánh lượt tuần 2. So sánh tốc độ cần đo lại trong cùng điều kiện.
Để chạy verifier tuần 2 nguyên bản, mở checkout ở revision
`7992bc3d3f6a6aa437b6b8fd0638a1eda356b0a5` có đủ source hashes lịch sử.

## Tải, kiểm chứng và dựng bảng

Gói bàn giao nhóm nằm trong draft release riêng tư, tải được với tài khoản
GitHub có quyền write. Nguồn dữ liệu dùng các kho công khai đã ghim. Link
release hỗ trợ kiểm chứng trong nhóm.
[GitHub Releases](https://github.com/hungstupid/ecod-lab03/releases).

```bash
gh release download hung-issue20-pca-fixed-20261128 \
  --repo hungstupid/ecod-lab03 --dir results/week3-download
(cd results/week3-download && shasum -a 256 -c SHA256SUMS)
tar -xzf results/week3-download/week3-pca-fixed-main6.tar.gz -C results
tar -xzf results/week3-download/week3-pca-fixed-extended30.tar.gz -C results
tar -xzf results/week3-download/week3-pca-fixed-handoff.tar.gz -C results
```

Chuẩn bị cả Main6 và Extended30 theo [hướng dẫn dữ liệu](week2-handoff.md#kiểm-chứng-từ-checkout-sạch)
trước khi verify. Gói tải về có proof và metadata từng run tái dùng.
Verifier kiểm source hash trong checkout, kiểm provenance và tính lại
metrics từ raw scores. Dùng bản giải nén riêng để chạy verifier vì lệnh
ghi `verification.json` vào thư mục suite. Gói chứa proof của các run tuần 2.

```bash
python experiments/issue20_benchmark.py verify --suite main6 \
  --output results/week3-pca-fixed-main6
python experiments/issue20_benchmark.py verify --suite extended30 \
  --output results/week3-pca-fixed-extended30
python -m experiments.issue20_handoff \
  --main6 results/week3-pca-fixed-main6 --extended30 results/week3-pca-fixed-extended30 \
  --output results/week3-pca-fixed-handoff-rebuilt
```

Mỗi suite có `per_run.csv`, `summary.csv` với mean và sample SD, proof và raw
scores. Gói `week3-pca-fixed-handoff` có macro trong `overview.json`, bảng
`*-paired.csv` theo dataset–seed và `*-entry-deltas.csv` theo entry. Chênh
lệch tính PCA trừ Background. Hai đơn vị đếm tăng/hòa/giảm được báo riêng,
với dung sai hòa tuyệt đối `1e-12`.

### Đối chiếu revision lịch sử

Gói `hung-issue20-validation-20261128` lưu nguyên kết quả PCA `1a641e4`.
Tải và kiểm `SHA256SUMS`, rồi giải nén hai suite lịch sử vào một thư mục
riêng. Chạy verifier lịch sử trong checkout
`630b59487dca9405511acfb05a477fae438c02ef` với `--data-dir` chỉ đến dữ
liệu đã chuẩn bị. Dùng các đường dẫn tuyệt đối nếu chạy ở hai checkout.
[Release lịch sử](https://github.com/hungstupid/ecod-lab03/releases/tag/untagged-5017dadd7a2e2141ba94).

Từ checkout hiện tại, thêm `--old-main6` và `--old-extended30` vào lệnh
`experiments.issue20_handoff` để tạo `pca-revision-comparison.json`,
`pca-revision-runs.csv` và `pca-revision-entries.csv`. Mỗi quan sát được
so trên đúng seed, row ID, dữ liệu đã tiền xử lý và điểm nhánh gốc.
Điểm chênh được đếm cả theo so sánh chính xác và ngưỡng `1e-12`.
Các điểm bằng nhau có hạng trung bình. Số dòng là tổng theo các fold và
một row ID có thể xuất hiện trong nhiều seed.

## Kết quả đã xác minh

| Suite | Lượt hợp lệ | PCA mới | Đối chứng tái dùng | Macro AP Background / PCA cũ / PCA mới | Macro ROC-AUC Background / PCA cũ / PCA mới |
| --- | ---: | ---: | ---: | --- | --- |
| Main6 | 180/180 | 30 | 150 | 0,597003 / 0,655516 / 0,655516 | 0,880451 / 0,918799 / 0,918799 |
| Extended30 | 900/900 | 300 | 600 | 0,573747 / 0,563154 / 0,563154 | 0,820820 / 0,824689 / 0,824689 |

Cả hai suite có 0 lượt lỗi hoặc thiếu. Verifier so split không giao nhau,
tiền xử lý fit trên train, nhãn riêng, score hữu hạn, điểm nhánh gốc khớp
Background, công thức ghép và trạng thái PCA trước/sau khi chấm. AP/AUC
tính lại từ raw scores. Benchmark chỉ chấm validation.

Tính theo AP trung bình mỗi entry, Main6 có 5 tăng, 0 hòa, 1 giảm.
Extended30 có 11 tăng, 1 hòa, 18 giảm. Đếm theo cặp entry–seed thì
Extended30 có 107 tăng, 27 hòa, 166 giảm. Macro ΔAP lần lượt là
+0,058513 và −0,010593. Macro ΔROC-AUC là +0,038347 và +0,003869.

Đối chiếu với gói lịch sử đã kiểm SHA-256 và chạy lại verifier. Trên 30
lượt PCA Main6 (29.855 quan sát) và 300 lượt Extended30 (222.290 quan sát),
điểm nhánh PCA và điểm ghép khớp chính xác, sai khác tuyệt đối tối đa bằng
0. Thứ hạng, nhóm đồng điểm, AP, ROC-AUC và phân loại tăng/hòa/giảm theo
entry khớp ở cả hai suite. Kết quả này mô tả phép chấm theo trọn fold.
Regression kiểm riêng các batch nhỏ và nhiều thứ tự mẫu.

Runner revision `e494c8629b699bb37d027b5288ad9a300bb997c4`. SHA-256 hai
run manifest theo thứ tự Main6 và Extended30 là
`093b9896922abe486eb5a4da2bbee814ef86777c1e8b4de9f533ff084f52190f` và
`dbfdf798f2c20d418b05a314b197727dcd1ca306b523aef1bd7d449c9a302349`.
Môi trường sạch macOS 14.6.1 arm64, Python 3.14.0, NumPy 2.3.5,
SciPy 1.18.1 và scikit-learn 1.9.1. Đã kiểm 6 nguồn Main6 và 30 entry
Extended30 từ đường dẫn công khai. `pip check`, compile/import và
109/109 unittest đạt. Demo AI4I seed 0 từ checkout sạch chạy mới sáu
mô hình và khớp chính xác arrays điểm (gồm hai nhánh), row IDs, nhãn,
AP và ROC-AUC trên 2.000 dòng validation.

## Giải thích theo row ID

`rank-cases.csv` gồm hai dòng nêu trong tài liệu pilot (AI4I 1123 và
Mammography 2229 tại seed 0) và các ca đổi hạng trong nhóm nhãn dương.
Hạng 1 là điểm cao nhất, các điểm bằng nhau chia sẻ hạng trung bình.
AI4I 1123 đi từ hạng 145 (Background) lên 50 (điểm ghép, hạng PCA riêng
là 40). Mammography 2229 đi từ hạng 38 xuống 68 (PCA riêng là 138).
Cả hai ca đều có nhãn dương và cho cùng điểm/hạng ở hai revision.
Các cột điểm nguyên bản, điểm PCA, điểm đã chia theo `d` và `r`, và điểm
tổng đều tra từ `<entry>/seed_<k>/ecod-background-pca/validation_scores.npz`
qua `row_indices`. `pca_state.npz` lưu trục, mean, scales và train row IDs.

Tái tạo đóng góp theo đặc trưng/trục cho AI4I 1123. Hãy chấm đúng batch
đã lưu để đối chiếu chính xác với revision đã ghim.

```bash
python - <<'PY'
from pathlib import Path

import numpy as np

from ecod_lab.data.benchmark import load_entry
from ecod_lab.models import ECODBackgroundPCA
from experiments.issue20_benchmark import configuration, factory_pins, setup_fold

data_dir = Path("data")
cfg = configuration("main6")
factory_pins(cfg)
entry = next(item for item in cfg["datasets"] if item["id"] == "ai4i")
dataset, ids = load_entry(entry, data_dir)
split, train, validation, labels, meta = setup_fold(entry, dataset, ids, 0, data_dir)
model = ECODBackgroundPCA().fit(train)
details = model.explain(validation)
run = Path("results/week3-pca-fixed-main6/ai4i/seed_0/ecod-background-pca")
with np.load(run / "validation_scores.npz", allow_pickle=False) as raw:
    np.testing.assert_array_equal(raw["row_indices"], split["validation_row_ids"])
    np.testing.assert_array_equal(raw["y_true"], labels)
    (row,) = np.flatnonzero(raw["row_indices"] == 1123)
    for name in ("scores", "original_scores", "pca_scores"):
        np.testing.assert_allclose(details[name][row], raw[name][row], rtol=0, atol=1e-12)

print(dict(zip(meta["feature_names"], 0.5 * details["original_contributions"][row] / model.n_features_in_)))
print("PCA:", 0.5 * details["pca_contributions"][row] / model.n_components_)
PY
```

## ZIP mã nguồn và tuần 4

File `ecod-lab03-hung-week3-pca-fixed-source.zip` chứa source, module PCA
đã ghim, cấu hình và hướng dẫn chạy lại với các nguồn dữ liệu công khai.
Giảng viên có thể giải nén và chạy demo từ nguồn mà không cần quyền đọc draft. ZIP nộp Moodle theo `[Group-ID].zip` còn cần IEEE PDF
và video tối đa 30 phút đã được nhóm rà. Trước khi nộp, kiểm quyền truy cập
các link công khai và xác nhận Group-ID theo Moodle.
[Kế hoạch HTRU2 và PageBlocks](week4-pca-protocol.md).

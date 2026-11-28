# Bàn giao tuần 3 · Issue #20

ECODPaper chấm điểm từ ba cách gộp đuôi ECDF. ECODBackground học trọng
số hai đuôi từ train. Biến thể PCA của Khiêm ghép hai điểm ECODBackground,
một trên các cột gốc và một trên các trục PCA còn hạng số. Công thức là
`0.5 × (S_gốc/d) + 0.5 × (S_PCA/r)`. [Phương pháp của Khiêm](https://github.com/hungstupid/ecod-lab03/blob/1a641e424ba25a2a1af8571ea8aa68b689912e36/docs/ecod-background-pca.md).

[Issue #20](https://github.com/hungstupid/ecod-lab03/issues/20) tích hợp
nguyên module từ `1a641e424ba25a2a1af8571ea8aa68b689912e36` làm đầu vào.
Runner kiểm SHA-256 chuẩn LF trước khi nạp. Mỗi lượt chấm toàn bộ
validation fold trong một batch. Với revision này, trục phương sai rất
thấp có thể làm điểm đổi khi thay đổi kích thước batch. Vì vậy các bảng
là kết quả tích hợp trên revision và batch đã ghi, chờ Khiêm xác nhận
đầu vào cuối và Phúc/Hy kiểm chéo trước khi dùng cho kết luận cuối.

Main6 dùng 6 bộ × 5 seed × 6 phương pháp. Extended30 dùng 30 entry × 10 seed
× 3 phương pháp. Cả hai kế thừa split, preprocessing và đối chứng từ tuần 2.
AP là chỉ số chính, ROC-AUC bổ sung. Main6 đã được xem trong pilot phát triển.
Held-out tuần 2 là phép đánh giá riêng. Runner tuần 3 chỉ chấm validation.
[Held-out tuần 2](../reports/week2/heldout-artifacts.md).

## Cài đặt và chạy một split

Từ repo root, dùng Python 3.14.0. Môi trường đã chạy là macOS 14.6.1 arm64.
Đăng nhập GitHub nếu checkout cần đọc revision PCA trong repo riêng tư.
Trong ZIP mã nguồn, file đầu vào đã ghim nằm sẵn ở `results/week3-inputs/`.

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

Nếu đang dùng Git checkout, lấy đúng đầu vào PCA đã dùng cho benchmark.

```bash
mkdir -p results/week3-inputs
git fetch origin feat/ecod-background-pca-w3
git show 1a641e424ba25a2a1af8571ea8aa68b689912e36:src/ecod_lab/models/ecod_background_pca.py \
  > results/week3-inputs/ecod_background_pca.py
```

```bash
python experiments/issue20_benchmark.py run --suite main6 \
  --dataset ai4i --seed 0 --output results/week3-demo-ai4i-seed0 \
  --pca-source results/week3-inputs/ecod_background_pca.py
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
  --output results/week3-pca-main6 \
  --pca-source results/week3-inputs/ecod_background_pca.py \
  --reuse-week2 results/week2-background-main6-20261122
python experiments/issue20_benchmark.py run --suite extended30 --download \
  --output results/week3-pca-extended30 \
  --pca-source results/week3-inputs/ecod_background_pca.py \
  --reuse-week2 results/week2-background-extended30-20261122
```

Bỏ `--reuse-week2` để chạy bằng các nguồn dữ liệu công khai khi thiếu quyền
tải artifacts. Khi dùng đối chứng cũ, timing fit/score của đối chứng
phản ánh lượt tuần 2. So sánh tốc độ cần đo lại trong cùng điều kiện.
Để chạy verifier tuần 2 nguyên bản, mở checkout ở revision
`7992bc3d3f6a6aa437b6b8fd0638a1eda356b0a5` có đủ source hashes lịch sử.

## Tải, kiểm chứng và dựng bảng

Gói bàn giao nhóm nằm trong draft release riêng tư, tải được với tài khoản
GitHub có quyền write. Nguồn dữ liệu dùng các kho công khai đã ghim. Link
release hỗ trợ kiểm chứng trong nhóm.
[GitHub Releases](https://github.com/hungstupid/ecod-lab03/releases).

```bash
gh release download hung-issue20-validation-20261128 \
  --repo hungstupid/ecod-lab03 --dir results/week3-download
(cd results/week3-download && shasum -a 256 -c SHA256SUMS)
tar -xzf results/week3-download/week3-pca-main6.tar.gz -C results
tar -xzf results/week3-download/week3-pca-extended30.tar.gz -C results
tar -xzf results/week3-download/week3-pca-handoff.tar.gz -C results
```

Chuẩn bị cả Main6 và Extended30 theo [hướng dẫn dữ liệu](week2-handoff.md#kiểm-chứng-từ-checkout-sạch)
trước khi verify. Gói tải về có proof và metadata từng run tái dùng. Các
lệnh verify đọc điểm đã lưu. Chúng không cần nạp mô hình PCA hay tải lại
gói baseline tuần 2.

```bash
python experiments/issue20_benchmark.py verify --suite main6 \
  --output results/week3-pca-main6
python experiments/issue20_benchmark.py verify --suite extended30 \
  --output results/week3-pca-extended30
python -m experiments.issue20_handoff \
  --main6 results/week3-pca-main6 --extended30 results/week3-pca-extended30 \
  --output results/week3-pca-handoff-rebuilt
```

Mỗi suite có `per_run.csv`, `summary.csv` với mean và sample SD, proof và raw
scores. Gói `week3-pca-handoff` có macro trong `overview.json`, bảng
`*-paired.csv` theo dataset–seed và `*-entry-deltas.csv` theo entry. Chênh
lệch tính PCA trừ Background. Hai đơn vị đếm tăng/hòa/giảm được báo riêng,
với dung sai hòa tuyệt đối `1e-12`.

## Kết quả đã xác minh

| Suite | Hợp lệ | PCA chạy mới | Đối chứng tái dùng | Macro AP Background → PCA | Macro ROC-AUC Background → PCA |
| --- | ---: | ---: | ---: | --- | --- |
| Main6 | 180/180 | 30 | 150 | 0,597003 → 0,655516 | 0,880451 → 0,918799 |
| Extended30 | 900/900 | 300 | 600 | 0,573747 → 0,563154 | 0,820820 → 0,824689 |

Từ AP theo mean mỗi entry, Main6 có 5 tăng, 0 hòa, 1 giảm. Extended30
có 11 tăng, 1 hòa, 18 giảm. Đếm theo từng cặp entry–seed thì Extended30
có 107 tăng, 27 hòa, 166 giảm. Cả hai suite có 0 lượt lỗi hoặc thiếu.
Verifier đối chiếu nguồn, split không giao nhau, preprocessing fit chỉ
trên train, nhãn riêng, điểm ghép, hai nhánh, hạng PCA và trạng thái train
trước/sau khi score. Các score nhánh gốc khớp Background trên cùng row IDs.

Runner revision `630b59487dca9405511acfb05a477fae438c02ef`. SHA-256 của
hai run manifest theo thứ tự Main6 và Extended30 lần lượt là
`908adfb7b3deb692d42199a7025d8e7cac7f3c70dbe9b3e0c2f04da6282811f2` và
`40d73ae6dec7196f1d10923af4247057d2d98da8c529ece36d4bc8c570f43a47`.
Môi trường sạch Python 3.14.0, NumPy 2.3.5, SciPy 1.18.1 và
scikit-learn 1.9.1. `pip check`, compile/import và 98 unittest đạt.
Demo từ checkout sạch chấm lại sáu model trên 2.000 dòng AI4I seed 0.
Mọi array điểm, row ID, nhãn, AP và ROC-AUC khớp gói tích hợp.

## Giải thích theo row ID

`rank-cases.csv` gồm hai dòng nêu trong tài liệu pilot (AI4I 1123 và
Mammography 2229 tại seed 0) và các ca đổi hạng trong nhóm nhãn dương.
Hạng 1 là điểm cao nhất, các điểm bằng nhau chia sẻ hạng trung bình.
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
from experiments.issue20_benchmark import configuration, load_pca, setup_fold

data_dir = Path("data")
entry = next(item for item in configuration("main6")["datasets"] if item["id"] == "ai4i")
dataset, ids = load_entry(entry, data_dir)
split, train, validation, labels, meta = setup_fold(entry, dataset, ids, 0, data_dir)
factory = load_pca(Path("results/week3-inputs/ecod_background_pca.py"))
model = factory().fit(train)
details = model.explain(validation)
run = Path("results/week3-pca-main6/ai4i/seed_0/ecod-background-pca")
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

ZIP bàn giao chứa source, cấu hình và hướng dẫn chạy lại với các nguồn
dữ liệu công khai. ZIP nộp Moodle theo `[Group-ID].zip` còn cần IEEE PDF
và video tối đa 30 phút đã được nhóm rà. Trước khi nộp, kiểm quyền truy cập
các link công khai và xác nhận Group-ID theo Moodle.
[Kế hoạch HTRU2 và PageBlocks](week4-pca-protocol.md).

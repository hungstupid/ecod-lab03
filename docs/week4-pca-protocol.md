# Kế hoạch đánh giá PCA tuần 4

Bản chuẩn bị ngày 28/11/2026 theo mục “Kiểm chứng trong hai tuần”, trang 6
của `ECOD_Tai_lieu_nghien_cuu_Background_PCA.pdf`. Nguồn dữ liệu và split đã
kiểm, cấu hình dưới đây chờ Phúc xác nhận trước khi chạy. Chưa fit mô hình
hoặc tính điểm, AP hay ROC-AUC trên hai bộ này.
[Issue #20](https://github.com/hungstupid/ecod-lab03/issues/20) ·
[Issue #21](https://github.com/hungstupid/ecod-lab03/issues/21) ·
[Cấu hình và checksum](../experiments/week4-pca-plan.json).

## Nguồn và nhãn

| Bộ dữ liệu | Snapshot dùng | Nhãn dương và phân bố |
| --- | --- | --- |
| HTRU2 | UCI #372, `HTRU_2.csv` trong `htru2.zip`, 17.898 dòng × 8 biến. | `1` là pulsar thật, lớp hiếm dùng làm anomaly cho bài xếp hạng. `0` là tín hiệu giả/nhiễu. Có 1.639 dương (9,16%) và 16.259 âm. [UCI / DOI](https://doi.org/10.24432/C5DK6R). |
| PageBlocks | ADBench `27_PageBlocks.npz` tại revision `3dac822`, 5.393 dòng × 10 biến. | Dùng trực tiếp `y` đã phát hành. `0` là khối văn bản, `1` là khối thuộc nhóm không phải văn bản. Có 510 dương (9,46%) và 4.883 âm. [ADBench](https://github.com/Minqi824/ADBench/tree/3dac8221081e190f157d78e93bfa8867f90d0965/adbench/datasets/Classical) · [Nguồn UCI / DOI](https://doi.org/10.24432/C5J590). |

- HTRU2 có bốn thống kê của integrated pulse profile và bốn thống kê của
  đường DM-SNR. Thứ tự trong CSV của mỗi nhóm là trung bình, độ lệch chuẩn,
  excess kurtosis, skewness. Cột cuối là nhãn.
- PageBlocks có các biến `height`, `length`, `area`, `eccen`, `p_black`,
  `p_and`, `mean_tr`, `blackpix`, `blackand`, `wb_trans`. Đối chiếu với bản UCI
  gốc 5.473 dòng, mỗi dòng ADBench khớp đúng một vector đặc trưng duy nhất
  trong UCI. Lớp UCI 1 (text) ứng với 0 và các lớp 2–5 (dòng ngang, đồ họa,
  dòng dọc, hình ảnh) ứng với 1. Có 10 nhóm vector gốc có cả hai nhãn nhị
  phân theo quy tắc này. Với các nhóm đó dùng nhãn trong file ADBench.
- Hai snapshot dùng để đánh giá đều có đặc trưng hữu hạn, không có cột
  hằng và không có vector đặc trưng trùng chính xác. Giữ thứ tự nguồn và
  lấy ID dòng bắt đầu từ 0. Checksum trong cấu hình khóa cả file nguồn
  lẫn nội dung `X, y, row_ids`. HTRU2 và PageBlocks gốc được UCI công bố theo
  CC BY 4.0, cần ghi công cho Lyon và Malerba. Với PageBlocks nhị phân, ghi
  thêm nguồn ADBench và revision. Repository ADBench có giấy phép BSD
  2-Clause. Hướng dẫn dùng link nguồn để tải đúng snapshot.
  [UCI HTRU2](https://archive.ics.uci.edu/dataset/372/htru2) ·
  [UCI Page Blocks Classification](https://archive.ics.uci.edu/dataset/78/page+blocks+classification) ·
  [Giấy phép repository ADBench](https://github.com/Minqi824/ADBench/blob/3dac8221081e190f157d78e93bfa8867f90d0965/LICENSE).

## Đối chiếu lịch sử

Hai bộ vắng mặt trong cấu hình Main6, manifest Extended30 và lịch sử
tài liệu/cấu hình Git đã fetch (main trước tích hợp `7992bc3`, các nhánh
remote và PR #22/#23). Soát dữ liệu gốc của Main6/Extended30 không thấy
vector HTRU2 trùng chính xác với hai entry cùng 8 cột (ODDS Pima, DAMI
Pima). Các entry hiện có đều khác số chiều so với PageBlocks. Tài liệu
nhóm ghi pilot trên Main6 validation với 5 seed. Hai bộ ngoài xuất hiện
ở mục dự kiến tuần 4. Chưa tìm thấy `pilot.py`, CSV hoặc evidence của pilot
trong các checkout và thư mục bàn giao đã kiểm. Cần Phúc xác nhận nhóm đã
từng xem kết quả của cấu hình trên hai bộ này hay chưa. Nếu đã xem, ghi
nhận kết quả của bộ đó là thăm dò. Đối chiếu theo nguồn và vector vẫn chưa
loại trừ được mọi quan hệ giữa các collection ban đầu.
[Main6](../experiments/week2-background-main6.json) ·
[Extended30](../experiments/extended30-manifest.json).

## Split và quy tắc kết luận

Dự kiến dùng một split xấp xỉ 80% train và 20% đánh giá cho mỗi bộ.
Dùng stratified split theo nhãn nhị phân, seed 2026, rồi sắp ID tăng dần
trong từng phần. Kiểm cả hai lớp có mặt, không trùng ID hoặc vector giữa
hai phần. Với snapshot cố định, mỗi nhóm vector trùng chỉ có một dòng.
File PageBlocks không cung cấp ID tài liệu cho từng khối. Vì vậy phép chia
đánh giá ở mức khối, và các khối từ một tài liệu có thể nằm ở cả hai phía.

| Bộ | Train (dương) | Đánh giá (dương) |
| --- | ---: | ---: |
| HTRU2 | 14.318 (1.311) | 3.580 (328) |
| PageBlocks | 4.314 (408) | 1.079 (102) |

Dùng chung pipeline tiền xử lý tuần 2 và fit lại chỉ trên train.
ECODBackground là đối chứng chính. Cấu hình PCA giữ công thức
`0.5 × S_original/d + 0.5 × S_PCA/r` với full SVD và toàn bộ trục qua ngưỡng
numerical rank. Kế hoạch ghim revision `f0cb6f2f465fcffabd7ef2cd82d06eab6abddf05` và SHA-256 chuẩn
LF của module từ PR khôi phục #24. Revision này đã qua kiểm chứng tuần 3.
Việc tích hợp và protocol tuần 4 chờ nhóm xác nhận, gồm lịch sử sử dụng
ngoài repo theo thông tin của Phúc.
Fit PCA, hai ECDF và nhóm A/N chỉ trên train. Nhãn dùng
để stratify và tính chỉ số, nằm ngoài đầu vào detector. Giữ cả điểm thô,
điểm từng nhánh, row ID, nhãn, checksum và thông tin phiên chạy. Nếu so
thời gian, chạy lặp trong cùng môi trường và ghi cấu hình máy.
[Phương pháp PCA của Khiêm](ecod-background-pca.md).

AP là chỉ số chính, ROC-AUC bổ sung. Tính ΔAP = AP(PCA) − AP(Background)
trên cùng tập đánh giá cho từng bộ. Chỉ đề xuất trình bày PCA trong phần
kết quả chính nếu ΔAP dương trên cả hai bộ **và** trung bình đều của hai
ΔAP đạt ít nhất 0,01. Các trường hợp còn lại trình bày PCA như một khảo sát,
ghi theo từng bộ cả mức tăng, giảm hoặc hòa, AUC, chi phí và ngoại lệ.
Quy tắc này là tiêu chí báo cáo theo kế hoạch nghiên cứu. Hai split ngoại bộ
không cung cấp kiểm định ý nghĩa thống kê hoặc bằng chứng khái quát.

## Tái tạo dữ liệu và split đã chuẩn bị

Từ repo root, kích hoạt môi trường theo
[bàn giao tuần 2](week2-handoff.md#kiểm-chứng-từ-checkout-sạch).
Đoạn sau tải dữ liệu lần đầu, kiểm SHA-256 và lưu dữ liệu cùng ID split
trong `data/week4/` (được Git bỏ qua).

```bash
PYTHONPATH=src python - <<'PY'
from hashlib import sha256
from io import BytesIO
from json import loads
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
from sklearn.model_selection import train_test_split

from ecod_lab.data.benchmark import array_hash

plan = loads(Path("experiments/week4-pca-plan.json").read_text(encoding="utf-8"))
root = Path("data/week4")
root.mkdir(parents=True, exist_ok=True)

for entry in plan["datasets"]:
    source = root / entry["file"]
    if source.exists():
        payload = source.read_bytes()
    else:
        with urlopen(entry["source_url"], timeout=90) as response:
            payload = response.read()
    if sha256(payload).hexdigest() != entry["sha256"]:
        raise ValueError(f"{entry['id']}: SHA-256 của nguồn không khớp")
    if not source.exists():
        source.write_bytes(payload)

    if "member" in entry:
        with ZipFile(BytesIO(payload)) as archive:
            member = archive.read(entry["member"])
        if sha256(member).hexdigest() != entry["member_sha256"]:
            raise ValueError(f"{entry['id']}: SHA-256 của CSV không khớp")
        table = np.loadtxt(member.decode("ascii").splitlines(), delimiter=",")
        X, y = table[:, :-1], table[:, -1]
    else:
        with np.load(BytesIO(payload), allow_pickle=False) as dataset:
            X, y = dataset["X"], dataset["y"].reshape(-1)

    if (list(X.shape) != entry["shape"] or not np.isfinite(X).all()
            or np.any(np.ptp(X, axis=0) == 0)
            or y.shape != (len(X),) or not np.isin(y, (0, 1)).all()
            or y.sum() != entry["positives"]
            or len(np.unique(X, axis=0)) != len(X)):
        raise ValueError(f"{entry['id']}: nội dung dữ liệu không khớp snapshot")
    y = y.astype(np.int64)
    rows = np.arange(len(X), dtype=np.int64)
    split = plan["partition"]
    train, evaluation = train_test_split(
        rows, test_size=split["evaluation_fraction"],
        random_state=split["random_state"], stratify=y,
    )
    train, evaluation = np.sort(train), np.sort(evaluation)
    if (array_hash(X, y, rows) != entry["content_sha256"]
            or array_hash(train, evaluation) != entry["split_sha256"]
            or np.intersect1d(train, evaluation).size
            or len(np.union1d(train, evaluation)) != len(rows)
            or any(len(np.unique(y[part])) != 2 for part in (train, evaluation))):
        raise ValueError(f"{entry['id']}: nội dung hoặc split không khớp cấu hình")
    np.savez_compressed(root / f"{entry['id']}-prepared.npz", X=X, y=y,
                        row_ids=rows, train_ids=train, evaluation_ids=evaluation)
    print(f"{entry['id']}: {len(train)} train, {len(evaluation)} đánh giá")
PY
```

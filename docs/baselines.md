# Baseline models: Isolation Forest, LOF và HBOS

## 1. Mục đích

Triển khai ba mô hình phát hiện bất thường làm baseline để so sánh với ECOD:

- Isolation Forest (IForest)
- Local Outlier Factor (LOF)
- Histogram-Based Outlier Score (HBOS)

Các baseline nhận dữ liệu không có nhãn khi huấn luyện. Nhãn chỉ được sử dụng ở bước đánh giá bên ngoài detector.

Cách dựng môi trường và chạy kiểm thử: xem mục 6.

## 2. Quy ước API chung

Các mô hình được triển khai trong `src/ecod_lab/models/baselines.py` với API thống nhất:

```python
model = make_model("iforest")
model.fit(X_train)
scores = model.decision_function(X_new)
```

Quy ước:

- `fit(X)` chỉ nhận ma trận đặc trưng, không nhận nhãn.
- `decision_function(X)` trả về mảng điểm một chiều, có một điểm cho mỗi mẫu.
- Điểm càng lớn biểu thị mẫu càng bất thường.
- Sau khi fit, mô hình có thể chấm điểm dữ liệu mới.
- Đầu vào phải là ma trận số thực hữu hạn `(n_samples, n_features)`. Chấm
  trước khi fit báo `RuntimeError`. Số cột query phải khớp train.

Có thể khởi tạo trực tiếp bằng các lớp `IForestBaseline`, `LOFBaseline`, `HBOSBaseline`, hoặc thông qua `make_model()`.

## 3. Các mô hình và tham số

| Mô hình | Thư viện triển khai | Tham số mặc định |
|---|---|---|
| Isolation Forest | scikit-learn | `n_estimators=100`, `max_samples="auto"`, `random_state=0` |
| LOF | scikit-learn | `n_neighbors=20` (`novelty=True` được cố định trong lớp) |
| HBOS | PyOD nếu khả dụng; nếu không dùng backend NumPy | `n_bins=10`, `alpha=0.1`, `tol=0.5`, `use_pyod=True` |

### 3.1 Isolation Forest

Isolation Forest cô lập các điểm dữ liệu bằng những phép chia ngẫu nhiên. Các điểm dễ bị cô lập thường được xem là bất thường hơn.

Implementation sử dụng `sklearn.ensemble.IsolationForest`.

Do `score_samples()` của scikit-learn có giá trị nhỏ hơn đối với điểm bất thường, implementation đảo dấu kết quả để tuân theo quy ước chung:

```python
return -self.model_.score_samples(X)
```

Tham số `random_state` được dùng để kiểm soát tính tái lập.

### 3.2 Local Outlier Factor

LOF đánh giá mức độ bất thường dựa trên mật độ cục bộ của một điểm so với các láng giềng gần nhất.

Implementation sử dụng `sklearn.neighbors.LocalOutlierFactor` với `novelty=True`, cho phép chấm điểm dữ liệu mới sau khi fit.

`score_samples()` được đảo dấu để điểm lớn hơn biểu thị mức độ bất thường cao hơn.

Nếu số mẫu train nhỏ hơn `n_neighbors + 1`, implementation giảm số láng giềng thực tế xuống `n_samples_train - 1`. Giá trị thực tế được lưu trong `n_neighbors_used_`.

### 3.3 Histogram-Based Outlier Score

HBOS ước lượng mật độ phân phối của từng đặc trưng bằng histogram, sau đó tổng hợp mức độ hiếm của các giá trị theo từng chiều.

Implementation ưu tiên `pyod.models.hbos.HBOS`. Khi thiếu gói `pyod`, model
dùng backend NumPy dự phòng. Lỗi từ một bản PyOD đã cài được báo để người chạy
thấy đúng lỗi môi trường. Với tùy chọn `use_pyod=False`, model luôn dùng NumPy.

Hai backend có cách triển khai riêng; không giả định kết quả giống nhau tuyệt đối. Sau khi fit, model có thuộc tính `backend_` (`"pyod"` hoặc `"numpy"`) để nhận biết backend thực tế.

Backend NumPy chia mật độ từng bin cho mật độ lớn nhất trong cột rồi cộng
`−ln(density + alpha)` qua các cột. Query ngoài khoảng histogram thuộc bin
biên khi cách biên không quá `tol × độ_rộng_bin_biên`, và dùng mật độ 0 khi
xa hơn. Hai đầu dùng độ rộng bin tương ứng. Tính log trực tiếp tránh tràn
nghịch đảo khi `alpha` là số dương rất nhỏ.

Native runner PR #6 tại HEAD `e651dea` đã ghi backend thực sau fit vào
`model_backend` trong `run.json`, cùng requested/effective parameters. Reader
Phúc đối chiếu trường này khi tổng hợp; HBOS của mốc validation hiện tại cố
định NumPy (`use_pyod=false`). Bảng tương đương PR #9 của Khang Hy báo backend
PyOD riêng theo [workflow tái lập](reproducibility.md).

`use_pyod` điều khiển lựa chọn backend, không phải tham số thuật toán được lưu trong `params`.

## 4. Nguồn triển khai và giấy phép

- Isolation Forest và LOF: scikit-learn, giấy phép BSD-3-Clause.
- HBOS: PyOD, giấy phép BSD-2-Clause khi sử dụng backend PyOD.
- Backend NumPy của HBOS được triển khai trong repository này.

Môi trường đã dùng để kiểm tra các baseline:

| Thành phần | Phiên bản |
|---|---:|
| Python | 3.12.6 |
| NumPy | 2.5.4 |
| scikit-learn | 1.9.1 |
| SciPy | 1.18.1 |
| PyOD | 3.6.7 |
| joblib | 1.6.0 |

Đây là phiên bản trong môi trường kiểm thử của người triển khai. Chưa kiểm chứng trên Python 3.14 trong môi trường của Hưng. Không mặc định rằng các phiên bản hoặc kết quả sẽ giống nhau giữa hai môi trường.

Không đồng nhất backend PyOD với backend NumPy. Khi báo cáo thực nghiệm, cần ghi rõ thư viện, phiên bản và backend thực tế nếu đã xác minh được.

## 5. Quan sát về LOF và đối chiếu với paper

Trong Table 4 của paper ECOD (arXiv:2201.00382v3), LOF có ROC-AUC được báo cáo là 0.47 trên Breastw và 0.458 trên Satimage-2.

Đây là bằng chứng tham khảo cho thấy LOF cũng có thể đạt kết quả thấp trên các dataset này trong thiết lập của paper. Đây chỉ là đối chiếu định tính, khác protocol đánh giá của nhóm; không nên xem các con số là kết quả có thể so sánh trực tiếp hoặc là bằng chứng xác nhận nguyên nhân kết quả thấp.

## 6. Cài đặt và kiểm thử

### 6.1 Cài đặt môi trường

Nên dùng môi trường ảo.

```bash
# bash/zsh
python3 -m venv .venv
source .venv/bin/activate
```

```powershell
# PowerShell (chưa được chạy kiểm tra)
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Bắt buộc** (Isolation Forest, LOF và backend NumPy của HBOS):

```bash
python -m pip install scikit-learn
```

`scikit-learn` kéo theo các thư viện phụ thuộc như `numpy`, `scipy` và `joblib`.

**Tùy chọn** (backend PyOD cho HBOS):

```bash
python -m pip install pyod
```

Nếu không cài PyOD, `HBOSBaseline` tự dùng backend NumPy (xem mục 3.3). Với các
lượt chạy chung cần HBOS bản PyOD, hãy cài PyOD và dùng phiên bản đã kiểm tra,
`pyod==3.6.7` (xem bảng phiên bản ở mục 4).

### 6.2 Chạy kiểm thử

```bash
# bash/zsh, chạy ở thư mục gốc repo
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

```powershell
# PowerShell (chưa được chạy kiểm tra)
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```

Xác nhận HBOS đang dùng backend nào (`pyod` hoặc `numpy`):

```bash
PYTHONPATH=src python3 -c "import numpy as np; from ecod_lab.models.baselines import HBOSBaseline; print(HBOSBaseline().fit(np.random.default_rng(0).normal(size=(50, 3))).backend_)"
```

### 6.3 Nội dung kiểm thử

Các kiểm thử nằm trong `tests/test_baselines.py`, bao gồm:

- Kiểm tra quy ước điểm cao hơn tương ứng với mẫu bất thường.
- Kiểm tra shape đầu ra và tính nhất quán giữa chấm điểm theo batch và từng mẫu.
- Kiểm tra backend HBOS theo môi trường.
- Kiểm tra tham số HBOS.
- Kiểm tra việc giảm `n_neighbors` khi tập train nhỏ.
- Kiểm tra tính tái lập của Isolation Forest.

## 7. Giới hạn và lưu ý thực nghiệm

Các baseline này phục vụ so sánh mô hình, không phải kết quả tái hiện chính thức của paper ECOD.

Cần ghi lại dữ liệu, cách chia tập, seed, tham số, backend và phiên bản thư viện cho mỗi lần chạy. Không dùng nhãn trong quá trình fit detector và không dùng test để lựa chọn tham số.

Kết quả chạy validation của nhóm phải được phân biệt với kết quả Table 4 trong paper vì giao thức đánh giá có thể khác nhau. Không kết luận hai kết quả tương đương nếu chưa đối chiếu dữ liệu, cách chia, số lần chạy và chỉ số.

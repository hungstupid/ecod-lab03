# Baseline models: Isolation Forest, LOF và HBOS

## 1. Mục đích

Triển khai ba mô hình phát hiện bất thường làm baseline để so sánh với ECOD:

- Isolation Forest (IForest)
- Local Outlier Factor (LOF)
- Histogram-Based Outlier Score (HBOS)

Các baseline nhận dữ liệu không có nhãn khi huấn luyện. Nhãn chỉ được sử dụng ở bước đánh giá bên ngoài detector.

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
- Đầu vào phải là ma trận hai chiều `(n_samples, n_features)`.

Có thể khởi tạo trực tiếp bằng các lớp `IForestBaseline`, `LOFBaseline`, `HBOSBaseline`, hoặc thông qua `make_model()`.

## 3. Các mô hình và tham số

| Mô hình | Thư viện triển khai | Tham số mặc định |
|---|---|---|
| Isolation Forest | scikit-learn | `n_estimators=100`, `max_samples="auto"`, `random_state=0` |
| LOF | scikit-learn | `n_neighbors=20`, `novelty=True` |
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

Implementation ưu tiên `pyod.models.hbos.HBOS`. Nếu không import được PyOD, mô hình sử dụng backend NumPy dự phòng.

Hai backend có cách triển khai riêng; không giả định kết quả giống nhau tuyệt đối. Khi ghi nhận kết quả thực nghiệm, cần lưu backend thực tế qua thuộc tính `backend_` (`"pyod"` hoặc `"numpy"`).

`use_pyod` điều khiển lựa chọn backend, không phải tham số thuật toán được lưu trong `params`.

## 4. Nguồn triển khai và giấy phép

- Isolation Forest và LOF: scikit-learn, giấy phép BSD-3-Clause.
- HBOS: PyOD, giấy phép BSD-2-Clause khi sử dụng backend PyOD.
- Backend NumPy của HBOS được triển khai trong repository này.

Cần ghi rõ thư viện và phiên bản thực tế trong từng môi trường chạy. Không đồng nhất backend PyOD với backend NumPy.

## 5. Kiểm thử

Các kiểm thử nằm trong `tests/test_baselines.py`, bao gồm:

- Kiểm tra quy ước điểm cao hơn tương ứng với mẫu bất thường.
- Kiểm tra shape đầu ra và tính nhất quán giữa chấm điểm theo batch và từng mẫu.
- Kiểm tra backend HBOS theo môi trường.
- Kiểm tra tham số HBOS.
- Kiểm tra việc giảm `n_neighbors` khi tập train nhỏ.
- Kiểm tra tính tái lập của Isolation Forest.

## 6. Giới hạn và lưu ý thực nghiệm

Các baseline này phục vụ so sánh mô hình, không phải kết quả tái hiện chính thức của paper ECOD.

Cần ghi lại dữ liệu, cách chia tập, seed, tham số, backend và phiên bản thư viện cho mỗi lần chạy. Không dùng nhãn trong quá trình fit detector và không dùng test để lựa chọn tham số.

Kết quả chạy validation của nhóm phải được phân biệt với kết quả Table 4 trong paper vì giao thức đánh giá có thể khác nhau. Không kết luận hai kết quả tương đương nếu chưa đối chiếu dữ liệu, cách chia, số lần chạy và chỉ số.

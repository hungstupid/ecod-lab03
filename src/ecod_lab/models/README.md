# Mô hình

- `ecod_paper.py`: ECOD theo công thức bài báo, chỉ cần NumPy. Dùng cùng ma
  trận trong `fit` và `decision_function` để tái hiện quy trình theo lô; khớp
  trên tập huấn luyện rồi chấm các tập khác để giữ nguyên tham chiếu.

Xem [ghi chú ECOD](../../../docs/ecod-paper.md) để biết công thức, ví dụ tính
tay, khác biệt giữa các quy trình, đối chiếu với mã PyOD upstream và cách
tích hợp. Mã PyOD không được sao chép vào repository.

## ECODBackground — hiệu chỉnh nền hai đuôi

`ecod_background.py` cung cấp `ECODBackground`, kế thừa tiện ích của model gốc
và chỉ cần NumPy. Mặc định `reference_mode="train"` chấm bằng train cố định;
`"train_query"` nối train với query để tạo ECDF nhưng vẫn giữ trọng số đã học.

```python
from ecod_lab.models import ECODBackground

model = ECODBackground(reference_mode="train").fit(X_train)
scores = model.decision_function(X_query)  # điểm lớn hơn = bất thường hơn
details = model.explain(X_query)          # xác suất, điểm đuôi, đóng góp cột
config = model.params
```

Xem [phương pháp/API](../../../docs/ecod-background.md),
[ví dụ tính tay đầy đủ](../../../docs/ecod-background-example.md) và
[lệnh kiểm chứng](../../../tests/README.md). `ECODPaper` giữ công thức riêng;
không thay nó bằng model hiệu chỉnh trong cấu hình mà không đổi tên model.

## ECODBackground kết hợp PCA

`ECODBackgroundPCA` nhận đặc trưng đã tiền xử lý bởi runner; `.fit(X_train)`
fit PCA và hai nhánh Background, `.decision_function(X_query)` trả điểm ghép,
`.explain(X_query)` trả điểm hai nhánh và đóng góp từng trục. Xem
[công thức, cấu hình runner và ví dụ](../../../docs/ecod-background-pca.md).

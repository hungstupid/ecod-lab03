# Một lần fit cho một bảng

```python
from ecod_lab.data.preprocessing import preprocess
from ecod_lab.models import ECODPaper, ECODBackground, ECODBackgroundPCA

Z, kept = preprocess(X)
scores = ECODPaper().fit(Z).decision_scores_
background = ECODBackground().fit(Z)
fusion = ECODBackgroundPCA().fit(Z)
```

Xem [quy tắc chấm](../../../docs/method.md). `background.contributions_` trả điểm từng cột. Hai mô hình con của Fusion là `original_model_` và `pca_model_`. Dùng `kept` để tra cột gốc. Điểm từng trục PCA không tương đương điểm từng cảm biến.

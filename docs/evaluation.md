# Đánh giá tuần 1 — phần Người 4

## Phạm vi và bài báo

Bám **ECOD 2022**, bản [arXiv:2201.00382v3](https://arxiv.org/abs/2201.00382v3).
Phần tuần 1 chỉ phân tích bản gốc, chưa nghiên cứu cải tiến và chưa chấm test cuối.
Kết quả tham chiếu của paper phải tách khỏi số do nhóm tự chạy. Bản TKDE có DOI
`10.1109/TKDE.2022.3159580`; thông tin ấn bản được ghi riêng trong tài liệu Người 1.

## Chỉ số và chiều điểm

- Nhãn `0`: bình thường; `1`: bất thường. Mọi nhãn khác phải được Người 3 ánh xạ
  trước khi bàn giao, không tự suy đoán từ điểm số.
- Sau chuẩn hóa chiều, **điểm lớn hơn = bất thường hơn**. `score_direction="lower"`
  chỉ đảo dấu theo khai báo của nguồn. Không chọn dấu để tối đa hóa AUC validation.
- **AP**: `sum((R_k - R_(k-1)) * P_k)` tại các ngưỡng điểm khác nhau; dùng
  `sklearn.metrics.average_precision_score`, không dùng diện tích hình thang của PR.
  AP cao nghĩa là ưu tiên được nhiều bất thường ở đầu bảng xếp hạng. Tỷ lệ bất thường
  được hiển thị như mốc tham khảo PR; AP phụ thuộc tỷ lệ nhãn nên thận trọng khi so khác dataset.
- **ROC-AUC**: xác suất điểm của một bất thường lớn hơn một bình thường, tính
  trường hợp hòa là 1/2. Dùng `roc_auc_score`. AUC=0.5 là mức không phân biệt theo cặp;
  AUC thấp không tự chứng minh code sai hay cho phép đảo dấu sau khi xem nhãn.
- AP và AUC không cần ngưỡng nhị phân. Nhãn chỉ dùng khi tính chỉ số/phân tích,
  không truyền vào `fit` hoặc `decision_function`.
- Từ chối nhãn một lớp, điểm NaN/Inf, lệch kích thước và hàng trùng ID, tránh đưa
  giá trị không xác định vào trung bình.

Ví dụ kiểm tay: nhãn `[0,1,0,1]`, điểm `[0.1,0.4,0.6,0.9]` cho AP=`5/6`,
ROC-AUC=`3/4`. Tất cả điểm bằng nhau trên nhãn `[0,0,0,1]` cho AP=`1/4`, AUC=`1/2`.
Các ví dụ này được kiểm bằng `tests/test_evaluation.py`; chiều điểm của detector
được kiểm thêm trong `tests/test_baselines.py` và `tests/test_ecod_paper.py`.

Tài liệu công thức: [AP](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html),
[ROC-AUC](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.roc_auc_score.html).

## Giao diện nhận kết quả của Người 3

**Đã hỗ trợ schema NPZ thực tế của Hưng** ở branch `feat/hung-data-experiments`:
`run.json` + `validation_scores.npz`. Đây là đường bàn giao chính; xem
[`hung-integration.md`](hung-integration.md) để chạy chung và xác nhận API.
Không cần Hưng đổi NPZ sang CSV. Phần CSV dưới đây là định dạng đơn giản cho
demo hoặc runner khác. Kết quả 120 lượt thật hiện có ở
[`reports/week1-validation`](../reports/week1-validation/summary.md).

Reader hiện đã đối chiếu HEAD `e651dea`: kiểm `metrics.json` với điểm tính lại
ở tolerance `1e-12`, từ chối status complete thiếu file metrics hoặc tổng
`fit_plus_score` sai. Lưu requested/effective parameters, tên cột giữ lại,
backend thực và `split_content_sha256`. Dùng content hash để so split qua hệ
điều hành; vẫn kiểm file SHA-256 cho toàn vẹn artifact và ID/nhãn thực tế.

Mỗi lượt chạy là một thư mục có `run.json` và `predictions.csv`. Dùng hàm
`write_run` để ghi đúng định dạng; đây là giao diện mới cho runner, không phải
khẳng định runner của Người 3 đã tích hợp.

```text
results/validation-raw/
  breastw/ecod/0/run.json
  breastw/ecod/0/predictions.csv
  breastw/ecod/1/...
  breastw/iforest/0/...
  ...
```

Ví dụ `run.json` (thay các giá trị mô tả bằng thông tin thật):

```json
{
  "schema_version": 1,
  "is_demo": false,
  "dataset": "breastw",
  "dataset_source": "URL nguồn và phiên bản/checksum dữ liệu",
  "model": "ecod",
  "seed": 0,
  "split": "validation",
  "protocol": "fixed_train",
  "split_id": "SHA256 danh sách ID train/validation/test và cấu hình chia",
  "score_direction": "higher",
  "source_commit": "SHA commit mã nguồn thực sự dùng để chạy",
  "backend": "numpy",
  "params": {},
  "preprocessing": "median+standard-scaler; fit train only; mô tả cột hằng",
  "hardware": "OS, CPU, RAM, số luồng",
  "versions": {"python": "phiên bản thực tế", "numpy": "phiên bản thực tế", "sklearn": "phiên bản thực tế"},
  "fit_seconds": 0.012,
  "score_seconds": 0.003,
  "threshold": 8.5,
  "threshold_source": "train",
  "threshold_rule": "quantile(train_scores,0.95); score >= threshold"
}
```

Thời gian trong ví dụ JSON chỉ minh họa schema, không phải số thực nghiệm.
`threshold` là tùy chọn: nếu chưa có thì vẫn tạo bảng AP/AUC, nhưng báo rõ chưa thể
phân loại ví dụ TP/FP/FN. Chỉ khai báo `threshold_source="train"` khi đúng là ngưỡng
đã chốt từ train; chương trình không thể suy ra nguồn ngưỡng từ điểm validation.
Ngưỡng lưu theo chiều điểm thô; reporter sẽ đổi chiều cùng điểm khi cần.
Ghi `threshold_rule` để người rà kiểm chứng được, không điều chỉnh ngưỡng theo ví dụ validation.

```csv
row_id,y_true,score,x__temperature,x__torque
original-row-10,0,1.2,298.1,40.2
original-row-24,1,9.3,310.4,71.6
```

`row_id` phải là ID hàng trong dữ liệu gốc, không reset về 0..n trong từng phương pháp.
Các cột `x__...` tùy chọn giữ giá trị đặc trưng để đọc ví dụ. Ghi rõ đó là giá trị
gốc hay sau tiền xử lý; không thêm ID hoặc nhãn như một đặc trưng của detector.
Reporter không dùng các cột đặc trưng để tính metric.

```python
from ecod_lab.evaluation.artifacts import write_run

# metadata lấy từ cấu hình/log; y_validation tách khỏi đầu vào detector.
write_run(run_directory, metadata, validation_original_row_ids,
          y_validation, validation_scores,
          features={"x__temperature": validation_temperature})
```

Thời gian dùng `time.perf_counter()`: đo riêng `fit(X_train)` và
`decision_function(X_validation)`. Tổng bằng fit + score, không tính đọc dữ liệu,
tiền xử lý, tính metric, vẽ hình hoặc chọn ngưỡng. Không gộp thời gian này với số
paper nếu khác máy hoặc cách đo. HBOS phải ghi `model.backend_` sau fit;
LOF ghi `n_neighbors_used_` vào thông tin cấu hình khi bị giảm trên train nhỏ.

`protocol="fixed_train"` dành cho 120 lượt chính. Quy trình tái hiện có thể đặt
`paper_batch` hoặc `pyod_combined` và để thư mục riêng; reporter phân nhóm theo
protocol, không tính chung trung bình. Một lần chạy chỉ có một model/backend.
Kết quả ECOD PyOD cần tên model riêng (`ecod_pyod`), không nhận là `ecod` paper.

## Tổng hợp và kiểm tra công bằng

```powershell
$env:PYTHONPATH = "src"
python -m ecod_lab.evaluation.report --input results/validation-raw --output reports/validation
# Nghiệm thu cuối tuần: bắt buộc đúng 120 lượt thật, đủ seed 0-4.
python -m ecod_lab.evaluation.report --input results/validation-raw --output reports/validation-final --require-complete
```

Đầu ra phải là thư mục mới/rỗng để tránh hình cũ lẫn vào báo cáo mới.
Các tên dataset chuẩn là `breastw`, `cardio`, `mammography`, `satimage-2`,
`ionosphere`, `ai4i`; tên mô hình là `ecod`, `iforest`, `lof`, `hbos`.

Chương trình tính lại metric từ từng vector điểm, không lấy metric gõ sẵn trong JSON.
Trong mỗi dataset/model/protocol: trung bình số học và **SD mẫu** (`ddof=1`)
qua 5 seed; nếu chỉ một lượt thì SD để trống, không giả định bằng 0. Có bảng độ phủ
và số lượt thực tế, không che việc thiếu seed. Không gộp các hàng validation qua
nhiều seed thành một tập lớn vì các lần chia có thể chồng lấp. SD không phải CI,
không chứng minh khác biệt có ý nghĩa thống kê và không gọi là năm test độc lập.

Reporter từ chối lượt trùng, trộn demo/thật, khác danh sách ID/nhãn/tiền xử lý
giữa mô hình trong cùng dataset+seed, hoặc backend/tham số/môi trường/commit thay
đổi giữa seed trong cùng nhóm. `random_state` được phép đổi theo seed.
Reporter từ chối mọi artifact có `split="test"`. Người 3 vẫn chịu trách nhiệm
kiểm tra train/validation/test không trùng nhau và tiền xử lý chỉ fit train;
reporter không có dữ liệu train/test để kiểm chứng lại các điều kiện đó.

Trong lần nghiệm thu mới, verifier của Hưng được chạy trong checkout tích hợp
với raw data/split để kiểm thêm những điều kiện này: đủ 120 NPZ, 30 split,
test cố định không giao validation, preprocessing và feature mapping đúng.
Bằng chứng nhỏ ở [`integration-check-hung-head.json`](integration-check-hung-head.json).

Đầu ra:

| File | Nội dung |
|---|---|
| `per_run.csv` | Metric từng seed, số mẫu, số bất thường, thời gian, artifact gốc |
| `summary.csv` | Trung bình/SD AP, ROC-AUC, fit/score/total và prevalence |
| `summary.md` | Bảng, độ phủ, ví dụ ECOD và hình có thể đọc ngay |
| `summary.tex` | Bảng LaTeX tự sinh, dùng trong báo cáo IEEE |
| `examples.json` | ID hàng, nhãn, điểm, ngưỡng, đặc trưng của ví dụ ECOD |
| `dataset-*.png` | AP/AUC/thời gian với thanh SD theo từng dataset |
| `curves-*.png` | PR/ROC của ECOD theo từng seed và protocol |
| `provenance.json` | Metadata từng lượt và SHA256 của toàn bộ file đầu vào |

## Chọn và phân tích ví dụ

Với mỗi lượt ECOD có ngưỡng từ train: chọn hai TP có điểm cao nhất, một FP điểm
cao nhất và một FN điểm thấp nhất; nếu thiếu FP hoặc FN thì lấy lỗi còn lại.
ID phá hòa để lần chạy lại chọn cùng ví dụ. Nếu dữ liệu không có đủ TP/lỗi,
báo số thực tế, không bịa ví dụ. Việc chọn này mang tính mô tả các trường hợp
điển hình/cực đoan, không phải mẫu ngẫu nhiên đại diện cho toàn bộ dữ liệu.

Khi viết nhận xét: đối chiếu đặc trưng với phân phối train, giải thích vì sao
đuôi biên có thể giúp TP và cũng có thể gây FP; kiểm tra FN có nằm giữa phân
phối hay chỉ lạ theo tương quan. Không nhận các giả thuyết là nguyên nhân đã
chứng minh. Không tối ưu ngưỡng/thuật toán dựa trên bốn ví dụ này rồi báo như
đánh giá cuối độc lập.

Kết quả thật được phân tích trong [`reports/validation-analysis.md`](../reports/validation-analysis.md),
với [đóng góp từng cột của 24 ví dụ](../reports/week1-cases/cases.md).
Ví dụ chạy trên dữ liệu minh họa được phân tích riêng trong
[`reports/demo-analysis.md`](../reports/demo-analysis.md). Các con số đó không
thay thế sáu bộ dữ liệu tuần 1.

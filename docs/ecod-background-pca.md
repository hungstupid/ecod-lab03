# ECODBackground kết hợp PCA

## Mục đích và phạm vi

ECODBackground chấm độ hiếm theo từng cột. Một mẫu có thể không cực trị ở
từng cột nhưng bất thường trong quan hệ giữa chúng. Nhánh PCA cung cấp các
tọa độ là tổ hợp tuyến tính của cột, rồi một ECODBackground khác chấm độ hiếm
theo từng trục. Điểm gốc được giữ để tiếp tục dùng thông tin trên cột ban đầu.
Đây là phương án nhóm thử nghiệm, không phải công thức ECOD trong paper; điểm
khớp ví dụ và test chưa chứng minh chất lượng dự đoán tốt hơn.

Issue 18 ghi đặc tả PCA/tie từ tài liệu nghiên cứu `ECOD_Tai_lieu_nghien_cuu_Background_PCA.pdf`. Pilot có đối chứng chấm trong không gian PCA riêng, ghép 50/50 và ghép với phép xoay ngẫu nhiên. [Pilot và bằng chứng](../reports/week3/README.md#pilot-tuần-3).

### Đối chiếu phương pháp trước

SPAD+ của Aryal và cộng sự nối `d` cột gốc với `d` thành phần PCA để chấm
trên `2d` đặc trưng. Phương trình (5) cộng các log khối lượng histogram
`log((count+1)/(n+b))`, với `b` là số bin. Trọng số log bằng nhau và
khối lượng ước lượng theo bin. Nghiên cứu địa hóa của Shahrestani và
Sanislav biến đổi dữ liệu thành phần bằng centered log-ratio, chọn bảy
trục theo scree plot và so sánh chạy ECOD trên dữ liệu gốc, PCA và ICA như
các phương án riêng. [SPAD+, §3, phương trình 5](https://arxiv.org/html/1909.12702#S3) · [Nghiên cứu địa hóa, phần ECOD và PCA/ICA](https://researchonline.jcu.edu.au/84276/).

Nhóm dùng hai bộ ECDF Background học riêng, có trọng số trái/phải từ A/N
riêng. Hai nhánh được chia theo `d` và theo hạng số `r` rồi ghép 50/50, nên
trọng số cấp nhánh giữ cố định khi số trục thay đổi. PCA là phép đổi trục
tuyến tính. Các trục mất tương quan tuyến tính trên train vẫn có thể phụ
thuộc nhau. Điểm mới trong phạm vi đồ án là công thức ghép hai bộ chấm A/N,
với đối chứng từng nhánh và phép xoay ngẫu nhiên. [Đánh giá ngoài tập phát triển](../reports/week4/README.md).

## API và thứ tự xử lý

Runner `experiments/run_validation.py` đã gọi `make_preprocessor()`: điền
trung vị train, bỏ cột hằng trên train, sau đó chuẩn hóa bằng thống kê train.
Model nhận **dữ liệu đã qua tiền xử lý**; không gọi thêm preprocessor trong
model. Đầu vào là mảng hai chiều hữu hạn, mỗi hàng là một mẫu, số cột query
phải bằng số cột sau xử lý của train. Nhãn chỉ dùng ở bước đánh giá bên ngoài.

```python
from ecod_lab.data.preprocessing import make_preprocessor
from ecod_lab.models import ECODBackgroundPCA

prep = make_preprocessor()
X_train_ready = prep.fit_transform(X_train)   # chỉ fit trên train
X_val_ready = prep.transform(X_val)
model = ECODBackgroundPCA().fit(X_train_ready)
scores = model.decision_function(X_val_ready) # điểm cao = đáng nghi hơn
details = model.explain(X_val_ready)
```

Với runner đã tiền xử lý, truyền thẳng `X_train_ready` và `X_val_ready` cho
model. Cấu hình model trong JSON của runner:

```json
{
  "name": "ecod-background-pca",
  "factory": "ecod_lab.models:ECODBackgroundPCA",
  "parameters": {},
  "score_direction": "higher"
}
```

`details` có `original_scores`, `pca_scores` trước khi chia số chiều;
`original_normalized`, `pca_normalized` sau khi chia; `scores` là điểm ghép;
`original_contributions` và `pca_contributions` là điểm từng cột/trục trước
khi chia chiều; `pca_coordinates` và hai xác suất đuôi PCA giúp giải thích.
Ma trận hệ số `model.components_` có dạng `(r, d)`; hàng k là hệ số của trục k
trên các cột **sau tiền xử lý**. Dùng `prep["nonconstant"].get_support(indices=True)`
để ánh xạ các hệ số về cột gốc trước khi bỏ cột hằng. `model.n_components_` là
số trục giữ lại. Với trục k, phần đóng góp vào điểm ghép bằng
`0.5 * details["pca_contributions"][:, k] / r`.

Hệ số PCA cho biết tổ hợp cột tạo ra trục, còn xác suất đuôi/điểm trục cho
biết tọa độ của mẫu hiếm thế nào theo train. Hệ số lớn không tự chứng minh mẫu
bất thường. Dấu trục có thể đảo giữa các phép SVD; khi so sánh cần ghi phiên
bản thư viện và đối chiếu tổ hợp lẫn tọa độ, không chỉ so dấu hệ số.

## Công thức và trường hợp biên

Cho train đã tiền xử lý có `n` dòng và `d` cột. PCA dùng scikit-learn
`PCA(svd_solver="full")`, chỉ fit train. Gọi `s_k` là giá trị kỳ dị, giữ
mọi trục thỏa `s_k > s_1 * max(n, d) * eps(float64)`, kể cả trục phương sai
nhỏ còn trên ngưỡng; số trục giữ là `r`. Trên từng trục, trừ trung bình PCA
train, chiếu vào vector trục rồi chia cho `s_k / sqrt(n - 1)`. Làm tròn cả
train lẫn query tới 12 chữ số thập phân trước khi chấm ECDF. Ở độ lớn mà
`float64` đã mất độ phân giải dưới 1, code giữ tọa độ hữu hạn nếu thao tác
làm tròn có thể tràn. Fit hoặc chiếu vượt miền biểu diễn báo `ValueError`.
Các tọa độ bằng
nhau sau làm tròn được xem là tie theo ECODBackground. Làm tròn có thể gộp
những giá trị rất gần nhau. Code cộng tích theo cùng thứ tự cho từng dòng
để tránh phép chiếu phụ thuộc kích thước batch. Sai số rất nhỏ có thể
tăng khi chia cho độ lệch chuẩn thấp, đủ làm lệch các giá trị hòa.

Hai model `ECODBackground(reference_mode="train")` được fit độc lập: một
trên cột đã xử lý, một trên tọa độ PCA. Mỗi nhánh tự tạo A từ điểm mồi train
ở phân vị 90% trở lên, N là phần còn lại, tự học trọng số; mọi tie tại ngưỡng
đều vào A. Dùng smoothing `(count + 1)/(n + 1)`, `epsilon=1e-12`, fallback
trọng số 0,5 nếu `|A| < 2` hoặc `|N| < 3`, đúng bản tuần 2. Điểm cuối:

```text
S = 0.5 * S_gốc / d + 0.5 * S_PCA / r
```

`d` là số cột **sau** preprocessor; `r` là số trục giữ lại. Không dùng nhãn,
validation hoặc test để fit preprocessor, PCA, hai tập tham chiếu hay hai bộ
trọng số. Chấm một mẫu hoặc trong batch dùng cùng train. Nếu mọi cột model
nhận đều hằng, hạng PCA bằng 0 và `fit` báo lỗi rõ; preprocessor chung cũng
báo lỗi khi không còn cột nào. Cột trùng hoặc phụ thuộc tuyến tính làm giảm
`r`; không chia cho giá trị kỳ dị bằng 0. Nếu có train ít hơn hai dòng, chiều
sai hoặc dữ liệu không hữu hạn sau tiền xử lý, model báo lỗi.

## Ví dụ hai cột: trục tổng và trục hiệu

Để tính dễ theo dõi, xem các giá trị sau là dữ liệu **đã tiền xử lý**, có 8
dòng train và query `q=(2,-2)`:

| Hàng | x | y |
|---:|---:|---:|
| 1 | -3 | -2 |
| 2 | 2 | 3 |
| 3 | -0.5 | 0.5 |
| 4 | -1 | -1 |
| 5 | 3 | 2 |
| 6 | 0.5 | -0.5 |
| 7 | 1 | 1 |
| 8 | -2 | -3 |

Trung bình hai cột là 0. Trong lần chạy mẫu, PCA chọn trục 1 là
`(x+y)/sqrt(2)` và trục 2 là `(-x+y)/sqrt(2)`. Độ lệch chuẩn train trên hai
trục lần lượt là `sqrt(54/7)` và `sqrt(3/7)`. Do đó tọa độ sau chuẩn hóa là
`z1=(x+y)*sqrt(7/108)`, `z2=(-x+y)*sqrt(7/6)`. Các tọa độ train là:

| Hàng | z1 | z2 |
|---:|---:|---:|
| 1 | `-5*sqrt(7/108)` | `sqrt(7/6)` |
| 2 | `5*sqrt(7/108)` | `sqrt(7/6)` |
| 3 | 0 | `sqrt(7/6)` |
| 4 | `-2*sqrt(7/108)` | 0 |
| 5 | `5*sqrt(7/108)` | `-sqrt(7/6)` |
| 6 | 0 | `-sqrt(7/6)` |
| 7 | `2*sqrt(7/108)` | 0 |
| 8 | `-5*sqrt(7/108)` | `-sqrt(7/6)` |

Với query, `z1=0`, `z2=-4*sqrt(7/6) ≈ -4.320494`. Trục hiệu cho thấy
query lệch khỏi quan hệ hai cột cùng tăng, dù từng giá trị `2` và `-2` đều có
trong phạm vi train. Trong cả hai nhánh A/N và phân phối train đối xứng qua 0;
trọng số trái/phải học được là 0,5 trên mỗi chiều. Với phiên bản thư viện đã
kiểm tra, ngưỡng điểm mồi nhánh gốc là khoảng `2.720473`, nhánh PCA là
`1.909543`; cả hai chọn A gồm hàng 1, 2, 5, 8 (kể cả các điểm hòa ngưỡng),
N gồm hàng 3, 4, 6, 7. Mỗi nhóm có 4 phần tử, nên không dùng fallback.
Trong từng nhóm, trung bình điểm đuôi trái bằng trung bình điểm đuôi phải ở
mỗi chiều; hai tỷ số trái/phải bằng nhau và chuẩn hóa thành trọng số 0,5.
Ví dụ riêng nhánh gốc: trung bình A hai đuôi khoảng `0.680118`, trung bình N
hai đuôi khoảng `0.513874`; mỗi tỷ số xấp xỉ `1.323511`.

Với mỗi đuôi, lấy số phần tử train thỏa `<=` hoặc `>=`, cộng 1 rồi chia 9:

| Biểu diễn | Chiều query | Số `<=` | Số `>=` | `F_trái` | `F_phải` | Đóng góp `-0.5 ln(F_trái)-0.5 ln(F_phải)` |
|---|---:|---:|---:|---:|---:|---:|
| Gốc | x = 2 | 7 | 2 | 8/9 | 3/9 | `ln(27/8)/2` |
| Gốc | y = -2 | 2 | 7 | 3/9 | 8/9 | `ln(27/8)/2` |
| PCA | z1 = 0 | 5 | 5 | 6/9 | 6/9 | `ln(3/2)` |
| PCA | z2 < min(train) | 0 | 8 | 1/9 | 9/9 | `ln(3)` |

Vậy `S_gốc=ln(27/8)=1.216395324324`,
`S_PCA=ln(3/2)+ln(3)=1.504077396776`, `d=r=2` và
`S=0.5*S_gốc/2 + 0.5*S_PCA/2 = 0.680118180275`.
Chạy `tests/ecod_background_pca_example.py` để đối chiếu. Nếu SVD đảo dấu
trục, các xác suất trái/phải tương ứng đổi chỗ; điểm ví dụ vẫn như trên.

## Chi phí, giới hạn và smoke test

Với `n` dòng train, `d` cột sau xử lý, `r` trục và `m` query: full SVD cần
khoảng `O(n*d*min(n,d))` phép tính và lưu ít nhất ma trận train cùng các ma
trận SVD. Phần chiếu là `O(n*d*r)` khi fit và `O(m*d*r)` khi chấm.
Hai ECODBackground phải sắp xếp
train và tính ECDF theo `d+r` chiều, khoảng `O((d+r)*n*log(n))` khi fit và
`O((d+r)*m*log(n))` khi chấm. Bộ nhớ còn phụ thuộc thư viện SVD và mảng tạm.

Chia theo số chiều cân bằng số hạng trong tổng. Phân phối điểm giữa hai nhánh
vẫn có thể lệch về độ phân tán hoặc độ hiếm ở phần đỉnh. Nhánh PCA giúp khi
điểm cao trên các tổ hợp tuyến tính bổ sung được những mẫu dương bị xếp thấp
trên cột gốc. Nhánh này có thể đẩy các mẫu dương đang ở đầu danh sách xuống,
như trên HTRU2. Trục phương sai nhỏ có thể đưa nhiễu hoặc sai số lên thang
đáng kể sau khi chuẩn hóa. Dữ liệu tuần 4 cho biết nhánh nào xếp hạng kém hơn
trên các snapshot đó. Vai trò riêng của phép xoay, chuẩn hóa và trọng số cần
đối chứng khác để nhận diện. [Kết quả ba nhánh](../reports/audit/experimental-analysis.md#cải-tiến-2--ecodbackgroundpca).

Smoke thực tế: `odds-arrhythmia` trong Extended30, SHA-256 nguồn
`e4d47e499591ae31e5d7f0cd983367092353eac240f48e14c9b36457edb3460d`,
452 × 274, test seed 2026, split seed 0; train sau xử lý 270 × 246,
validation 91, `r=230`. Python 3.12.6, NumPy 2.5.4, scikit-learn 1.9.1;
preprocessing 0.030 s, fit 0.103 s, score validation 0.026 s;
`tracemalloc` đỉnh 9.95 MiB và peak working set của tiến trình Windows
132.03 MiB (gồm cả thư viện và dữ liệu đã nạp). `tracemalloc` không thay thế
đo bộ nhớ toàn tiến trình hay toàn bộ vùng nhớ native BLAS. Không chấm test.
Một lượt kiểm tra không thay cho benchmark đầy đủ, và thời gian phụ thuộc máy.

## Chạy kiểm tra

Sau khi chuyển sang nhánh mới từ `origin/main`, chạy từ gốc repository trên
PowerShell; Python cần NumPy, SciPy và scikit-learn:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -p "test_ecod_background_pca.py" -v
python tests/ecod_background_pca_example.py
python -m compileall -q src tests
```

Kỳ vọng 8 test đạt; ví dụ in `original_score = 1.216395324324`,
`pca_score = 1.504077396776`, `combined_score = 0.680118180275` và PASS.
`compileall -q` không in gì khi thành công. Smoke test trên dữ liệu Extended30
và split seed 0, không chấm test:

```powershell
python tests/ecod_background_pca_smoke.py --dataset odds-arrhythmia --seed 0 --data-dir data --download
```

Nguồn được kiểm checksum theo manifest; có thể bỏ `--download` nếu đã có file.

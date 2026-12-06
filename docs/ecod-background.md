# ECOD hiệu chỉnh nền hai đuôi

`ECODBackground` gồm model, API để Hưng tích hợp, ví dụ và kiểm chứng.
Nguồn là tài liệu nội bộ *ECOD: trọng số hai đuôi có hiệu chỉnh nền*
(`ECOD_Hieu_chinh_nen_hai_duoi.pdf`, trang 1–2). Đây là phương án thử nghiệm
của nhóm, chưa phải công thức trong paper ECOD hay một công bố mới.

`ECODPaper` được giữ riêng. Thông tin paper, nơi xuất bản và nguồn ở
[ecod-paper.md](ecod-paper.md). Ví dụ mới được tính đầy đủ trong
[ecod-background-example.md](ecod-background-example.md).

## 1. Bài toán và trực giác

Đầu vào train là ma trận `(n, d)` không có nhãn thật. Khi chấm ma trận query
`(m, d)`, model trả vector `(m,)`; điểm lớn hơn biểu thị mức bất thường cao hơn.
Model chưa cung cấp ngưỡng hoặc nhãn 0/1.

Một phía đuôi có điểm cao trong nhóm đáng nghi chưa đủ để ưu tiên phía đó:
điểm của nhóm nền cũng có thể cao. Phương pháp đo mức tăng tương đối giữa hai
nhóm rồi học trọng số trái/phải trong từng cột. Trọng số chỉ học từ train.

## 2. Công thức và quy tắc đã chốt

### 2.1. Điểm đuôi có làm trơn

Với tập tham chiếu `B` có `b` dòng và giá trị `z` ở cột `j`:

```text
c_L(j,z;B) = số dòng t trong B thỏa t[j] <= z
c_R(j,z;B) = số dòng t trong B thỏa t[j] >= z
F_L(j,z;B) = (1 + c_L(j,z;B)) / (b + 1)
F_R(j,z;B) = (1 + c_R(j,z;B)) / (b + 1)
L_j(z;B)   = -ln(F_L(j,z;B))
R_j(z;B)   = -ln(F_R(j,z;B))
```

Đếm cả giá trị bằng nhau ở cả hai phía. Mẫu số là **`b + 1`**, đúng PDF,
không phải `b + 2`. Xác suất thuộc `[1/(b+1), 1]` nên log hữu hạn. L/R là
điểm cực trị biên, không phải xác suất một dòng là bất thường.

### 2.2. Điểm mồi và nhóm A/N

Toàn bộ bước học dùng `B = X_train`. Skewness dùng công thức của `ECODPaper`:

```text
mu_j    = sum_i X[i,j] / n
m3_j    = sum_i (X[i,j] - mu_j)^3 / n
s2_j    = sum_i (X[i,j] - mu_j)^2 / (n-1)
gamma_j = m3_j / (s2_j)^(3/2) nếu s2_j > 0; bằng 0 với cột hằng

t[i,j] = L[i,j] + R[i,j]     nếu gamma_j == 0
       = max(L[i,j], R[i,j]) nếu gamma_j != 0
e[i]   = sum_j t[i,j]
```

Đây là quy tắc theo từng cột mà PDF mô tả theo PyOD, **khác** phép
`max(O_left, O_right, O_auto)` của `ECODPaper`. Skewness ở đây chỉ phân biệt
đúng bằng 0 với khác 0; dấu âm/dương không trực tiếp chọn trọng số mới.

Lấy `q = quantile(e, 0.9, method="linear")`. Với dãy đã sắp xếp, chỉ số từ 0,
`h = (n-1)*0.9`; nội suy giữa vị trí `floor(h)` và `ceil(h)`.

```text
A = {i: e[i] >= q}
N = {0, ..., n-1} \ A
```

Giữ **tất cả** dòng hòa ngưỡng; A không nhất thiết đúng 10% train. A/N là nhóm
giả định, không phải nhãn thật. Phân vị 90% chỉ dùng học trọng số, không phải
contamination hay ngưỡng phân loại cuối.

### 2.3. Hiệu chỉnh nền

Tính bốn trung bình và hai tỷ số theo từng cột:

```text
mean_LA[j] = sum_{i in A} L[i,j] / |A|
mean_LN[j] = sum_{i in N} L[i,j] / |N|
mean_RA[j] = sum_{i in A} R[i,j] / |A|
mean_RN[j] = sum_{i in N} R[i,j] / |N|

epsilon    = 1e-12
alpha_L[j] = (mean_LA[j] + epsilon) / (mean_LN[j] + epsilon)
alpha_R[j] = (mean_RA[j] + epsilon) / (mean_RN[j] + epsilon)
```

Alpha lớn hơn 1 nghĩa là **trung bình điểm đuôi** ở A cao hơn nền; không có
nghĩa nguy cơ bất thường tăng từng ấy lần. Không gọi đây là likelihood ratio
hay relative risk. Epsilon tránh chia 0, không bảo đảm tỷ số ổn định khi nền
gần 0. Nếu nhóm rỗng, trung bình nhóm đó và các alpha không xác định; API trả
`None`, không giả vờ trung bình bằng 0.

### 2.4. Trọng số và điểm cuối

Nếu **`|A| < 2` hoặc `|N| < 3`**, đặt mọi cột `w_L = w_R = 0.5` theo PDF;
`weight_fallback_ = True`. Nếu đủ nhóm:

```text
w_L[j] = alpha_L[j] / (alpha_L[j] + alpha_R[j])
w_R[j] = 1 - w_L[j]
```

Code dùng công thức tích tương đương ở trang 2 PDF để tránh dùng tỷ số lớn
làm trung gian khi tính w:

```text
p[j]   = (mean_LA[j] + epsilon) * (mean_RN[j] + epsilon)
r[j]   = (mean_RA[j] + epsilon) * (mean_LN[j] + epsilon)
w_L[j] = p[j] / (p[j] + r[j])

contribution[j] = w_L[j] * L_j(z;B) + w_R[j] * R_j(z;B)
S(z)            = sum_j contribution[j]
```

Không cộng epsilon thêm lần nữa vào `p + r`. Alpha vẫn được lưu để giải
thích. `w_L + w_R = 1` **trong mỗi cột**; đây không phải trọng số giữa các
feature. Hai alpha cùng bằng 1 cho w=0.5 nhưng cột vẫn có thể góp điểm;
phương pháp không khử triệt để nhiễu nền.

## 3. Hai chế độ tham chiếu

| Giai đoạn | `reference_mode="train"` — mặc định | `reference_mode="train_query"` |
|---|---|---|
| Tạo e, A/N và w | Chỉ train | Chỉ train |
| ECDF khi chấm | Train cố định | Nối train với toàn bộ query hiện tại |
| Mẫu số khi chấm | `n + 1` | `n + m + 1` |
| Thêm query khác có đổi điểm dòng đang chấm? | Không | Có thể có |
| Sau chấm có đổi train, skewness, nhóm, w? | Không | Không |

`train_query` **nối hàng**, giữ số lần xuất hiện; không hợp loại trùng. Query
bằng train vẫn tạo tham chiếu `2*n` hàng, không tự động loại bản sao.
`decision_scores_` luôn là điểm train tính lúc fit theo train cố định. Vì
vậy ở chế độ `train_query`, `decision_function(X_train)` có thể khác thuộc
tính này; muốn lấy điểm train ban đầu thì đọc `decision_scores_`.

Benchmark chính thức dùng `reference_mode="train"`. Các lượt validation
giữ cùng dữ liệu, splits và preprocessing cho ECODPaper và ECODBackground.
Một thử nghiệm nội bộ trước đây dùng ECDF nối train với validation, tương ứng
chế độ `train_query`. Xem [protocol chính thức](week2-handoff.md).

## 4. Trường hợp đặc biệt

| Trường hợp | Quy tắc |
|---|---|
| Giá trị trùng | Đếm mọi giá trị bằng z ở cả hai phía; các dòng giống nhau có điểm giống nhau trong cùng tham chiếu. |
| Cột hằng trên train | Skewness=0, L/R trên train=0, w hai phía=0.5 kể cả khi các cột khác học được w. |
| Query khác giá trị cột hằng | Chế độ train: một phía bằng `1/(n+1)`, cột góp `0.5*ln(n+1)`; không bỏ cột ngầm. |
| Cột không hằng nhưng skewness=0 | Điểm mồi dùng L+R; không dùng tolerance biến các số gần 0 thành đúng 0. |
| Tất cả e bằng nhau | A là tất cả train, N rỗng; dùng w=0.5, không tính trung bình nhóm rỗng. |
| Nhóm quá nhỏ | Dùng w=0.5; xem `group_counts_` và `weight_fallback_`. |
| Query ngoài min/max, chế độ train | `z > max`: F_L=1, F_R=`1/(n+1)`; `z < min`: ngược lại. Điểm bão hòa, không tăng theo khoảng cách vượt train. |
| Query ngoài min/max, chế độ train_query | Đếm trên tập nối, query nằm trong tham chiếu; không áp dụng mẫu số/bão hòa train cố định. |
| Đầu vào sai | Cần số hữu hạn 2D, ít nhất 2 hàng fit, 1 hàng query, ít nhất 1 cột và số cột giữ nguyên. Sai đầu vào là `ValueError`, chấm trước fit là `RuntimeError`. |

## 5. API bàn giao cho Hưng

Hai model ECOD chỉ cần **NumPy >= 1.22**. Model mới kế thừa validation,
sao chép/sắp xếp tham chiếu và skewness từ `ECODPaper` của dự án. Không sửa
model gốc, không sao chép code PyOD và không cần cài PyOD để dùng model mới.

```python
from ecod_lab.models import ECODPaper, ECODBackground

# Các ma trận đều chỉ chứa feature, tiền xử lý chỉ fit trên train.
original = ECODPaper().fit(X_train)
adjusted = ECODBackground(reference_mode="train").fit(X_train)
scores = adjusted.decision_function(X_validation)  # (n_validation,)
details = adjusted.explain(X_validation)           # đóng góp từng cột

batch_model = ECODBackground(reference_mode="train_query").fit(X_train)
batch_scores = batch_model.decision_function(X_validation)  # lượt/protocol riêng

metadata = {
    **adjusted.params,
    "group_counts": adjusted.group_counts_,
    "weight_fallback": adjusted.weight_fallback_,
    "weights_left": adjusted.weights_left_.tolist(),
    "weights_right": adjusted.weights_right_.tolist(),
}
```

| Thành phần | Nội dung |
|---|---|
| `fit(X)` | Học từ train, trả chính model; không nhận y. |
| `decision_function(X)` | Vector `(m,)`, lớn hơn nghĩa là bất thường hơn. |
| `params` | Dict `reference_mode`, `quantile=0.9`, `epsilon=1e-12` để ghi cấu hình. |
| `get_params(deep=True)` | Dict constructor, chỉ có `reference_mode`; ghi hằng số công thức qua `params`. |
| `explain(X)` | Ma trận `(m,d)`: `left_probabilities`, `right_probabilities`, `left_scores`, `right_scores`, `contributions`; vector `scores`; `reference_size`, `reference_mode`. |
| `seed_scores_`, `seed_threshold_` | Điểm mồi train và ngưỡng phân vị. |
| `suspect_mask_`, `background_mask_`, `group_counts_` | Mask boolean và số dòng trong A/N. |
| `mean_left_A_`, `mean_left_N_`, `mean_right_A_`, `mean_right_N_` | Bốn vector trung bình; None khi nhóm tương ứng rỗng. |
| `alpha_left_`, `alpha_right_` | Tỷ số theo cột; None khi thiếu nhóm. |
| `weights_left_`, `weights_right_`, `weight_fallback_` | Vector trọng số và cờ phương án 0.5. |
| `decision_scores_` | Điểm train theo train cố định. |

Runner gọi `ECODBackground` trực tiếp qua trường `factory` trong cấu hình tuần 2. Factory `make_model` phục vụ ba baseline scikit-learn/PyOD. [Cấu hình Main6](../experiments/week2-background-main6.json).

## 6. Độ phức tạp của code

Với `n` dòng train, `d` cột, `m` dòng query:

| Bước | Thời gian | Bộ nhớ chính |
|---|---|---|
| Sao chép train, tính skewness | `O(nd)` | `O(nd)` |
| Sắp xếp từng cột train | `O(d*n*log(n))` | `O(nd)` |
| Hai số đếm cho n dòng train bằng tìm kiếm nhị phân | `O(d*n*log(n))` | `O(nd)` |
| Từ L/R: cộng e, tổng/trung bình nhóm, alpha và w | `O(nd)` cho tổng/trung bình; ngưỡng dùng `np.quantile` | `O(nd)` tổng thể, vector w `O(d)` |
| Chấm m dòng, train | `O(m*d*log(n))` | `O(md)` cho giải thích/điểm |
| Chấm m dòng, train_query | `O(d*(n+m)*log(n+m) + m*d*log(n+m))` | `O((n+m)*d)` |

Toàn bộ fit là `O(d*n*log(n))`, không gọi toàn bộ thuật toán là `O(nd)` chỉ
vì phần tính trọng số tuyến tính sau khi có L/R. Không có gradient hay bộ giải
tối ưu; trọng số được tính trực tiếp.

## 7. Kiểm chứng, giới hạn và nguồn

- Ví dụ mới: 10 × 2 không tăng cùng thứ tự, có x=2 trùng; hai dòng khác nhau
  hòa điểm mồi ở ngưỡng. A có 2 dòng nên thực sự học w thay vì dùng 0.5.
- [Script độc lập](../tests/ecod_background_example.py) dùng vòng đếm và math,
  không gọi helper của model để sinh kỳ vọng. Đối chiếu cả xác suất, L/R,
  skewness, e, A/N, trung bình, alpha, w và điểm cuối.
- [Unit test](../tests/test_ecod_background.py) kiểm tra thêm nhóm nhỏ/rỗng,
  cột hằng, cột đối xứng không hằng, mẫu ngoài train, phụ thuộc batch, sự bất
  biến thống kê đã học và đầu vào sai. Lệnh ở [tests/README.md](../tests/README.md).

Nhóm A có thể chọn sai; nền rất nhỏ có thể làm tỷ số lệch; trọng số hai phía
chưa mô hình hóa đầy đủ phụ thuộc giữa cột. Ngưỡng 90%, epsilon và kích thước
nhóm tối thiểu là các lựa chọn của phương án. Điểm thô giữa các model có thang
khác nhau, không dùng việc điểm của model này lớn hơn để kết luận tốt hơn.

Skewness kế thừa phép tính moment bằng `float64` của ECODPaper. Cột hằng thật
được nhận diện trực tiếp. Khi trị tuyệt đối làm phép tính moment có nguy cơ
tràn hoặc hụt số, chỉ cột bị ảnh hưởng được co giãn bằng lũy thừa dương của
2 trước khi tính lại. Điểm mồi vẫn áp dụng `gamma == 0` theo công thức.
Pipeline benchmark chuẩn hóa đặc trưng bằng tham số học riêng từ train.

Validation và held-out chính thức so sánh ECODBackground với ECODPaper trong từng split. Đối chứng bổ sung đo riêng tác dụng của làm trơn, cách gộp đuôi và việc học trọng số trên cùng các fold. [Kết quả, phản ví dụ và độ nhạy](../reports/audit/experimental-analysis.md).

**Đối chiếu EC-GKDE.** ACOD của Wang và cộng sự dùng hai ECDF bao gồm giá trị
hòa, với xác suất `count/n`. Sau chuẩn hóa min–max từng cột, tác giả đánh giá
KDE Gaussian tại các giá trị quan sát với băng thông
`h = (4/(3n))^(1/5) × σ`. Vị trí chuẩn hóa của giá trị có mật độ cực đại cho
`W_j`, và đuôi kia có trọng số `1 − W_j`. Điểm cuối lấy max của tổng trái,
tổng phải và tổng có trọng số. Mode của phân phối biên vì thế trực tiếp
quyết định hướng ưu tiên của một cột. [Wang và cộng sự, §2.2, phương trình 1–8](https://doi.org/10.1145/3725472.3725480).

ECODBackground kế thừa đếm đuôi và điểm log của ECOD. Phần nhóm đề xuất gồm
làm trơn `(count+1)/(n+1)`, dùng điểm mồi train để tạo A/N, lấy tỷ số trung
bình hai nhóm cho từng đuôi rồi chuẩn hóa thành cặp trọng số cộng bằng 1.
Tổng log có trọng số là điểm cuối duy nhất. Cách này học được độ tương phản
giữa nhóm nghi vấn và nền bằng các phép đếm và trung bình, với chi phí fit
chủ yếu ở bước sắp xếp. A bị nhiễm hoặc N có trung bình gần 0 có thể làm lệch
trọng số dù có epsilon. EC-GKDE chịu ảnh hưởng của vị trí mode và băng thông.
Đóng góp của nhóm nằm ở quy tắc ước lượng A/N và cách tổng hợp này. Ablation
định lượng riêng hai lựa chọn, vì riêng ý tưởng gán trọng số hai đuôi đã có
tiền lệ. [Code](../src/ecod_lab/models/ecod_background.py) · [Ablation](../reports/audit/experimental-analysis.md#cải-tiến-1--ecodbackground).

Nguồn:

1. Nhóm Lab03, *ECOD: trọng số hai đuôi có hiệu chỉnh nền*,
   trang 1–2: làm trơn, A/N, alpha, trọng số, fallback và protocol.
2. Nhóm Lab03, *Kế hoạch tuần 2*: phạm vi thuật toán, ví dụ và kiểm chứng.
   Công thức được chép đầy đủ ở đây để đọc không cần PDF riêng.
3. [ECODPaper của dự án](../src/ecod_lab/models/ecod_paper.py): code tái sử dụng
   cho validation/thống kê/skewness; [paper và PyOD upstream](ecod-paper.md#tài-liệu-tham-khảo).

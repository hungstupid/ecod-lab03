# ECOD: lý thuyết, triển khai và quy trình sử dụng

## Thông tin bài báo và bằng chứng xuất bản

Zheng Li, Yue Zhao, Xiyang Hu, Nicola Botta, Cezar Ionescu, George H. Chen,
“ECOD: Unsupervised Outlier Detection Using Empirical Cumulative Distribution
Functions,” *IEEE Transactions on Knowledge and Data Engineering*, tập 35,
số 12, trang 12181–12193, 2023. DOI:
[10.1109/TKDE.2022.3159580](https://doi.org/10.1109/TKDE.2022.3159580).
Bản preprint được đăng trên arXiv ngày 2/1/2022:
[arXiv:2201.00382v3](https://arxiv.org/abs/2201.00382v3). Trang arXiv ghi danh sách
tác giả, tóm tắt và nội dung. DOI xác định bản xuất bản đã qua phản biện.
Hồ sơ SCImago ghi IEEE TKDE ở Q1 và SJR 2,867 cho năm 2023.
[Hồ sơ tạp chí trên SCImago](https://www.scimagojr.com/journalsearch.php?q=17362&tip=sid).

Mục IV của paper dùng 30 bộ dữ liệu và biến thể ODDS/DAMI, 11 baseline,
60% train và 40% test trong 10 trials. Bảng IV–V ghi macro ROC-AUC/AP
của ECOD là 0.825/0.565, so với 0.809/0.538 của Isolation Forest. ECOD
đạt AUC 0.994 trên Breastw nhưng chỉ 0.485 trên Speech. Phần III của
[IEEE report](../reports/ieee/main.pdf) phân tích các trường hợp đó và nêu
riêng khác biệt về scoring so với PyOD và protocol của nhóm.
[Paper gốc, mục IV](https://arxiv.org/html/2201.00382v3#S4).

Tác giả dùng PyOD chạy một tiến trình trên Windows, Intel i5-8265U bốn nhân 1,60 GHz và RAM 8 GB. Bảng I nêu số dòng, số chiều và tỷ lệ ngoại lệ. Hai bản Shuttle được lấy mẫu 10.000 dòng. Mục IV không ghi mã seed, phiên bản PyOD, pipeline tiền xử lý chi tiết hoặc toàn bộ tham số baseline cho Bảng IV. [Paper, mục IV-A](https://arxiv.org/html/2201.00382v3#S4.SS1).

Các đối chứng đại diện gồm cách ly bằng cây (Isolation Forest), mật độ lân cận cục bộ (LOF), histogram biên (HBOS), góc hoặc khoảng cách lân cận (ABOD, KNN), phân cụm (CBLOF), biên một lớp (OCSVM), phép chiếu (PCA, LODA) và ensemble (LSCP, SUOD). AP cộng precision theo từng mức tăng recall, nhạy với chất lượng ở đầu bảng xếp hạng khi ngoại lệ hiếm. ROC-AUC đo xác suất xếp một điểm dương cao hơn một điểm âm với nửa điểm cho cặp hòa. Hai metric dùng toàn bộ thứ hạng. [Related work của paper](https://arxiv.org/html/2201.00382v3#S2) · [Cài đặt metrics](../src/ecod_lab/evaluation/metrics.py).

## Bài toán, đầu vào và đầu ra

ECOD giải bài toán phát hiện ngoại lệ không giám sát trên ma trận số
`X ∈ R^(n×d)`: mỗi hàng là một quan sát, mỗi cột là một đặc trưng. Mô hình
trả một điểm thực cho từng hàng; điểm cao hơn biểu thị quan sát bất thường
hơn. Điểm không phải xác suất và bản này không tự đặt ngưỡng hoặc nhãn nhị
phân. Nhãn thật, nếu có, chỉ được dùng ở bước đánh giá bên ngoài detector.

ECDF học từ phân phối đặc trưng nên nhóm có thể xếp hạng mẫu khi nhãn lỗi hiếm và các biến có thang đo khác nhau. ECOD được chọn vì các phép đếm đuôi có thể kiểm tra bằng tay, có đối chứng công khai để tái lập và có giới hạn rõ khi các cột phụ thuộc nhau.

## Ý tưởng và công thức

ECOD xấp xỉ phân phối biên của từng đặc trưng bằng ECDF. Với tham chiếu gồm
`n` hàng, đặc trưng `j` và giá trị truy vấn `z`:

```text
F_left(j, z)  = (1/n) Σ_i 1[X[i,j] ≤ z]
F_right(j,z) = (1/n) Σ_i 1[X[i,j] ≥ z]
```

Hai bất đẳng thức đều bao gồm trường hợp bằng nhau; do đó các giá trị trùng
được tính đầy đủ ở mỗi phía. Độ lệch của đặc trưng `j` dùng đúng hệ số trong
bài báo:

```text
gamma[j] = mean((X[:,j] - mean(X[:,j]))^3)
           / (sum((X[:,j] - mean(X[:,j]))^2)/(n-1))^(3/2)
```

Từ các xác suất biên, tính ba điểm trên mỗi quan sát `x`:

```text
O_left(x)  = -Σ_j log(F_left(j, x[j]))
O_right(x) = -Σ_j log(F_right(j, x[j]))

F_auto(j, x[j]) = F_left(j, x[j])  nếu gamma[j] < 0
                 = F_right(j,x[j])  nếu gamma[j] ≥ 0
O_auto(x) = -Σ_j log(F_auto(j, x[j]))

O(x) = max(O_left(x), O_right(x), O_auto(x))
```

Độ lệch âm chọn đuôi trái; độ lệch dương chọn đuôi phải. Bài báo nêu trường hợp
độ lệch bằng 0 có thể phá hòa theo một hướng; bản triển khai này chọn đuôi
phải. Nếu xác suất đuôi bằng 0, log không hữu hạn. Với tập tham chiếu hữu hạn,
bản triển khai chặn xác suất nhỏ nhất ở `1/n_reference`; quy tắc này không
đổi các xác suất của hàng nằm trong lô huấn luyện, nhưng giữ điểm hữu hạn khi
chấm mẫu ngoài miền. Cột hằng chính xác cho `gamma = 0`. Nếu thang dữ liệu làm
phép tính moment thông thường không biểu diễn được, code tính lại cột đó sau
khi co giãn bằng lũy thừa dương của 2. Tỷ số moment bất biến trước phép co
giãn dương, và quy tắc chọn đuôi vẫn dùng dấu của skewness.

Bài báo giả định các đặc trưng độc lập để tích các phân phối biên và phân
tích chi phí ECOD là `O(n d)` thời gian và bộ nhớ. Bản NumPy này sắp xếp tập
tham chiếu theo từng cột với chi phí `O(nd log n)` và chấm `m` mẫu bằng tìm kiếm
nhị phân với chi phí `O(md log n)`. ECOD dễ giải thích theo
từng đặc trưng, không cần tham số thuật toán, nhưng vẫn có các giới hạn:

- Ngoại lệ chỉ lệch theo tổ hợp nhiều chiều nhưng không nằm ở đuôi của bất kỳ
  đặc trưng riêng lẻ nào có thể bị bỏ sót.
- Giả định độc lập có thể không phù hợp khi các đặc trưng tương quan mạnh.
- Phân phối đa đỉnh hoặc dữ liệu mà ngoại lệ lẫn trong vùng thường có thể làm
  điểm đuôi kém phân biệt; bài báo ghi nhận ECOD giảm hiệu quả ở các trường hợp
  ngoại lệ trộn với điểm bình thường hoặc nằm giữa phân phối theo mọi chiều.
- Điểm thô không tự cung cấp ngưỡng phân loại; chọn ngưỡng là bước đánh giá
  riêng và không được tinh chỉnh dựa trên tập kiểm tra cuối.

## Ví dụ tính tay (8 dòng, 2 cột)

| Hàng | x | y |
|---:|---:|---:|
| 1 | 0 | -100 |
| 2 | 1 | 0 |
| 3 | 2 | 1 |
| 4 | 3 | 2 |
| 5 | 4 | 3 |
| 6 | 5 | 4 |
| 7 | 6 | 5 |
| 8 | 100 | 6 |

Trung bình hai cột là `mean(x) = 15.125` và `mean(y) = -9.875`. Tổng lập
phương các độ lệch đã tâm hóa lần lượt là
`sum((x_i - mean(x))^3) = 597923.15625 > 0` và
`sum((y_i - mean(y))^3) = -716020.59375 < 0`. Mẫu số trong công thức skew
dương ở cả hai cột, nên `gamma_x > 0` và `gamma_y < 0`. Vì vậy auto chọn đuôi
phải cho `x` và đuôi trái cho `y`.

Chọn hàng 8 `(100, 6)` để minh họa điểm vì cả hai giá trị đều là cực đại
trong cột tương ứng; do đó với mỗi cột `F_left = 8/8` và `F_right = 1/8`.
Suy ra:

```text
O_left  = -log(8/8) - log(8/8) = 0
O_right = -log(1/8) - log(1/8) = 2 log(8) ≈ 4.158883
O_auto  = -log(1/8) - log(8/8) = log(8) ≈ 2.079442
O       = max(O_left, O_right, O_auto) = O_right ≈ 4.158883
```

Lệnh sau tính cả batch theo đúng ví dụ và in điểm của hàng 8. Điểm được so
sánh với `2 * log(8)` ở kiểm tra `tests/test_ecod_paper.py`.

```python
import numpy as np
from ecod_lab.models import ECODPaper

X = np.array([
    [0, -100], [1, 0], [2, 1], [3, 2],
    [4, 3], [5, 4], [6, 5], [100, 6],
], dtype=float)
scores = ECODPaper().fit(X).decision_function(X)
print(scores[-1])  # 4.1588830833596715
```

## Hai quy trình dùng cùng một lớp

Không cần hai lớp vì công thức ECOD giống nhau; khác biệt là tập tham chiếu
tạo ECDF và độ lệch. `ECODPaper` giữ thống kê tham chiếu đã khớp, nên chính
lời gọi quyết định quy trình:

```python
# Tái hiện theo bài báo: cùng một lô tạo ECDF/độ lệch và được chấm điểm.
paper_scores = ECODPaper().fit(X_batch).decision_function(X_batch)

# Tham chiếu cố định: chỉ tập huấn luyện tạo ECDF và độ lệch.
detector = ECODPaper().fit(X_train)
validation_scores = detector.decision_function(X_validation)
test_scores = detector.decision_function(X_test)  # không khớp lại trên tập kiểm tra
```

Trong quy trình cố định, mỗi mẫu cần chấm nằm ngoài miền tập huấn luyện có xác suất
đuôi 0 ở một phía; xác suất đó được chặn thành `1/n_train`, nên đóng góp tối
đa `log(n_train)` cho mỗi đặc trưng cực đoan. Tập huấn luyện không được nối
vào validation hoặc tập kiểm tra; mẫu cần chấm không làm thay đổi ECDF/độ lệch.
Hai quy trình không được gộp kết quả như thể tương đương. Nếu tiền xử lý cần
khớp tham số, cũng chỉ khớp trên tập huấn luyện và tái sử dụng trên các tập sau.

## Đối chiếu với mã ECOD của PyOD

Phiên bản tham chiếu để đối chiếu mã là **PyOD 3.6.7**.
Đây là đối chiếu tĩnh với mã nguồn ở tag phát hành, không
phải dependency của `ECODPaper` và không có nghĩa PyOD đã được cài hoặc chạy
trong thực nghiệm này. Repository không sao chép mã PyOD. Các tệp nguồn được
đối chiếu là [`ecod.py` tại tag v3.6.7](https://github.com/yzhao062/pyod/blob/v3.6.7/pyod/models/ecod.py)
và [hàm ECDF tại tag v3.6.7](https://github.com/yzhao062/pyod/blob/v3.6.7/pyod/utils/stat_models.py).

Nếu pipeline của nhóm chạy PyOD làm baseline, cần ghi riêng phiên bản thực sự
cài trong môi trường chạy; phiên bản đó có thể khác phiên bản tham chiếu trong
bảng dưới.

| Nội dung | Bài báo / `ECODPaper` | Mã ECOD upstream của PyOD |
|---|---|---|
| Đuôi trái/phải | Đếm trực tiếp `≤ z` và `≥ z`; tính cả giá trị trùng | Tính ECDF của `X` và `-X`; hàm phụ xử lý giá trị trùng tương đương phép đếm bao gồm hai đầu mút |
| Độ lệch | Dùng công thức bài báo với phương sai mẫu; lựa chọn đuôi dựa trên dấu | Dùng `scipy.stats.skew` mặc định và chỉ xét dấu; độ lệch bằng 0 khiến mã cộng điểm hai đuôi theo từng cột |
| Tự chọn đuôi | Độ lệch âm chọn trái, dương chọn phải; độ lệch 0 được phá hòa về một phía | Công thức `U_skew` chọn phía theo dấu; khi độ lệch bằng 0, cộng điểm log của cả hai đuôi theo cột |
| Tổng hợp điểm | Cộng từng nhánh qua các cột, sau đó lấy giá trị lớn nhất trong ba tổng | Lấy giá trị lớn nhất theo từng cột rồi cộng các cột; thứ tự tổng hợp khác bài báo |
| Tập tính phân phối | Một ma trận `X` tạo ECDF/độ lệch và được chấm điểm | `fit` chấm ma trận huấn luyện; lần chấm sau nối `X_train` với lô cần chấm rồi tính lại ECDF/độ lệch trên dữ liệu ghép |
| Mẫu ngoài miền tham chiếu | Trong lô tự tham chiếu, xác suất nhỏ nhất là `1/n`; API này chặn ở `1/n_ref` | Quy tắc phụ thuộc hàm ECDF và lô dữ liệu ghép; không giữ ECDF của train cố định |

Vì vậy PyOD phù hợp làm bản đối chứng, còn `ECODPaper` thực thi công thức
tổng hợp điểm của bài báo và cung cấp API rõ ràng cho tham chiếu cố định.
Đây không phải cải tiến thuật toán; tài liệu chỉ phân biệt quy trình và
điều chỉnh bản triển khai để khớp công thức bài báo.

## API để Hưng tích hợp

- Nạp lớp: `from ecod_lab.models import ECODPaper`.
- Đầu vào: ma trận NumPy hai chiều, gồm số hữu hạn; kích thước
  `(n_samples, n_features)`.
- Khớp mô hình: `model = ECODPaper().fit(X_train)` với ít nhất 2 hàng.
- Chấm: `scores = model.decision_function(X_query)`; số cột phải bằng tập huấn luyện.
- Đầu ra: vector NumPy `(n_query,)`; điểm càng cao thì mẫu càng bất thường.
- Mô hình không nhận nhãn, không chọn tỷ lệ ngoại lệ/ngưỡng và không phát
  nhãn 0/1. Đánh giá và chọn ngưỡng thuộc quy trình thực nghiệm chung.
- Chạy từ thư mục `ecod-lab03` trên PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -c "from ecod_lab.models import ECODPaper; import numpy as np; X=np.array([[0,1],[1,0],[2,2]], dtype=float); m=ECODPaper().fit(X); print(m.decision_function(X))"
```

Khối lệnh sau chỉ dành cho bash/zsh :

```bash
PYTHONPATH=src python -c 'from ecod_lab.models import ECODPaper; import numpy as np; X=np.array([[0,1],[1,0],[2,2]], dtype=float); m=ECODPaper().fit(X); print(m.decision_function(X))'
```

## Tài liệu tham khảo

1. Li et al. (2023), *IEEE Transactions on Knowledge and Data Engineering*,
   35(12), 12181–12193. DOI: 10.1109/TKDE.2022.3159580.
2. Li et al. (2022), arXiv:2201.00382v3, phiên bản đính kèm trong đề bài.
3. PyOD 3.6.7, phiên bản tham chiếu mã nguồn ở phần đối chiếu; đây không phải
   dependency runtime của `ECODPaper`.

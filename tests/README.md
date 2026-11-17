# Kiểm tra

Chạy các lệnh từ thư mục gốc `ecod-lab03`. Phần dữ liệu/runner của Hưng đứng
trước; phần ECOD giữ mục theo paper từ `main`, rồi trình bày bản hiệu chỉnh.

## Dữ liệu và runner — Hưng

[Cài dependency](https://github.com/hungstupid/ecod-lab03/blob/main/experiments/README.md), sau đó chạy từ gốc repository.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_data_experiments.py' -v
python3 -m compileall -q src/ecod_lab/data experiments tests/test_data_experiments.py
```

Trong PowerShell, đặt `$env:PYTHONPATH = "src"` và dùng `python` thay `python3`;
các đối số unittest/compileall giữ nguyên. Chạy PowerShell chưa được xác nhận
trong lần kiểm tra dữ liệu này.

19 test dữ liệu/runner đã đạt trên Python 3.14.0, NumPy 2.3.5, SciPy 1.18.1
và scikit-learn 1.9.1. Chúng kiểm tra allowlist AI4I, checksum không ghi đè,
kiểm kê dữ liệu thiếu/hằng, chia stratified theo seed và tỷ lệ, không giao nhau,
phát hiện chỉ số bị sửa, tiền xử lý chỉ học từ train, từ chối score sai shape/
không hữu hạn và xử lý dependency thiếu. Bốn regression kiểm tra hash sau khi
đóng gói ZIP lại, backend/tham số/timing của factory, HBOS fallback và điều kiện
không báo hoàn tất khi thiếu metrics.

Tài liệu thực nghiệm mô tả 6 dataset × 5 splits. Trên nhánh Hưng, 33 test đã
đạt (19 data/runner, 8 ECODPaper, 6 baseline). Khi ghép metrics của Phúc trong
worktree, báo cáo ghi nhận 50 test đạt. Tài liệu cũng ghi kết quả 120 lượt
validation và các trường đã được verifier kiểm tra. So sánh trực tiếp NPZ gốc
trên Windows được đánh dấu `SKIPPED` do thiếu môi trường/file cần thiết.

## ECOD theo paper — Khiêm

Các kiểm tra `unittest` xác nhận công thức ECODPaper bằng ví dụ tính tay và
bao gồm giá trị trùng, cột hằng/độ lệch bằng 0, query ngoài khoảng tham chiếu,
sai số chiều và giá trị không hữu hạn. ECODPaper vẫn là bản theo công thức
paper để đối chiếu với bản hiệu chỉnh bên dưới.

Hai model ECOD cần NumPy `>= 1.22`; không cần PyOD. Cài NumPy vào đúng Python
đang dùng. `PYTHONPATH` giúp tìm package trong repo, không thay thế việc cài thư viện.

```powershell
python -m pip install "numpy>=1.22"
python -c "import sys, numpy; print(sys.executable); print(numpy.__version__)"
$env:PYTHONPATH = "src"
```

Từ thư mục gốc `ecod-lab03`, chạy kiểm tra ECODPaper trên PowerShell:

```powershell
python -m unittest discover -s tests -p "test_ecod_paper.py" -v
python -c "import numpy as np; from ecod_lab.models import ECODPaper; X=np.array([[0,-100],[1,0],[2,1],[3,2],[4,3],[5,4],[6,5],[100,6]],dtype=float); print(ECODPaper().fit(X).decision_function(X)[-1])"
```

Kết quả mong đợi: **8 test** kết thúc `OK`; ví dụ tính tay in khoảng
`4.1588830833596715` (`2 * log(8)`). Xem [lý thuyết ECODPaper](../docs/ecod-paper.md).

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_ecod_paper.py' -v
PYTHONPATH=src python3 -c 'import numpy as np; from ecod_lab.models import ECODPaper; X=np.array([[0,-100],[1,0],[2,1],[3,2],[4,3],[5,4],[6,5],[100,6]],dtype=float); print(ECODPaper().fit(X).decision_function(X)[-1])'
```

### ECOD theo hiệu chỉnh

Code model có tên `ECODBackground`; nó giữ riêng `ECODPaper` để đối chiếu.
Mô hình học trọng số trên train, hỗ trợ tham chiếu train cố định và chế độ
`train_query`. Ví dụ 10 × 2 tính từng bước, kể cả A/N, trọng số và điểm cuối,
nằm trong [tài liệu phương pháp](../docs/ecod-background.md) và
[ví dụ tính tay đầy đủ](../docs/ecod-background-example.md).

```powershell
python -m unittest discover -s tests -p "test_ecod_background.py" -v
python tests/ecod_background_example.py
```

Kết quả mong đợi: **19 test** kết thúc `OK`; test sklearn clone tự bỏ qua nếu
scikit-learn chưa được cài. Ví dụ tính tay kết thúc bằng:

```text
query=[1000,-1000], F_L=[1,1/11], F_R=[1/11,1], score=4.715685088561
PASS: all intermediate values and final scores match ECODBackground (atol=1e-12).
```

Ví dụ tạo `A=[2,6]`, `N=[1,3,4,5,7,8,9,10]` theo số hàng bắt đầu từ 1; trọng
số trái xấp xỉ `[0.016434082562, 0.983027512248]`. Hai nhóm đủ lớn nên không
dùng fallback. Các giá trị kỳ vọng được tính độc lập bằng vòng đếm và `math`,
rồi so với các giá trị trung gian của model.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_ecod_background.py' -v
PYTHONPATH=src python3 tests/ecod_background_example.py
```

Test sklearn clone là tùy chọn; scikit-learn không phải dependency runtime của ECOD.

## Kiểm tra chung sau khi tích hợp

PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -p "test_ecod*.py" -v
python -m unittest discover -s tests -v
python -m compileall -q src tests
python -c "from ecod_lab.models import ECODPaper, ECODBackground; print(ECODPaper.__name__, ECODBackground.__name__)"
```

Kết quả mong đợi sau khi cập nhật branch với phần dữ liệu/runner từ `main`:

- `test_ecod*.py`: **27 test** (8 ECODPaper + 19 ECODBackground), `OK`.
- Toàn bộ suite: **52 test** (19 data/runner + 8 ECODPaper + 19 ECODBackground +
  6 baseline), `OK`. Cần cài dependency cho dữ liệu và baseline theo hướng dẫn
  tương ứng.
- `compileall -q`: không in gì khi thành công; mã thoát `0`.
- Lệnh import in `ECODPaper ECODBackground`.

Trước khi cập nhật với phần dữ liệu/runner từ `main`, branch ECOD hiện có 33
test (27 ECOD + 6 baseline); các test dữ liệu chưa nằm trong branch đó.

Bash/zsh:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_ecod*.py' -v
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m compileall -q src tests
PYTHONPATH=src python3 -c 'from ecod_lab.models import ECODPaper, ECODBackground; print(ECODPaper.__name__, ECODBackground.__name__)'
```

Danh sách rà soát bàn giao ở [reports/README.md](../reports/README.md).

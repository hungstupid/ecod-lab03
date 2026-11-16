# Kiểm tra

Các kiểm tra ECOD xác nhận công thức bằng ví dụ tính tay và kiểm tra giá trị
trùng, cột hằng/độ lệch bằng 0, mẫu ngoài khoảng train, sai số chiều và giá trị
không hữu hạn. Bản hiệu chỉnh kiểm tra thêm nhóm A/N, điểm hòa phân vị,
trọng số, fallback và tính phụ thuộc batch của từng chế độ ECDF.

## Chuẩn bị môi trường

Chạy các lệnh từ thư mục gốc **`ecod-lab03`**, bằng Python có **NumPy >= 1.22**.
Hai model ECOD không cần PyOD hoặc scikit-learn. Cài dependency vào đúng Python
đang dùng và kiểm tra đường dẫn/version:

```text
python -m pip install "numpy>=1.22"
python -c "import sys, numpy; print(sys.executable); print(numpy.__version__)"
```

Mỗi môi trường Python có thư viện riêng. `PYTHONPATH=src` giúp tìm package
`ecod_lab` trong repository, không thay thế việc cài dependency.

## 1. ECODPaper — tuần 1

PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -p "test_ecod_paper.py" -v
python -c "import numpy as np; from ecod_lab.models import ECODPaper; X=np.array([[0,-100],[1,0],[2,1],[3,2],[4,3],[5,4],[6,5],[100,6]],dtype=float); print(ECODPaper().fit(X).decision_function(X)[-1])"
```

Kết quả mong đợi:

- `unittest`: **8 tests**, kết thúc `OK`; mã thoát 0.
- Ví dụ 8 × 2: khoảng **`4.1588830833596715`** (`2 * log(8)`).

Bash/zsh:

```bash
PYTHONPATH=src python -m unittest discover -s tests -p 'test_ecod_paper.py' -v
PYTHONPATH=src python -c 'import numpy as np; from ecod_lab.models import ECODPaper; X=np.array([[0,-100],[1,0],[2,1],[3,2],[4,3],[5,4],[6,5],[100,6]],dtype=float); print(ECODPaper().fit(X).decision_function(X)[-1])'
```

Xem [công thức và ví dụ ECODPaper](../docs/ecod-paper.md).

## 2. ECODBackground — tuần 2

PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -p "test_ecod_background.py" -v
python tests/ecod_background_example.py
```

Kết quả mong đợi:

- `unittest`: **16 tests**, kết thúc `OK`; mã thoát 0.
- Script in từng bước của ví dụ 10 × 2; cuối cùng:

```text
query=[1000,-1000], F_L=[1,1/11], F_R=[1/11,1], score=4.715685088561
PASS: all intermediate values and final scores match ECODBackground (atol=1e-12).
```

Ví dụ học được `A=[2,6]` (số hàng từ 1), `N=[1,3,4,5,7,8,9,10]`, trọng số trái
xấp xỉ `[0.016434082562, 0.983027512248]`, không dùng fallback. Điểm hai dòng
2 và 6 lần lượt là `2.955580691799`, `2.955311071785`. Mọi số kỳ vọng được tính
bằng vòng đếm và `math`, không dùng helper của model; script đối chiếu cả
trung gian. Xem [ví dụ đầy đủ](../docs/ecod-background-example.md).

Bash/zsh:

```bash
PYTHONPATH=src python -m unittest discover -s tests -p 'test_ecod_background.py' -v
PYTHONPATH=src python tests/ecod_background_example.py
```

## 3. Kiểm tra chung

PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -p "test_ecod*.py" -v
python -m unittest discover -s tests -v
python -m compileall -q src tests
python -c "from ecod_lab.models import ECODPaper, ECODBackground; print(ECODPaper.__name__, ECODBackground.__name__)"
```

Kết quả mong đợi:

- Lệnh lọc `test_ecod*.py`: **24 tests** (8 ECODPaper + 16 ECODBackground), `OK`.
- Lệnh chạy toàn bộ: hiện có **30 tests** (24 ECOD + 6 baseline), `OK`. Khi
  nhóm thêm test, tổng số có thể tăng. Phần baseline cần dependency theo
  [docs/baselines.md](../docs/baselines.md).
- `compileall -q`: không in gì khi thành công; mã thoát 0.
- Lệnh import: in `ECODPaper ECODBackground`.

Bash/zsh:

```bash
PYTHONPATH=src python -m unittest discover -s tests -p 'test_ecod*.py' -v
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m compileall -q src tests
PYTHONPATH=src python -c 'from ecod_lab.models import ECODPaper, ECODBackground; print(ECODPaper.__name__, ECODBackground.__name__)'
```

Danh sách rà soát và các phần cần phối hợp ở
[reports/README.md](../reports/README.md).

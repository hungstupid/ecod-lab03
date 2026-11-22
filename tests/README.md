# Kiểm tra

## Dữ liệu và runner — Hưng

[Cài dependency](../experiments/README.md), sau đó chạy từ gốc repository:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_data_experiments.py' -v
python3 -m compileall -q src/ecod_lab/data experiments tests/test_data_experiments.py
```

PowerShell: đặt `$env:PYTHONPATH = "src"`, dùng `python` thay `python3`;
các đối số unittest/compileall giữ nguyên. Số liệu môi trường Hưng dưới đây
thuộc lần bàn giao cũ; kết quả Windows sau tích hợp PR #8 được ghi ở cuối.

19 tests dữ liệu/runner đã đạt trên Python 3.14.0, NumPy 2.3.5, SciPy 1.18.1,
scikit-learn 1.9.1: allowlist AI4I, checksum không ghi đè, kiểm kê thiếu/hằng,
chia stratified đúng seed/tỷ lệ/không giao nhau, phát hiện chỉ số bị sửa dù
hash manifest bị thay, tiền xử lý chỉ học từ train, từ chối score sai shape/
không hữu hạn và dependency thiếu không tạo output giả. Bốn regression mới
kiểm hash nội dung qua ZIP repacking, backend/tham số/timing của factory thật,
HBOS fallback thực khi thiếu optional dependency và không nhận complete khi thiếu metrics.

Kiểm tra dữ liệu thực và tích hợp trước đây tại [lịch sử worktree](../experiments/README.md):
6 dataset × 5 splits; toàn nhánh Hưng **33 tests PASS** (19 data/runner, 8 ECOD,
6 baseline). Ghép metrics đã commit của Phúc trong worktree: **50 tests PASS**.
Đã chạy 120 lượt validation complete; verifier kiểm nhãn, row IDs, source/hash,
preprocessing, backend, tham số, timing và reader 24 nhóm. Test cuối chưa chấm.
PowerShell và so trực tiếp NPZ gốc Windows: SKIPPED do môi trường/file không có.

## ECOD theo paper — Khiêm

Các kiểm tra `unittest` xác nhận công thức bằng ví dụ tính tay và kiểm tra
các trường hợp trùng giá trị, cột hằng/độ lệch bằng 0, mẫu cần chấm nằm ngoài
khoảng tham chiếu, sai số chiều và giá trị không hữu hạn.

Từ thư mục gốc `ecod-lab03`, chạy trên PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
python -m compileall -q src tests
python -c "from ecod_lab.models import ECODPaper; print(ECODPaper.__name__)"
```

Kết quả mong đợi:

- ECODPaper có 8 tests; baseline có 6 tests. Lệnh discover chạy toàn bộ suite, gồm cả evaluation và ECODBackground.
- `compileall -q`: không in gì khi thành công; mã thoát là `0`.
- Lệnh import: in `ECODPaper`.

Đối chiếu ví dụ tính tay trong `docs/ecod-paper.md`:

```powershell
python -c "import numpy as np; from ecod_lab.models import ECODPaper; X=np.array([[0,-100],[1,0],[2,1],[3,2],[4,3],[5,4],[6,5],[100,6]],dtype=float); print(ECODPaper().fit(X).decision_function(X)[-1])"
```

Kết quả mong đợi là khoảng `4.1588830833596715` (`2 * log(8)`). Để rà lại
phần bàn giao, dùng danh sách kiểm tra trong [`reports/README.md`](../reports/README.md).

Khối lệnh  dành cho bash/zsh từ thư mục gốc `ecod-lab03`:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m compileall -q src tests
PYTHONPATH=src python3 -c 'from ecod_lab.models import ECODPaper; print(ECODPaper.__name__)'
```

## ECOD theo hiệu chỉnh

`ECODBackground` là bản trọng số hai đuôi có hiệu chỉnh nền, giữ riêng
`ECODPaper` để đối chiếu. Mô hình học trọng số trên train và giữ cố định khi
chấm query; hỗ trợ ECDF tham chiếu train cố định và chế độ `train_query`.
Xem [phương pháp và API](../docs/ecod-background.md) và
[ví dụ tính tay đầy đủ](../docs/ecod-background-example.md).

Model chỉ cần NumPy `>= 1.22`. Cài thư viện vào đúng Python đang dùng;
`PYTHONPATH` giúp tìm package trong repo. Test `sklearn.base.clone` là tùy
chọn và tự bỏ qua nếu chưa cài scikit-learn.

Từ thư mục gốc `ecod-lab03`, chạy trên PowerShell:

```powershell
python -m pip install "numpy>=1.22"
python -c "import sys, numpy; print(sys.executable); print(numpy.__version__)"
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -p "test_ecod_background.py" -v
python tests/ecod_background_example.py
```

Kết quả mong đợi: **19 test** ECODBackground kết thúc `OK`; test clone có thể
được báo `skipped` khi thiếu dependency tùy chọn. Ví dụ tính tay kết thúc bằng:

```text
query=[1000,-1000], F_L=[1,1/11], F_R=[1/11,1], score=4.715685088561
PASS: all intermediate values and final scores match ECODBackground (atol=1e-12).
```

Ví dụ 10 × 2 tạo `A=[2,6]`, `N=[1,3,4,5,7,8,9,10]` theo số hàng bắt đầu từ 1;
trọng số trái xấp xỉ `[0.016434082562, 0.983027512248]`. Hai nhóm đủ lớn nên
không dùng fallback. Các giá trị kỳ vọng được tính độc lập bằng vòng đếm và
`math`, rồi đối chiếu với các giá trị trung gian và điểm cuối của model.

Bash/zsh:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_ecod_background.py' -v
PYTHONPATH=src python3 tests/ecod_background_example.py
```

### Kiểm tra chung

8 test trong mục ECOD theo paper ở trên kiểm tra riêng `ECODPaper`.
Thêm 19 test `ECODBackground` thành **27 test ECOD**:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -p "test_ecod*.py" -v
python -m compileall -q src tests
python -c "from ecod_lab.models import ECODPaper, ECODBackground; print(ECODPaper.__name__, ECODBackground.__name__)"
```

Kết quả mong đợi: 27 test kết thúc `OK`; `compileall -q` không in gì khi thành
công và có mã thoát `0`; lệnh import in `ECODPaper ECODBackground`.

Bash/zsh:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_ecod*.py' -v
PYTHONPATH=src python3 -m compileall -q src tests
PYTHONPATH=src python3 -c 'from ecod_lab.models import ECODPaper, ECODBackground; print(ECODPaper.__name__, ECODBackground.__name__)'
```

Lệnh `python -m unittest discover -s tests -v` chạy toàn bộ suite và cần
các dependency dữ liệu, baseline và evaluation. Các số 33/50 trong bàn giao
Hưng ở trên là lịch sử kiểm tra, không phải tổng sau tích hợp PR #8.

## Evaluation và reproduction — Phúc

`test_evaluation.py` kiểm AP/AUC theo tính tay, điểm hòa, chiều điểm,
nhãn một lớp/NaN/Inf, sample SD, TP/FP/FN, định dạng artifact, trùng/thiếu lượt,
split/backend, demo/thật, độ phủ 120 lượt và provenance. 120 lượt trong test
là fixture tạm, không phải benchmark thật. `test_reproduction_handoff.py`
kiểm bảng 25 nhóm từ 250 dòng CSV, từ chối trial thiếu/trùng/lỗi, AUC không
hữu hạn, số mẫu lệch hoặc mean/SD không khớp; không nhận là raw-score AUC audit.

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
python -m compileall -q src experiments tests
```

Kết quả sau khi tích hợp main `861f797` vào nhánh PR #8 được ghi trong
[proof tích hợp](../docs/pr8-main-integration-check.json), gồm tổng tests,
kiểm hash code/config/kết quả tuần 1 và build PDF. Không chạy lại toàn bộ
benchmark nếu đường chạy tuần 1 và artifacts vẫn giữ nguyên.

Ngày 18/11/2026 trên CPython 3.11.7/Windows: **78 tests PASS**, không skip;
`compileall` cho `src`, `experiments`, `tests` đạt. Tổng gồm 8 ECODPaper,
6 baseline, 19 dữ liệu/runner, 19 ECODBackground và 26 evaluation/handoff.
Verifier kiểm lại 120 artifacts đã lưu, 30 split IDs và 24 nhóm bảng;
không fit lại detector. PDF build lại từ source có nội dung không đổi.

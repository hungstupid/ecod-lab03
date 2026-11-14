# Kiểm tra

## Dữ liệu và runner — Hưng

[Cài dependency](../experiments/README.md), sau đó chạy từ gốc repository:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_data_experiments.py' -v
python3 -m compileall -q src/ecod_lab/data experiments tests/test_data_experiments.py
```

PowerShell: đặt `$env:PYTHONPATH = "src"`, dùng `python` thay `python3`;
các đối số unittest/compileall giữ nguyên. PowerShell chưa được chạy trong
lần kiểm tra này.

19 tests dữ liệu/runner đã đạt trên Python 3.14.0, NumPy 2.3.5, SciPy 1.18.1,
scikit-learn 1.9.1: allowlist AI4I, checksum không ghi đè, kiểm kê thiếu/hằng,
chia stratified đúng seed/tỷ lệ/không giao nhau, phát hiện chỉ số bị sửa dù
hash manifest bị thay, tiền xử lý chỉ học từ train, từ chối score sai shape/
không hữu hạn và dependency thiếu không tạo output giả. Bốn regression mới
kiểm hash nội dung qua ZIP repacking, backend/tham số/timing của factory thật,
HBOS fallback thực khi thiếu optional dependency và không nhận complete khi thiếu metrics.

Kiểm tra dữ liệu thực và tích hợp tại [hướng dẫn worktree](../experiments/README.md):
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

- Riêng ECOD có 8 tests; baseline có 6 tests. Lệnh discover chạy tất cả tests hiện có.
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

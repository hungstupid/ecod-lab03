# Kiểm tra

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

- `unittest`: kết thúc với `OK`; số lượng hiện tại được ghi trong
  [`reports/week1-handoff.md`](../reports/week1-handoff.md).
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
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m compileall -q src tests
PYTHONPATH=src python -c 'from ecod_lab.models import ECODPaper; print(ECODPaper.__name__)'
```

Phần `test_evaluation.py` kiểm AP/AUC bằng kết quả tính tay, điểm hòa, khai báo
chiều điểm, nhãn một lớp/NaN/Inf, SD mẫu, ví dụ TP/FP/FN, định dạng bàn giao,
lượt trùng/thiếu, cùng split, backend, demo/thật, độ phủ 120 lượt và truy vết nguồn.
Các 120 lượt trong test là fixture tạm thời, không phải kết quả thực nghiệm.

# Kiểm tra phần dữ liệu và runner

[Cài dependency](../experiments/README.md), sau đó chạy từ gốc repository:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_data_experiments.py' -v
python3 -m compileall -q src/ecod_lab/data experiments tests/test_data_experiments.py
```

PowerShell: đặt `$env:PYTHONPATH = "src"`, dùng `python` thay `python3`;
các đối số unittest/compileall giữ nguyên. PowerShell chưa được chạy trong
lần kiểm tra này.

15 tests đã đạt trên Python 3.14.0, NumPy 2.3.5, SciPy 1.18.1,
scikit-learn 1.9.1: allowlist AI4I, checksum không ghi đè, kiểm kê thiếu/hằng,
chia stratified đúng seed/tỷ lệ/không giao nhau, phát hiện chỉ số bị sửa dù
hash manifest bị thay, tiền xử lý chỉ học từ train, từ chối score sai shape/
không hữu hạn và dependency thiếu không tạo output giả.

Kiểm tra dữ liệu thực và tích hợp tại [hướng dẫn worktree](../experiments/README.md):
6 dataset × 5 splits; 23 tests gồm tests ECOD đồng đội; 30 lượt ECOD validation
có scores thật và chỉ số/nhãn đúng. Baseline/metrics còn thiếu được ghi rõ,
không thêm thuật toán giả để test qua. Test cuối giữ kín, chưa chấm.

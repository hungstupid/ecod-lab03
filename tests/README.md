# Tests và ví dụ tính tay

Cài [môi trường Python 3.12](../README.md#cài-đặt-và-chạy) rồi chạy từ gốc repository. Với PowerShell, đặt `$env:PYTHONPATH = "src"` thay cho dòng `export`.

```bash
export PYTHONPATH=src
python -m unittest discover -s tests -v
python -m compileall -q src experiments tests
python tests/ecod_background_example.py
python tests/ecod_background_pca_example.py
```

- **ECODPaper** kiểm ví dụ tám dòng trong `test_ecod_paper.py`. Điểm mẫu cuối là `2 * log(8)`, xấp xỉ 4,158883. [Cách tính tay](../docs/ecod-paper.md).
- **ECODBackground** tính lại số đếm, nhóm A/N, trọng số và điểm cuối trên ma trận 10 × 2 bằng vòng đếm độc lập. [Ví dụ chi tiết](../docs/ecod-background-example.md).
- **ECODBackgroundPCA** đối chiếu chiếu PCA, chuẩn hóa số chiều của hai nhánh và điểm ghép. [Phương pháp và ca kiểm tra](../docs/ecod-background-pca.md).

Suite cũng kiểm split, tiền xử lý, baseline, AP/ROC-AUC, provenance và trạng thái thiếu/lỗi của runner. Để chạy riêng một tệp, thêm `-p 'test_ecod_paper.py'` vào lệnh discover. [CI Python 3.12 trên Linux và Windows](https://github.com/hungstupid/ecod-lab03/actions/workflows/unit-tests.yml) · [Verifier thực nghiệm](../docs/reproducibility.md).

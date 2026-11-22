# Final test tuần 2

Main6 150/150 và Extended30 600/600 qua verifier, không có lượt lỗi hoặc
thiếu. Runner fit lại trên đúng train đã khóa, tái lập prediction validation
và kiểm learned state trước khi chấm duy nhất tập held-out cố định cho mỗi
entry. Các seed dùng chung một tập test trong entry. Kết quả không dùng để
chọn lại tham số.

- [Main6 summary](heldout-main6-summary.csv) · [per-run](heldout-main6-per-run.csv)
- [Extended30 summary](heldout-extended30-summary.csv) · [per-run](heldout-extended30-per-run.csv)
- [Verification và provenance xác nhận](heldout-verification.json)
- [IEEE PDF](../ieee/main.pdf) · [Validation artifacts](artifacts.md)
- [Release kết quả test riêng tư](https://github.com/hungstupid/ecod-lab03/releases/tag/untagged-444c012a33fb26eb96fd)

Hưng xác nhận trực tiếp cả nhóm đã duyệt và không cần comment GitHub.
[Wrapper của lượt này](run_confirmed_test.py) thay riêng bước tra comment
bằng xác minh tài khoản admin và SHA đã xác nhận. Cơ chế đọc comment gốc,
lock, Python nguồn, validation artifacts và môi trường đều giữ nguyên.
Archive gồm raw test scores, labels, row IDs, learned state, run manifests,
authorization, summary và full verification proof.

Từ thư mục gốc, chuẩn bị dữ liệu và giải nén các validation suite theo
[hướng dẫn](../../docs/week2-handoff.md). Sau đó dùng cùng môi trường
đã khóa để kiểm gói test. Chọn một thư mục giải nén mới nếu đã có output.

```bash
gh release download week2-heldout-20261122 --repo hungstupid/ecod-lab03 --dir results/week2-heldout-download
(cd results/week2-heldout-download && shasum -a 256 -c SHA256SUMS)
mkdir -p results/heldout-audit
tar -xzf results/week2-heldout-download/week2-background-test-20261122.tar.gz -C results/heldout-audit
PYTHONPATH=src python reports/week2/verify_confirmed_test.py --input results/heldout-audit/week2-background-test-20261122
```

SHA-256 của raw test archive:
`900cf0fcf76143d853bd520a8aa549c297e2c527d91a0c83a26d319e4bbc1de9`.
Lock logic tiếp tục là
`6b508e119d7ae51be769bfb94e7275bc9297763764bb2edbdf460efea72bc07f`.

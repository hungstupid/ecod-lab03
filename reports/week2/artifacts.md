# Artifacts chính thức tuần 2

Main6 150/150 và Extended30 600/600 đã verify raw scores. Xem
[Main6 summary](main6-summary.csv), [Extended30 summary](extended30-summary.csv),
[Main6 per run](main6-per-run.csv), [Extended30 per run](extended30-per-run.csv),
[deltas theo entry](deltas.json) và [lock](../../experiments/week2-lock.json).

- `week2-background-main6-20261122.tar.gz` và
  `week2-background-extended30-20261122.tar.gz` chứa manifest, splits,
  scores, labels, model state, kết quả kiểm chứng và summary.
- `week2-background-source-20261122.tar.gz` chứa mã và báo cáo snapshot.
  Dùng Git checkout cùng revision để runner có Git provenance.
- `week2-lock.json` và `SHA256SUMS` khóa và đối chiếu gói tải về.
- File .npz trong gói có dữ liệu đánh giá đã qua pipeline. Tải archive
  nguồn theo loader và nguồn đã ghim để đối chiếu.

Sau khi [chuẩn bị cả hai bộ nguồn](../../docs/week2-handoff.md#kiểm-chứng-từ-checkout-sạch),
chạy ở repo root với virtualenv đã kích hoạt. Cần đăng nhập GitHub CLI bằng
tài khoản có quyền write trở lên trong repository riêng tư để đọc draft.

```bash
gh auth status
gh release download week2-background-20261122 --repo hungstupid/ecod-lab03 --dir results/week2-official-download
(cd results/week2-official-download && shasum -a 256 -c SHA256SUMS)
tar -xzf results/week2-official-download/week2-background-main6-20261122.tar.gz -C results
tar -xzf results/week2-official-download/week2-background-extended30-20261122.tar.gz -C results
PYTHONPATH=src python experiments/week2.py verify --input results/week2-background-main6-20261122
PYTHONPATH=src python experiments/week2.py verify --input results/week2-background-extended30-20261122
```

Proof được giữ nguyên khi chạy verifier lại. Các release cũ thuộc snapshot trước tích hợp.

Bản bàn giao nằm ở [draft release private](https://github.com/hungstupid/ecod-lab03/releases/tag/untagged-975e05f7dfe91909ad63).
Đã tải lại cả năm asset bằng tài khoản `hungstupid` và kiểm SHA-256,
đối chiếu Python trong source archive và manifests trong tar với lock.
`TTKhiem`, `nguyenkhanghy` và `phuctran33` đều có quyền write trong repo,
đủ quyền xem draft. Kiểm tra tải và giải nén được thực hiện bằng `hungstupid`.
[Manifest link và checksum](artifacts.json) ghi source archive
`eb242df`, benchmark chạy code `37f6b1f`. Hai revision này có cùng
fingerprint Python đã khóa.
PDF hiện tại trên main có cập nhật tài liệu. Source archive tiếp tục giữ
PDF của revision bàn giao và checksum gốc.

Bảng, verification và raw package của final test ở [trang held-out](heldout-artifacts.md).

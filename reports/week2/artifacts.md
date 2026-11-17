# Raw artifacts và nguồn chạy lại

Repo `hungstupid/ecod-lab03` là private. Gói bàn giao ở [draft release](https://github.com/hungstupid/ecod-lab03/releases/tag/untagged-a141564dfc83291df536) tag `hung-week2-validation-20261117`; dùng GitHub CLI đã login có quyền repo để truy cập:

```bash
gh release view hung-week2-validation-20261117 --repo hungstupid/ecod-lab03
gh release download hung-week2-validation-20261117 --repo hungstupid/ecod-lab03 --dir handoff-week2
cd handoff-week2
shasum -a 256 -c SHA256SUMS
```

Danh sách asset:

- `week2-main6-final.tar.gz`: 210 lượt raw validation, configs/manifests/splits/preprocessing/state/metrics/proof.
- `week2-extended30-final.tar.gz`: 900 lượt, cùng hợp đồng artifact, đủ 30 entry và 10 seed.
- `week2-main6-fresh-final.tar.gz`: 210 lượt chạy lại từ checkout/venv sạch; không gộp vào bảng chính như thêm seed.
- `week2-source.tar.gz`: snapshot Git đầy đủ mã nguồn/dependencies/hướng dẫn (SHA nguồn ghi trong release notes và manifest); không chứa dữ liệu, venv hay raw outputs.
- `week2-lock.json`: lock trước test, cùng nội dung file trong Git.
- `SHA256SUMS`: checksum vật lý các gói; [artifacts.json](artifacts.json) lưu thêm asset IDs/URL/dung lượng/quyền đã kiểm.

Giải nén raw packages tại `results/` của checkout; mỗi tar có top-level đúng tên suite. Không sửa NPZ/proof/checksum để khớp bản mới. Không coi archive nguồn DAMI/ODDS là nội dung được phân phối trong release này: tải theo URL/hash manifest khi replay.

```bash
mkdir -p results
tar -xzf handoff-week2/week2-main6-final.tar.gz -C results
tar -xzf handoff-week2/week2-extended30-final.tar.gz -C results
```

Đọc/tái kiểm theo [hướng dẫn](../../docs/week2-handoff.md). Không gọi CLI `verify` làm mới proof của gói đã khóa; dùng `verify(..., persist=False)` như hướng dẫn. Gói mã nguồn/docs có thể có commit sau mã chạy benchmark nhưng fingerprint Python vẫn phải đúng lock.

Phúc có quyền **write** đã kiểm qua GitHub API, đủ điều kiện xem draft release trong repo private. Kiểm tra tải và checksum bằng tài khoản Hưng chỉ chứng minh endpoint/asset hoạt động và quyền cấu hình; việc Phúc trực tiếp tải/chạy/review còn chờ xác nhận của Phúc. Không đưa token vào tài liệu hoặc URL.

Đã tải lại cả sáu asset bằng `gh release download` và kiểm SHA256SUMS thành công; metadata/URL/checksum và thời điểm kiểm nằm trong `artifacts.json`.

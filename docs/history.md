# Snapshot và hồ sơ bàn giao

Commit trước audit là `8e6e161e6b44b8c6311b2d94513f0de95736c866`. Giữ nguyên toàn bộ nội dung ở commit này. Bản ZIP lưu trữ dùng cùng cây file và tên cũ, do đó các đường dẫn tương đối bên trong snapshot vẫn dùng được. [Cây nguồn tại commit gốc](https://github.com/hungstupid/ecod-lab03/tree/8e6e161e6b44b8c6311b2d94513f0de95736c866).

```bash
git archive --format=zip --prefix=ecod-lab03-origin/ \
  --output=ecod-lab03-origin-8e6e161.zip 8e6e161e6b44b8c6311b2d94513f0de95736c866
```

| Nội dung lưu trữ | Đường dẫn tại revision gốc |
| --- | --- |
| Demo tổng hợp và các ví dụ minh họa | `reports/demo-validation/`, `reports/demo-analysis.md` |
| Validation tuần 1, 120 lượt và hình đi kèm | `reports/week1-validation/` |
| Handoff, runtime và bằng chứng tích hợp tuần 1 | `reports/week1-handoff.md`, `reports/runtime-update.csv`, `docs/hung-integration.md`, `docs/integration-check-hung-head.json`, `docs/pr8-main-integration-check.json` |
| Đường dẫn cũ từng được ghi vào provenance Bảng IV | `reports/sources/reproduction-table4-khanghy.md`, `reports/sources/reproduction-table4-trials.csv`, `reports/sources/reproduction-table4-SHA256SUMS` |

Ba file Bảng IV có bản chính cùng Git blob tại [tài liệu](reproduction-table4.md) và [thư mục artifacts](../artifacts/reproduction-table4/). JSON provenance cũ ghi đường dẫn của thời điểm bàn giao. Các hash cũ đối chiếu tại revision gốc. [Workflow kiểm chứng theo revision](reproducibility.md).

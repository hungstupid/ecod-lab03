@hungstupid Mình đã tích hợp main `861f797` vào nhánh PR #8 và xử lý đủ
bốn file conflict: README gốc, experiments/README, reports/README, tests/README.
Giữ hướng dẫn runner/data của Hưng, evaluation/bảng/IEEE và model mới từ main.

Kiểm tra sau tích hợp:
- 78 unit tests PASS, compileall đạt.
- 74 file code/config/bảng/hình/cases/nguồn/provenance tuần 1 giữ nguyên
  SHA-256 so với `2e9833e`; runner/preprocessing giống bản `e651dea` đã kiểm.
- Verifier kiểm lại 120 artifacts đã lưu: AP/AUC, nhãn/row IDs, 30 split hashes,
  preprocessing train-only, backend/tham số và timing; bảng 24 nhóm tái sinh
  giống nguyên byte bảng đã duyệt.
- Checksum và 25 nhóm từ 250 dòng reproduction CSV đạt; CSV/LaTeX/provenance
  tái sinh giống nguyên byte. Giữ giới hạn Phúc chưa kiểm AUC từ raw scores.
- PDF IEEE build lại thành công từ source, 6 trang và text không đổi;
  không overfull hay reference/citation chưa giải quyết.

Bằng chứng: `docs/pr8-main-integration-check.json`.
Không fit lại benchmark 120/250 lượt hoặc chấm final test. Phần phân tích
cải tiến tuần 2 tiếp tục riêng theo issue #13.

Nhờ Hưng review commit tích hợp mới trên PR này để approve và merge #8 nhé.

# Tích hợp người 4 với HEAD Hưng e651dea

Nguồn PR #6: `e651deaa9d041e01d7760036e571696657ed4c19`. Lần kiểm chứng mới
ngày 14/11/2026 dùng native runner không sửa trong detached worktree ngoài
workspace. Nhánh Hưng vẫn nguyên trạng. Chỉ ghép evaluation/tests của Phúc
vào checkout tạm để kiểm tra; metadata ghi đúng HEAD, dirty flag và hash nguồn.

## Cấu hình và schema đã thống nhất

`experiments/validation.json` có cùng Git blob `9b75517` với file cấu hình
của Hưng: ECODPaper, Isolation Forest 100 trees/auto samples/random_state theo
seed, LOF 20 neighbors/novelty, HBOS NumPy (`use_pyod=false`). Metrics callable
là `ecod_lab.evaluation:ranking_metrics`. Đã bỏ config trùng tên cũ và patch
runner cũ vì các trường cần thiết đã có trong native runner.

Reader nhận nguyên `run.json` + `validation_scores.npz`, kiểm SHA-256,
chiều raw/normalized scores, ID/nhãn, trạng thái preprocessing, tên/thứ tự
feature và backend thực. File `metrics.json` phải khớp AP/AUC tính lại; status
complete thiếu file này bị từ chối. `fit_plus_score` phải bằng fit + chấm
validation. Ngưỡng train95 chỉ dùng giải thích, không cộng vào thời gian so model.

`split_content_sha256` chuẩn hóa tên tập, chiều dài và vector int64 little-endian.
Dùng nó cùng ID/nhãn để đối chiếu cross-platform, không dùng ZIP byte hash làm
bằng chứng duy nhất rằng split khác. File hash vẫn bảo vệ từng artifact cụ thể.

## Tái lập sau khi có data/runner của PR #6 trong checkout chung

```powershell
$env:PYTHONPATH = "src"
python -m pip install -r requirements.txt
python -m ecod_lab.data.prepare --download --data-dir data
python experiments/run_validation.py --config experiments/validation.json --data-dir data --output results/validation-rerun
python -m ecod_lab.evaluation.report --input results/validation-rerun --output reports/validation --require-complete
python experiments/explain_validation.py --input results/validation-rerun --data-dir data --output reports/cases-rerun
```

Không áp dụng patch nữa. PR #6 chưa merge tại thời điểm kiểm chứng, nên riêng
checkout Phúc chưa chứa loader/runner. Nếu cần thử trước merge, tạo detached
worktree từ HEAD Hưng ngoài workspace và chép evaluation của Phúc vào đó.
Dùng đường dẫn Windows đầy đủ thay cho alias 8.3 của TEMP khi gọi runner,
để `Path.relative_to` trong code provenance nhận cùng đường dẫn chuẩn.

## Kết quả đã đối chiếu

- Native runner e651dea: `complete=120`, không fatal error, `test_scored=false`.
- Verifier Hưng: 120 NPZ đúng source/hash/split/nhãn/X validation, preprocessing,
  feature order, backend và timings; 30 split có test cố định, không chấm test.
- Reader Phúc: 24 nhóm × 5 seed; saved AP/AUC khớp tính lại ở tolerance 1e-12.
- So với lần chạy cũ: 120 vector điểm và metric khớp; max absolute score delta=0.
- Cả 30 portable split hashes khớp proof commit e651dea do Hưng công bố.
- Từng ô mean/SD AP/AUC/fit/score/total trong bảng khớp phép tính từ raw runs mới.
- 56 tests trong checkout tích hợp PASS; 37 tests trên checkout Phúc PASS.

[Proof mới](integration-check-hung-head.json), [bảng/hình](../reports/week1-validation/summary.md),
[runtime cũ/mới](../reports/runtime-update.csv), [24 ví dụ](../reports/week1-cases/cases.md).
Raw inputs mới giữ cục bộ ở `results/week1-e651dea-raw`; dữ liệu/splits ở `data/`.
Không lưu các file lớn này vào Git.

Thời gian đo lại trên Windows có thể đổi do hệ thống/khởi tạo; không yêu cầu
bằng thời gian lượt cũ hoặc macOS của Hưng. Peer raw scores/timings trên macOS
chưa được chia sẻ, nên proof không nhận là đã so trực tiếp những vector đó.
Việc còn lại là Hưng rà bảng/báo cáo tích hợp và nhóm nghiệm thu; không tự
merge PR #6, approve thay Hưng hoặc đóng issue #3/#4.

# Machine Learning Lab 03 — ECOD

Đồ án Machine Learning Lab 03 về **ECOD 2022**. Đã có ECOD theo công thức paper,
Isolation Forest/LOF/HBOS và công cụ đánh giá. Tuần 1 lưu **120 lượt
validation**, đã kiểm lại với HEAD Hưng `e651dea` ngày 14/11/2026.
Đọc [bảng/biểu đồ thật](reports/week1-validation/summary.md),
[phân tích kết quả và lỗi](reports/validation-analysis.md),
[24 ví dụ có đóng góp từng cột](reports/week1-cases/cases.md).
Tuần 1 chỉ chấm validation. Kết quả ở `reports/demo-validation` là minh họa tổng hợp riêng.
Đã ghép [đánh giá tương đương Bảng 4 của Khang Hy](reports/reproduction-analysis.md)
thành mục riêng, giữ rõ khác biệt protocol và nguồn của số liệu.

Runner, dữ liệu và preprocessing của Hưng đã có trong bản tích hợp này.
Xem [bằng chứng Hưng](docs/validation-check.json), [cài/chạy](experiments/README.md),
[nguồn dữ liệu](data/README.md) và [Experimental Setup](reports/experimental-setup.md).
`ECODBackground` từ main thuộc tuần 2; các bảng/PDF tuần 1 dưới đây vẫn chỉ
đánh giá bản gốc và baseline, không phải kết quả của cải tiến.

Tuần 2 nghiên cứu ECODBackground và so sánh với ECODPaper. Main6 còn có
Isolation Forest, LOF và HBOS NumPy. Đã verify **150/150 lượt Main6** và
**600/600 lượt Extended30** từ raw scores. Final test có đủ **150/150 Main6**
và **600/600 Extended30**, lỗi 0 theo cùng SHA lock. Xem [cách chạy từ checkout sạch](docs/week2-handoff.md),
[checklist nghiệm thu](reports/week2/acceptance.md) và [đối chiếu rubric](reports/week2/rubric-audit.md).
Báo cáo hiện tại gồm cả validation và held-out. [IEEE PDF](reports/ieee/main.pdf).

Tuần 3 đánh giá ECODBackground với nhánh PCA 50/50 trên split validation
đã khóa. Nhánh Issue #20 dùng revision PCA `f0cb6f2` từ PR khôi phục #24.
Main6 và Extended30 có bảng riêng. Tài liệu bàn giao hướng dẫn cài đặt,
chuẩn bị dữ liệu, chạy một split hoặc toàn bộ benchmark, tải và kiểm
SHA-256 của artifacts, verify và sinh lại bảng. ZIP đã kèm module PCA.
[Bàn giao tuần 3](docs/week3-handoff.md) · [Kế hoạch tuần 4](docs/week4-pca-protocol.md).

## Tài liệu tham khảo

- Paper nghiên cứu: [ECOD 2022, arXiv v3](https://arxiv.org/abs/2201.00382v3).
- Thư viện tham chiếu: [PyOD](https://github.com/yzhao062/pyod).
- Mẫu báo cáo Moodle: [IEEE Conference Template](https://www.overleaf.com/latex/templates/ieee-conference-template/grfzhhncsfqn).

## Cài đặt và chạy demo tuần 1

Python 3.11 được dùng để kiểm tra phần đánh giá; các thư viện bắt buộc nằm trong
`requirements.txt`. Trên PowerShell, tại thư mục gốc repo:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
.venv\Scripts\python.exe -m unittest discover -s tests -v
# Minh họa offline: không tải dữ liệu, không chấm test cuối.
.venv\Scripts\python.exe experiments/demo_evaluation.py --output results/demo-raw
.venv\Scripts\python.exe -m ecod_lab.evaluation.report --input results/demo-raw --output reports/demo-local
```

Với bash/zsh: tạo venv bằng `python3 -m venv .venv`, dùng `.venv/bin/python`,
đặt `export PYTHONPATH=src`; các đối số lệnh Python giữ nguyên. Nếu `python` trên
Windows trỏ vào bản MSYS không có pip/venv, chọn đường dẫn Python CPython đã cài
trước khi tạo môi trường.

Demo và reporter từ chối ghi đè đầu ra đã có; chọn thư mục mới để chạy lại.
Không cần PyOD cho demo. Để chạy HBOS backend PyOD, cài `pyod` vào môi trường
của runner và ghi lại phiên bản/backend thực sự dùng; xem [hướng dẫn baseline](docs/baselines.md).

## Dữ liệu thật và kết quả tuần 1

Người 3 chuẩn bị Breastw, Cardio, Mammography, Satimage-2, Ionosphere và AI4I;
ghi nguồn/checksum và danh sách ID chia tập. Test 20% cố định seed 2026;
80% còn lại chia train/validation 3:1 với seed 0–4; tiền xử lý chỉ học từ train.
AI4I dùng 5 thông số vận hành, nhãn Machine failure, bỏ ID/cột nguyên nhân hỏng.
Loader/runner PR #6 đã merge vào main; bản tích hợp hiện có cả runner và
metrics của Phúc. Bằng chứng tuần 1 giữ nguyên revision runner `e651dea` đã
kiểm chứng; lần kiểm trước dùng detached worktree ngoài workspace. Native runner đã có backend thực, effective parameters, train95 và feature
names; không còn cần patch. `experiments/validation.json` là cấu hình chung,
có cùng nội dung với HEAD Hưng. Xem [cách tái lập tích hợp](docs/hung-integration.md).

Reporter nhận trực tiếp `run.json` + `validation_scores.npz` của Hưng và cả
định dạng CSV nhỏ cho demo. Tạo bảng từ bộ điểm thật đang lưu cục bộ bằng:

```powershell
$env:PYTHONPATH = "src"
.venv\Scripts\python.exe -m ecod_lab.evaluation.report --input results/week1-e651dea-raw --output reports/validation --require-complete
```

Xem `reports/validation/summary.md` để đọc bảng AP/AUC/thời gian, biểu đồ và ví dụ;
`summary.csv` để xử lý tiếp, `summary.tex` để ghép IEEE. Bỏ `--require-complete`
để kiểm tra bảng đầu tiên khi chưa đủ 120 lượt; số lượt thực tế luôn được ghi rõ.

Đọc ngay [kết quả demo](reports/demo-validation/summary.md),
[phân tích hai TP và hai lỗi](reports/demo-analysis.md),
[bản IEEE tuần 1](https://github.com/hungstupid/ecod-lab03/blob/91dce1bde54edfb4f4c0b7f971c9dbb3b7748fd4/reports/ieee/main.pdf),
[tình trạng bàn giao Người 4](reports/week1-handoff.md).

## Cấu trúc dự án

| Đường dẫn | Mục đích |
| --- | --- |
| [src/ecod_lab/models/](src/ecod_lab/models/README.md) | ECOD theo paper và các mô hình so sánh |
| [src/ecod_lab/data/](src/ecod_lab/data/README.md) | Đọc, xử lý và chia dữ liệu |
| [src/ecod_lab/evaluation/](src/ecod_lab/evaluation/README.md) | Tính chỉ số, tổng hợp kết quả |
| [experiments/](experiments/README.md) | Cấu hình và chương trình chạy thực nghiệm |
| [data/](data/README.md) | Hướng dẫn tải và mô tả dữ liệu |
| [results/](results/README.md) | Hướng dẫn lưu kết quả chạy |
| [reports/](reports/README.md) | Báo cáo và hình minh họa |
| [docs/](docs/README.md) | Ghi chú lý thuyết và phương pháp |
| [tests/](tests/README.md) | Kiểm tra công thức, dữ liệu/chia tập, runner, metric và tổng hợp |

`src` chứa package `ecod_lab`; chạy qua `PYTHONPATH=src`. `requirements.txt`
khai báo khoảng phiên bản tương thích, chưa phải lockfile. Metadata từng lượt
lưu phiên bản thực tế; môi trường đã kiểm tra của Người 4 nằm trong tài liệu bàn giao.
Cấu hình chung dùng HBOS NumPy (`use_pyod=false`), lưu backend thực sau fit
và gọi `ecod_lab.evaluation:ranking_metrics`. Nếu không import được metrics,
runner lưu `scores_only` và exit 2, không nhận là lượt hoàn chỉnh.
Nguồn có vector X trùng và một nhóm Mammography khác nhãn; giữ nguyên
nguồn/nhãn và ghi giới hạn trong phân tích, không tự sửa dữ liệu.

## Phân công tuần 1 và issue bàn giao

| Thành viên | Issue | Phần phụ trách | Kiểm tra chéo |
| --- | --- | --- | --- |
| Khiêm (`@TTKhiem`) | [#1](https://github.com/hungstupid/ecod-lab03/issues/1) | Lý thuyết, ECOD theo paper và ví dụ tính tay | Khang Hy |
| Khang Hy (`@nguyenkhanghy`) | [#2](https://github.com/hungstupid/ecod-lab03/issues/2) | Tái hiện/tương đương, PyOD và Isolation Forest/LOF/HBOS | Khiêm |
| Hưng (`@hungstupid`) | [#3](https://github.com/hungstupid/ecod-lab03/issues/3) | Dữ liệu, xử lý/chia tập và chương trình chạy chung | Phúc |
| Phúc (`@phuctran33`) | [#4](https://github.com/hungstupid/ecod-lab03/issues/4) | Chỉ số, bảng/biểu đồ, phân tích và ghép báo cáo | Hưng |

Tuần 1 là **09–15/11/2026**, mọi hạn theo giờ Việt Nam (UTC+7). Hạn từng sản
phẩm được ghi trong các issue đã tạo ở trên; phần Phúc bàn giao bản nháp đầy
đủ trước **15/11/2026, 20:00**. Mỗi người viết phần mình phụ trách; Phúc ghép
và rà, nhóm kiểm tra chéo trước khi chốt. Không tự xem issue là hoàn thành
chỉ vì đã có code hoặc commit.

Tuần 1 làm ECOD gốc và đối chứng. Nghiên cứu, code và đánh giá cải tiến bắt đầu từ tuần 2.

## Nguyên tắc nghiên cứu và thực nghiệm

- Phân biệt rõ PyOD nguyên bản, bản triển khai sát paper và cải tiến của nhóm trong code, cấu hình chạy và báo cáo sau này.
- Sửa khác biệt giữa paper và implementation không được nhận là ý tưởng mới; phải ghi rõ khác biệt, nguồn và cách xử lý.
- Mô tả riêng quy trình tái hiện và quy trình dùng train làm tham chiếu cố định. Với quy trình thứ hai, dữ liệu tham chiếu chỉ lấy từ train và được giữ cố định khi chấm điểm các tập khác; nêu rõ dữ liệu dùng để fit, tính thống kê và chấm điểm ở từng quy trình. Xem [ghi chú phương pháp](docs/README.md).
- So sánh công bằng bằng cùng dữ liệu, cách chia và chỉ số; ghi lại thiết lập để tái lập kết quả.
- Không đưa nhãn vào đầu vào detector. Giữ nhãn riêng để đánh giá.
- Không dùng test để chọn tham số; việc chọn tham số phải tách khỏi đánh giá cuối trên test.
- Code tái sử dụng phải trích nguồn và giữ giấy phép phù hợp.

## Cộng tác và công việc tiếp theo

Xem [CONTRIBUTING.md](CONTRIBUTING.md) để tạo nhánh, mở PR và kiểm tra chéo.

Phần Phúc thuộc [issue #4](https://github.com/hungstupid/ecod-lab03/issues/4),
reviewer Hưng (`@hungstupid`). Bản cập nhật đã nhận phần đánh giá tương đương
PR #9 của Khang Hy tại `018abb4`: đã kiểm checksum và tổng hợp 25 nhóm từ
250 dòng `trials.csv`; chưa tự kiểm AUC từ raw scores. Xem
[phân tích và giới hạn LOF/Breastw](reports/reproduction-analysis.md).
Hưng đã xác nhận phần tuần 1 tại commit `2e9833e` và PR #8 đã merge.
Xem [kiểm chứng sau tích hợp](docs/pr8-main-integration-check.json).
Phân tích cải tiến tuần 2 tiếp tục riêng theo
[issue #13](https://github.com/hungstupid/ecod-lab03/issues/13).
Các kết quả tuần 1 chưa chấm final test và không tuyên bố hiệu quả cải tiến.

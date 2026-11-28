# Video Lab 03 · Bản rà tuần 3

Bản rà 2 phút 34 giây có phụ đề và trích kết quả demo đã chạy. Mỗi thành
viên dùng bảng dưới để thu phần trình bày của mình. Bản ghép dự kiến
khoảng 14 phút, trong giới hạn 30 phút của Lab.
[MP4 bản rà](week3-review.mp4) · [IEEE PDF](../ieee/main.pdf).

| Thời lượng bản ghép | Người trình bày | Cảnh cần quay và nội dung |
| --- | --- | --- |
| 00:00–00:45 | Phúc | Mở PDF IEEE. Nêu ECOD 2022, đối tượng cần xếp hạng và lựa chọn cải tiến mô hình. |
| 00:45–04:00 | Khiêm | Vẽ ví dụ hai cột cùng tăng. Giải thích trục tổng/trục hiệu, train-only, hai ECDF và điểm ghép 50/50. Chỉ vị trí API fit/score và ví dụ tính tay của PR #24. |
| 04:00–06:45 | Hy | Trình bày SPAD+, ECOD trên không gian PCA/ICA, hai mô phỏng và lý do dùng cùng split. Mở một raw score đã kiểm rồi giải thích AP, ROC-AUC. |
| 06:45–10:15 | Hưng | Dùng nguồn đã ghim, chạy AI4I seed 0 qua runner, mở per_run.csv và verifier. Chỉ đường dẫn raw scores, row IDs, các điểm thành phần và release. |
| 10:15–13:30 | Phúc | Mở lần lượt bảng Main6 và Extended30, hai ca đổi hạng, bảng held-out tuần 2 và quy tắc đánh giá ngoài. |
| 13:30–14:00 | Phúc | Hiện tên bốn thành viên, phiên bản report, liên kết mã nguồn và hướng dẫn chạy lại. |

## Lời thoại phần Phúc

> Cả hai bảng tuần 3 sử dụng validation. Trên Main6, AP macro tăng từ
> 0,5970 lên 0,6555 khi ghép thêm PCA. Mammography đi theo chiều ngược lại
> và giảm AP ở cả năm seed. Trên Extended30, AP macro giảm từ 0,5737
> xuống 0,5632, mặc dù ROC-AUC tăng nhẹ. Có 11 entry tăng, 1 hòa và 18
> giảm AP. Kết quả cho thấy tác động thay đổi theo dataset và theo chỉ số.
>
> Đây là hai mẫu dương ở seed 0. AI4I dòng 1123 đứng hạng 145 khi dùng
> điểm gốc. Điểm PCA riêng đưa nó lên hạng 40 và điểm ghép xếp hạng 50.
> Trên Mammography, dòng 2229 xuống từ 38 tới 68. Việc thêm điểm trên
> các trục PCA có thể làm yếu thứ hạng của một mẫu đã được điểm gốc
> nhận diện tốt.
>
> Nhóm đo tác động của PCA so với cùng ECODBackground trên từng split.
> Kết quả held-out trong báo cáo thuộc thực nghiệm ECODBackground tuần 2.
> Nhóm đã ghi trước quy tắc dùng AP để đánh giá PCA trên hai bộ ngoài.

## Cảnh demo của Hưng

Dùng source của PR #25 hoặc ZIP đã kiểm SHA trong release. Trong repo
nguồn runner, chuẩn bị data rồi thực hiện hai lệnh sau. Chọn đường dẫn
output mới khi quay lại.

```bash
export PYTHONPATH=src
python -m ecod_lab.data.prepare --download
python experiments/issue20_benchmark.py run --suite main6 --dataset ai4i --seed 0 --output results/week3-demo
python experiments/issue20_benchmark.py verify --suite main6 --output results/week3-demo
```

Lượt kiểm trên Windows dùng source ZIP và dữ liệu Main6 có sẵn.
Verifier đạt 6/6 với 2.000 dòng validation mỗi mô hình. Cả sáu AP/AUC,
nhãn và row IDs khớp bản release. [Số liệu demo](demo-ai4i-seed0.json) ·
[Nguồn runner, môi trường khóa và lệnh tải](https://github.com/hungstupid/ecod-lab03/blob/7a1ff16c09ba3c0bfa68c3fde8b69e0dede0585b/docs/week3-handoff.md).

## Checklist trước khi giao

- [x] Bản rà MP4 chứa phương pháp, đối chứng, demo runner và kết quả.
- [x] Bảng IEEE, label của hai ca và phạm vi validation khớp artifacts.
- [x] Đã chạy và verify demo một split từ ZIP mã nguồn.
- [ ] Khiêm, Hy, Hưng và Phúc rà phần của mình rồi giao đoạn quay/thu âm.
- [ ] Ghép clip, kiểm tiếng, phụ đề, tốc độ cuộn và thời lượng dưới 30 phút.
- [ ] Người rà tải và mở PDF, video, mã nguồn bằng tài khoản sẽ dùng để chấm.
  Đối chiếu phân quyền dữ liệu và vị trí nộp Moodle trước khi chốt.

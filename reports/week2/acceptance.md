# Nghiệm thu tuần 2, ngày 22/11/2026

Hưng xác nhận nhóm đã nghiệm thu và duyệt lock final test trực tiếp.

| Issue | Trạng thái | Bằng chứng và phần cần xác nhận |
| --- | --- | --- |
| #10 Khiêm | DONE | `ECODBackground` dùng train cố định. Ví dụ độc lập khớp đến 1e-12, có kiểm weights hai phía, ties và fallback. Phương pháp và review PR #14 đã đối chiếu. [Phương pháp](../../docs/ecod-background.md). |
| #11 Khang Hy | DONE | Review PR #9 và #15 có kiểm raw. CSV reproduction 250 lượt giữ checksum và giới hạn LOF/Breastw. Canonical hash kiểm LF/CRLF. IEEE đã trích đối chiếu EC-GKDE. [Handoff Hy](../../docs/issue11-control-handoff.md). |
| #12 Hưng | DONE | Validation và held-out test đều verify đủ 750 lượt. [Held-out artifacts](heldout-artifacts.md). |
| #13 Phúc | DONE | IEEE có bảng validation và held-out riêng, hình, ví dụ, phân tích tăng/giảm, giới hạn và nguồn. [IEEE PDF](../ieee/main.pdf). |

Main6 và Extended30 có bảng validation và held-out riêng. Kết quả
reproduction tuần 1 dùng protocol riêng. Phạm vi hẹp chỉ nghiên cứu ECODBackground và dùng ECODPaper
để so sánh. Các checkbox cũ yêu cầu phép so sánh ngoài phạm vi được ghi là
đã thay đổi phạm vi, không tính là hạng mục đã thực hiện. Cả hai bảng vẫn
ghi rõ liên hệ nguồn, cap và các biến thể lệch kích thước paper.

## Kiểm tra lúc bàn giao

- 97 unittest LF, 97 unittest với các file Python thực tế CRLF, compileall,
  import smoke, pip check, ví dụ tính tay và SHA-256 reproduction đạt.
- Windows OS: không có môi trường để chạy. CRLF được kiểm trên macOS.
- Runner dùng Python 3.14.0 và gói chính xác trong dependency lock.
- So sánh dùng macro của mean theo entry; sample SD qua seed là độ biến
  thiên mô tả. Không suy rộng thành ý nghĩa thống kê.

## Lock và trạng thái final test

`6b508e119d7ae51be769bfb94e7275bc9297763764bb2edbdf460efea72bc07f`

Hưng chuyển xác nhận của cả nhóm trong cuộc trao đổi và xác nhận hình
thức này thay cho comment GitHub. Lượt chạy dùng runner khóa, giữ nguyên
source, config, môi trường và splits. Refit cùng train rồi so validation
predictions và learned state trước khi chấm test. 150/150 Main6 và 600/600
Extended30 qua kiểm từ raw scores. [Bằng chứng](heldout-verification.json).

## Tái kiểm từ checkout sạch

Ngày 22/11/2026, checkout tạm từ `adc2261b72a2cf66bba8e9c8d0836fe683809114`
và virtualenv mới trên macOS 14.6.1 arm64, Python 3.14.0. Cài
`requirements-week2.lock` và `pip check` đạt. Môi trường verifier khớp lock,
gồm NumPy 2.3.5, SciPy 1.18.1 và scikit-learn 1.9.1. Chạy lệnh từ repo root
với `PYTHONPATH=src`. [Cài đặt và chuẩn bị dữ liệu](../../docs/week2-handoff.md#kiểm-chứng-từ-checkout-sạch).

| Kiểm tra trong lượt này | Kết quả |
| --- | --- |
| `python -m unittest discover -s tests -v` | 97 pass, 0 fail, 0 skip. |
| `python -m compileall -q src experiments tests reports/week2`, import smoke và ví dụ | Compile/import đạt. Ví dụ ECODPaper tám dòng khớp cả ba nhánh điểm ở hai query. `python tests/ecod_background_example.py` khớp trung gian và điểm cuối đến 1e-12. |
| `python -m ecod_lab.data.prepare --download` và `load_entry(..., download=True)` | Tải đủ 6 Main6 và 30 Extended30 theo nguồn ghim, kiểm checksum và nội dung. Verifier đối chiếu split, ID dòng và pipeline tiền xử lý fit từ train. |
| `gh release download` và `shasum -a 256 -c SHA256SUMS` | Tải 5 asset validation và 3 asset held-out bằng tài khoản `hungstupid`. Hash tệp, SHA lock và đường dẫn giải nén khớp. [Validation](artifacts.md) · [Held-out](heldout-artifacts.md). |
| `python experiments/week2.py verify --input …` và `python reports/week2/verify_confirmed_test.py --input … --latex` | Mỗi giai đoạn đạt 150/150 Main6 và 600/600 Extended30, lỗi hoặc thiếu 0. Giữ SHA lock ở trên. Bảng CSV khớp gói release. Proof đầy đủ trong gói held-out có thêm 750 bản ghi hash theo lượt so với bản tóm tắt trong Git. |
| Reproduction tuần 1 | `shasum` đạt và `reproduction_handoff` dựng lại 25 nhóm từ 250 trial CSV. Giới hạn kiểm raw AUC và sai khác LOF/Breastw được ghi tại nguồn. [Reproduction](../reproduction-analysis.md). |
| `python reports/ieee/generate_week2.py --lock experiments/week2-lock.json`, `verify_confirmed_test.py --latex`, `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex` | Bảng, hình và deltas sinh lại khớp từng byte. PDF IEEE 6 trang render và kiểm từng trang. Công thức, bảng, hình, caption và References hiển thị đầy đủ. Trích dẫn và tham chiếu đều resolve. |

Đối chiếu trực tiếp các số trích Bảng IV–V, setup và quy tắc đuôi với paper,
kiểm metadata bản journal 2023 và hạng Q1 Information Systems năm 2023.
[Paper](https://arxiv.org/html/2201.00382v3#S4) ·
[Metadata journal](https://publications.pik-potsdam.de/pubman/faces/ViewItemFullPage.jsp?itemId=item_26927_4&view=EXPORT) ·
[SCImago](https://www.scimagojr.com/journalsearch.php?q=17362&tip=sid).

Satimage-2 có 14 positives trong 1.161 dòng mỗi seed và mỗi giai đoạn.
Không có ties tại biên hạng 14. Top 14 lấy 0–1/9–11 positives trên validation
và 1/10–11 trên held-out (Paper/Background). Tính lại macro AP có và bỏ
entry này từ số chưa làm tròn. Mức tăng Main6 là 0.152442/0.045619 trên
validation và 0.195105/0.077905 trên held-out. Với AI4I seed 0, tái tạo đủ
2.000 score từ trọng số đã lưu rồi kiểm cutoff train 7.261743465109,
TP/FP/FN/TN, feature contributions và ba tỷ lệ đuôi. [IEEE PDF](../ieee/main.pdf).

Lượt này xác minh lại artifact và tái tạo ví dụ minh họa từ train đã khóa.
Windows chưa được kiểm trực tiếp. Video, ZIP cuối và vấn đáp thuộc tuần 3.

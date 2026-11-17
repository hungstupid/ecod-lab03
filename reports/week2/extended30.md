# Validation — extended30

Nguồn: `week2-extended30-final`; 900/900 lượt, lỗi 0; chưa chấm test. Mean ± sample SD trên các seed, mỗi dataset riêng. Số bên dưới sinh từ raw scores đã đối chiếu lại bằng API của Phúc.

| Dataset | Model | AP | ROC-AUC |
| --- | --- | --- | --- |
| dami-arrhythmia | ecod-background-train | 0.775284 ± 0.034741 | 0.770134 ± 0.031376 |
| dami-arrhythmia | ecod-paper | 0.729369 ± 0.056877 | 0.732802 ± 0.051819 |
| dami-arrhythmia | ecod-ratio-A | 0.772062 ± 0.034748 | 0.767098 ± 0.032950 |
| dami-cardiotocography | ecod-background-train | 0.375494 ± 0.027054 | 0.614319 ± 0.022500 |
| dami-cardiotocography | ecod-paper | 0.357664 ± 0.039296 | 0.633801 ± 0.030538 |
| dami-cardiotocography | ecod-ratio-A | 0.379268 ± 0.026791 | 0.628402 ± 0.022267 |
| dami-heartdisease | ecod-background-train | 0.747588 ± 0.076327 | 0.777639 ± 0.066687 |
| dami-heartdisease | ecod-paper | 0.662386 ± 0.083759 | 0.662778 ± 0.089943 |
| dami-heartdisease | ecod-ratio-A | 0.741306 ± 0.077296 | 0.769028 ± 0.067662 |
| dami-hepatitis | ecod-background-train | 0.778571 ± 0.227602 | 0.917216 ± 0.109177 |
| dami-hepatitis | ecod-paper | 0.681710 ± 0.234798 | 0.859982 ± 0.134185 |
| dami-hepatitis | ecod-ratio-A | 0.755238 ± 0.240239 | 0.917216 ± 0.099677 |
| dami-internetads | ecod-background-train | 0.650702 ± 0.041656 | 0.819477 ± 0.023113 |
| dami-internetads | ecod-paper | 0.538660 ± 0.055362 | 0.694818 ± 0.035645 |
| dami-internetads | ecod-ratio-A | 0.623317 ± 0.044385 | 0.803758 ± 0.023739 |
| dami-ionosphere | ecod-background-train | 0.640885 ± 0.065207 | 0.698222 ± 0.068107 |
| dami-ionosphere | ecod-paper | 0.646114 ± 0.060172 | 0.737511 ± 0.053918 |
| dami-ionosphere | ecod-ratio-A | 0.643553 ± 0.065927 | 0.723200 ± 0.063008 |
| dami-kddcup99 | ecod-background-train | 0.345209 ± 0.057171 | 0.991654 ± 0.001724 |
| dami-kddcup99 | ecod-paper | 0.382322 ± 0.069772 | 0.991675 ± 0.001800 |
| dami-kddcup99 | ecod-ratio-A | 0.357601 ± 0.063309 | 0.991919 ± 0.001654 |
| dami-lymphography | ecod-background-train | 0.900000 ± 0.210819 | 0.993103 ± 0.014539 |
| dami-lymphography | ecod-paper | 0.950000 ± 0.158114 | 0.996552 ± 0.010904 |
| dami-lymphography | ecod-ratio-A | 0.900000 ± 0.210819 | 0.993103 ± 0.014539 |
| dami-pima | ecod-background-train | 0.611953 ± 0.051593 | 0.736926 ± 0.034298 |
| dami-pima | ecod-paper | 0.482591 ± 0.043902 | 0.603370 ± 0.044699 |
| dami-pima | ecod-ratio-A | 0.606952 ± 0.050239 | 0.729759 ± 0.034170 |
| dami-shuttle | ecod-background-train | 0.049791 ± 0.010178 | 0.776833 ± 0.048967 |
| dami-shuttle | ecod-paper | 0.043498 ± 0.010094 | 0.724167 ± 0.049086 |
| dami-shuttle | ecod-ratio-A | 0.050769 ± 0.010553 | 0.781000 ± 0.049772 |
| dami-spambase | ecod-background-train | 0.505326 ± 0.005615 | 0.669589 ± 0.006768 |
| dami-spambase | ecod-paper | 0.524604 ± 0.009446 | 0.658594 ± 0.006681 |
| dami-spambase | ecod-ratio-A | 0.507635 ± 0.006781 | 0.668234 ± 0.006491 |
| dami-stamps | ecod-background-train | 0.518472 ± 0.153911 | 0.942742 ± 0.025879 |
| dami-stamps | ecod-paper | 0.377317 ± 0.127273 | 0.868011 ± 0.040520 |
| dami-stamps | ecod-ratio-A | 0.514556 ± 0.150178 | 0.941398 ± 0.024533 |
| dami-waveform | ecod-background-train | 0.087064 ± 0.017865 | 0.802795 ± 0.023211 |
| dami-waveform | ecod-paper | 0.078164 ± 0.017658 | 0.744477 ± 0.038547 |
| dami-waveform | ecod-ratio-A | 0.086396 ± 0.019927 | 0.797429 ± 0.024156 |
| dami-wbc | ecod-background-train | 0.883333 ± 0.172133 | 0.990698 ± 0.013201 |
| dami-wbc | ecod-paper | 0.883333 ± 0.172133 | 0.990698 ± 0.013201 |
| dami-wbc | ecod-ratio-A | 0.883333 ± 0.172133 | 0.990698 ± 0.013201 |
| dami-wdbc | ecod-background-train | 0.610799 ± 0.143242 | 0.893750 ± 0.076217 |
| dami-wdbc | ecod-paper | 0.719401 ± 0.211364 | 0.936111 ± 0.056398 |
| dami-wdbc | ecod-ratio-A | 0.651614 ± 0.188550 | 0.890972 ± 0.082106 |
| dami-wpbc | ecod-background-train | 0.273542 ± 0.059402 | 0.496333 ± 0.076100 |
| dami-wpbc | ecod-paper | 0.273448 ± 0.036412 | 0.525333 ± 0.066075 |
| dami-wpbc | ecod-ratio-A | 0.274903 ± 0.059671 | 0.501333 ± 0.073857 |
| odds-arrhythmia | ecod-background-train | 0.560162 ± 0.090167 | 0.821598 ± 0.062934 |
| odds-arrhythmia | ecod-paper | 0.475727 ± 0.091420 | 0.784615 ± 0.072801 |
| odds-arrhythmia | ecod-ratio-A | 0.541045 ± 0.079514 | 0.818935 ± 0.056548 |
| odds-breastw | ecod-background-train | 0.988589 ± 0.007821 | 0.994078 ± 0.003658 |
| odds-breastw | ecod-paper | 0.981502 ± 0.009248 | 0.989209 ± 0.005009 |
| odds-breastw | ecod-ratio-A | 0.988738 ± 0.007837 | 0.994148 ± 0.003686 |
| odds-cardio | ecod-background-train | 0.532686 ± 0.039184 | 0.874079 ± 0.021901 |
| odds-cardio | ecod-paper | 0.419851 ± 0.050503 | 0.865697 ± 0.024112 |
| odds-cardio | ecod-ratio-A | 0.535335 ± 0.035371 | 0.883893 ± 0.016674 |
| odds-ionosphere | ecod-background-train | 0.682070 ± 0.067723 | 0.729600 ± 0.066009 |
| odds-ionosphere | ecod-paper | 0.663169 ± 0.064791 | 0.748178 ± 0.057131 |
| odds-ionosphere | ecod-ratio-A | 0.688497 ± 0.072381 | 0.750933 ± 0.065279 |
| odds-lympho | ecod-background-train | 0.866667 ± 0.281091 | 0.986207 ± 0.029078 |
| odds-lympho | ecod-paper | 0.900000 ± 0.210819 | 0.993103 ± 0.014539 |
| odds-lympho | ecod-ratio-A | 0.866667 ± 0.281091 | 0.986207 ± 0.029078 |
| odds-mammography | ecod-background-train | 0.451880 ± 0.071412 | 0.913436 ± 0.010828 |
| odds-mammography | ecod-paper | 0.426633 ± 0.074047 | 0.908127 ± 0.013437 |
| odds-mammography | ecod-ratio-A | 0.461701 ± 0.072084 | 0.913597 ± 0.010845 |
| odds-optdigits | ecod-background-train | 0.043928 ± 0.003087 | 0.684633 ± 0.019516 |
| odds-optdigits | ecod-paper | 0.050526 ± 0.006397 | 0.689678 ± 0.022198 |
| odds-optdigits | ecod-ratio-A | 0.047381 ± 0.003493 | 0.703241 ± 0.017989 |
| odds-pima | ecod-background-train | 0.611953 ± 0.051593 | 0.736926 ± 0.034298 |
| odds-pima | ecod-paper | 0.482591 ± 0.043902 | 0.603370 ± 0.044699 |
| odds-pima | ecod-ratio-A | 0.606952 ± 0.050239 | 0.729759 ± 0.034170 |
| odds-satellite | ecod-background-train | 0.630025 ± 0.019839 | 0.642950 ± 0.021299 |
| odds-satellite | ecod-paper | 0.347949 ± 0.021679 | 0.499514 ± 0.023706 |
| odds-satellite | ecod-ratio-A | 0.628697 ± 0.020115 | 0.638949 ± 0.021661 |
| odds-satimage-2 | ecod-background-train | 0.785839 ± 0.041282 | 0.978360 ± 0.017720 |
| odds-satimage-2 | ecod-paper | 0.078436 ± 0.012835 | 0.859285 ± 0.023844 |
| odds-satimage-2 | ecod-ratio-A | 0.775925 ± 0.040005 | 0.977320 ± 0.018089 |
| odds-shuttle | ecod-background-train | 0.982902 ± 0.011772 | 0.997394 ± 0.001231 |
| odds-shuttle | ecod-paper | 0.895726 ± 0.022697 | 0.993349 ± 0.001801 |
| odds-shuttle | ecod-ratio-A | 0.981942 ± 0.013113 | 0.997354 ± 0.001235 |
| odds-speech | ecod-background-train | 0.037763 ± 0.016644 | 0.520793 ± 0.074048 |
| odds-speech | ecod-paper | 0.024329 ± 0.006799 | 0.497253 ± 0.076071 |
| odds-speech | ecod-ratio-A | 0.037844 ± 0.016805 | 0.520034 ± 0.074357 |
| odds-wbc | ecod-background-train | 0.715407 ± 0.149047 | 0.963542 ± 0.017187 |
| odds-wbc | ecod-paper | 0.705832 ± 0.172038 | 0.924653 ± 0.051294 |
| odds-wbc | ecod-ratio-A | 0.699816 ± 0.153307 | 0.958681 ± 0.020473 |
| odds-wine | ecod-background-train | 0.568526 ± 0.203049 | 0.889583 ± 0.103493 |
| odds-wine | ecod-paper | 0.499110 ± 0.266387 | 0.822917 ± 0.178744 |
| odds-wine | ecod-ratio-A | 0.567976 ± 0.204155 | 0.887500 ± 0.107672 |

Macro-average của mean từng dataset (không gộp dòng):

| Model | AP | ROC-AUC |
| --- | --- | --- |
| ecod-background-train | 0.573747 | 0.820820 |
| ecod-paper | 0.509399 | 0.784654 |
| ecod-ratio-A | 0.572567 | 0.821837 |

Hiệu chỉnh nền so với đối chứng, đếm trên mean mỗi dataset; hòa nếu |delta| ≤ 1e-12:

| Đối chứng | Chỉ số | Tăng | Hòa | Giảm |
| --- | --- | --- | --- | --- |
| ecod-ratio-A | ap | 14 | 3 | 13 |
| ecod-ratio-A | roc_auc | 16 | 4 | 10 |
| ecod-paper | ap | 22 | 1 | 7 |
| ecod-paper | roc_auc | 20 | 1 | 9 |

Không suy ra ý nghĩa thống kê từ các đếm này. So với ECODPaper là thay đổi tổng thể; chỉ so với ecod-ratio-A mới kiểm soát các thành phần ngoài hiệu chỉnh nền.

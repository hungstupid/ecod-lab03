# Validation — main6

Nguồn: `week2-main6-final`; 210/210 lượt, lỗi 0; chưa chấm test. Mean ± sample SD trên các seed, mỗi dataset riêng. Số bên dưới sinh từ raw scores đã đối chiếu lại bằng API của Phúc.

| Dataset | Model | AP | ROC-AUC |
| --- | --- | --- | --- |
| ai4i | ecod-background-train | 0.164064 ± 0.039374 | 0.814242 ± 0.007959 |
| ai4i | ecod-neutral | 0.170175 ± 0.041905 | 0.822281 ± 0.009066 |
| ai4i | ecod-paper | 0.085138 ± 0.018600 | 0.749414 ± 0.015852 |
| ai4i | ecod-ratio-A | 0.165542 ± 0.041085 | 0.816329 ± 0.008149 |
| ai4i | hbos-numpy | 0.116830 ± 0.016394 | 0.768906 ± 0.012406 |
| ai4i | isolation-forest | 0.153332 ± 0.026139 | 0.805185 ± 0.014430 |
| ai4i | lof | 0.180789 ± 0.043211 | 0.790741 ± 0.026193 |
| breastw | ecod-background-train | 0.987559 ± 0.010301 | 0.993914 ± 0.004536 |
| breastw | ecod-neutral | 0.985545 ± 0.012471 | 0.992837 ± 0.005629 |
| breastw | ecod-paper | 0.979839 ± 0.012462 | 0.988390 ± 0.006488 |
| breastw | ecod-ratio-A | 0.987698 ± 0.010235 | 0.993961 ± 0.004513 |
| breastw | hbos-numpy | 0.953341 ± 0.037644 | 0.983801 ± 0.009496 |
| breastw | isolation-forest | 0.977351 ± 0.014069 | 0.990262 ± 0.003474 |
| breastw | lof | 0.316550 ± 0.011453 | 0.456507 ± 0.028365 |
| cardio | ecod-background-train | 0.544951 ± 0.049183 | 0.870108 ± 0.011110 |
| cardio | ecod-neutral | 0.538940 ± 0.069968 | 0.919707 ± 0.023059 |
| cardio | ecod-paper | 0.438484 ± 0.056254 | 0.855693 ± 0.021946 |
| cardio | ecod-ratio-A | 0.554946 ± 0.039815 | 0.881968 ± 0.010978 |
| cardio | hbos-numpy | 0.426132 ± 0.061128 | 0.822615 ± 0.016386 |
| cardio | isolation-forest | 0.579325 ± 0.060558 | 0.929823 ± 0.017197 |
| cardio | lof | 0.198232 ± 0.030416 | 0.616849 ± 0.034348 |
| ionosphere | ecod-background-train | 0.672308 ± 0.088714 | 0.720178 ± 0.084070 |
| ionosphere | ecod-neutral | 0.657532 ± 0.080286 | 0.743467 ± 0.064254 |
| ionosphere | ecod-paper | 0.660955 ± 0.053907 | 0.735289 ± 0.054648 |
| ionosphere | ecod-ratio-A | 0.672081 ± 0.093482 | 0.742044 ± 0.080528 |
| ionosphere | hbos-numpy | 0.366489 ± 0.042268 | 0.550044 ± 0.053019 |
| ionosphere | isolation-forest | 0.822628 ± 0.067793 | 0.859378 ± 0.060134 |
| ionosphere | lof | 0.839410 ± 0.055068 | 0.878400 ± 0.026986 |
| mammography | ecod-background-train | 0.451741 ± 0.098648 | 0.913674 ± 0.010518 |
| mammography | ecod-neutral | 0.463097 ± 0.094216 | 0.913837 ± 0.011744 |
| mammography | ecod-paper | 0.428114 ± 0.100343 | 0.909101 ± 0.013092 |
| mammography | ecod-ratio-A | 0.463220 ± 0.099760 | 0.914082 ± 0.010643 |
| mammography | hbos-numpy | 0.163229 ± 0.044540 | 0.849982 ± 0.015801 |
| mammography | isolation-forest | 0.202274 ± 0.061190 | 0.863654 ± 0.018912 |
| mammography | lof | 0.116027 ± 0.037344 | 0.741260 ± 0.051109 |
| satimage-2 | ecod-background-train | 0.761394 ± 0.047330 | 0.970594 ± 0.022694 |
| satimage-2 | ecod-neutral | 0.615242 ± 0.033938 | 0.961340 ± 0.025193 |
| satimage-2 | ecod-paper | 0.074833 ± 0.006828 | 0.849794 ± 0.029876 |
| satimage-2 | ecod-ratio-A | 0.753291 ± 0.047064 | 0.969436 ± 0.023220 |
| satimage-2 | hbos-numpy | 0.709538 ± 0.016523 | 0.975701 ± 0.018575 |
| satimage-2 | isolation-forest | 0.905835 ± 0.031720 | 0.995043 ± 0.004507 |
| satimage-2 | lof | 0.049650 ± 0.008344 | 0.522319 ± 0.092703 |

Macro-average của mean từng dataset (không gộp dòng):

| Model | AP | ROC-AUC |
| --- | --- | --- |
| ecod-background-train | 0.597003 | 0.880451 |
| ecod-neutral | 0.571755 | 0.892245 |
| ecod-paper | 0.444560 | 0.847947 |
| ecod-ratio-A | 0.599463 | 0.886303 |
| hbos-numpy | 0.455926 | 0.825175 |
| isolation-forest | 0.606791 | 0.907224 |
| lof | 0.283443 | 0.667680 |

Hiệu chỉnh nền so với đối chứng, đếm trên mean mỗi dataset; hòa nếu |delta| ≤ 1e-12:

| Đối chứng | Chỉ số | Tăng | Hòa | Giảm |
| --- | --- | --- | --- | --- |
| ecod-ratio-A | ap | 2 | 0 | 4 |
| ecod-ratio-A | roc_auc | 1 | 0 | 5 |
| ecod-paper | ap | 6 | 0 | 0 |
| ecod-paper | roc_auc | 5 | 0 | 1 |

Không suy ra ý nghĩa thống kê từ các đếm này. So với ECODPaper là thay đổi tổng thể; chỉ so với ecod-ratio-A mới kiểm soát các thành phần ngoài hiệu chỉnh nền.

# ECOD — phân tích validation thật, seed 0

Chọn seed 0 trước khi xem kết quả, không chọn seed tốt nhất. Nhãn 1 = bất thường.
Ngưỡng phân vị 95% điểm train chỉ dùng mô tả TP/FP/FN; AP/AUC không cần ngưỡng.
Đóng góp theo nhánh có tổng lớn nhất, không lấy max riêng từng cột.
Các giá trị x dưới đây ở đơn vị gốc; đóng góp tính trên đặc trưng sau tiền xử lý train.

## breastw

TP=12, FP=0, FN=36; selected 2 correct detections and 2 mistakes.

AP=0.990381, ROC-AUC=0.993914, train threshold=17.616716.

| Case | Original row | Label | Score | Winning branch | Top feature contributions (original x; -log tail) |
|---|---:|---:|---:|---|---|
| TP | 467 | 1 | 24.543747 | right | feature_8: x=10; 4.4043; feature_6: x=10; 3.5288; feature_4: x=10; 3.2411; feature_3: x=10; 2.6125; feature_7: x=10; 2.5797 |
| TP | 346 | 1 | 23.196712 | right | feature_8: x=10; 4.4043; feature_4: x=10; 3.2411; feature_3: x=10; 2.6125; feature_7: x=10; 2.5797; feature_6: x=8; 2.5172 |
| FN | 440 | 1 | 7.152734 | right | feature_0: x=10; 2.3761; feature_8: x=2; 1.8241; feature_5: x=6; 1.3693; feature_1: x=2; 0.8042; feature_2: x=2; 0.7054 |
| FN | 49 | 1 | 7.297910 | right | feature_7: x=4; 1.4390; feature_3: x=4; 1.3790; feature_5: x=4; 1.1159; feature_1: x=3; 0.9575; feature_2: x=3; 0.9078 |

## cardio

TP=10, FP=14, FN=25; selected 2 correct detections and 2 mistakes.

AP=0.464703, ROC-AUC=0.870263, train threshold=32.524435.

| Case | Original row | Label | Score | Winning branch | Top feature contributions (original x; -log tail) |
|---|---:|---:|---:|---|---|
| TP | 1713 | 1 | 50.360708 | auto | feature_18: x=-4.044; 7.0012; feature_6: x=5.685; 5.3918; feature_16: x=-3.666; 4.9218; feature_17: x=-2.744; 4.3622; feature_2: x=6.242; 4.2932 |
| TP | 1781 | 1 | 46.200810 | auto | feature_5: x=19.9; 7.0012; feature_17: x=-3.638; 7.0012; feature_18: x=-3.976; 7.0012; feature_16: x=-4.147; 5.9026; feature_4: x=2.395; 3.4749 |
| FP | 312 | 0 | 43.932559 | right | feature_18: x=2.369; 5.6150; feature_16: x=2.646; 5.3918; feature_1: x=2.876; 4.9218; feature_17: x=1.981; 4.5163; feature_11: x=1.963; 4.1109 |
| FN | 1728 | 1 | 19.168180 | left | feature_8: x=-1.21; 2.9582; feature_19: x=-0.6906; 2.8424; feature_3: x=-1.636; 2.2563; feature_13: x=-1.17; 2.0960; feature_10: x=-0.6151; 1.2711 |

## mammography

TP=34, FP=92, FN=18; selected 2 correct detections and 2 mistakes.

AP=0.512939, ROC-AUC=0.907076, train threshold=11.734554.

| Case | Original row | Label | Score | Winning branch | Top feature contributions (original x; -log tail) |
|---|---:|---:|---:|---|---|
| TP | 3337 | 1 | 20.078694 | right | feature_4: x=13.75; 7.4249; feature_3: x=3.002; 5.4100; feature_0: x=1.807; 3.5908; feature_1: x=1.043; 2.3994; feature_5: x=0.6906; 0.8966 |
| TP | 7822 | 1 | 20.077751 | right | feature_4: x=13.75; 7.4249; feature_3: x=3.002; 5.4100; feature_0: x=2.259; 3.8986; feature_1: x=0.2155; 1.7104; feature_5: x=0.9618; 1.2770 |
| FP | 428 | 0 | 16.228829 | right | feature_3: x=1.972; 3.8006; feature_0: x=1.791; 3.5855; feature_1: x=2.135; 3.0121; feature_5: x=1.294; 2.4851; feature_2: x=0.4452; 1.7371 |
| FN | 8928 | 1 | 3.451048 | left | feature_2: x=-0.4564; 1.0465; feature_3: x=-0.8596; 0.6700; feature_5: x=-0.9457; 0.6700; feature_1: x=-0.3419; 0.5507; feature_4: x=-0.3779; 0.2709 |

## satimage-2

TP=7, FP=45, FN=7; selected 2 correct detections and 2 mistakes.

AP=0.076880, ROC-AUC=0.841761, train threshold=93.404864.

| Case | Original row | Label | Score | Winning branch | Top feature contributions (original x; -log tail) |
|---|---:|---:|---:|---|---|
| TP | 5742 | 1 | 108.359112 | auto | feature_3: x=144; 7.0565; feature_7: x=144; 7.0565; feature_19: x=142; 7.0565; feature_31: x=140; 7.0565; feature_15: x=142; 6.7688 |
| TP | 5754 | 1 | 104.408607 | auto | feature_7: x=146; 7.4619; feature_19: x=143; 7.4619; feature_3: x=142; 6.7688; feature_5: x=29; 6.7688; feature_35: x=137; 6.7688 |
| FP | 353 | 0 | 164.114321 | right | feature_1: x=131; 8.1551; feature_18: x=139; 8.1551; feature_14: x=139; 7.0565; feature_17: x=126; 6.7688; feature_29: x=126; 6.5456 |
| FN | 5749 | 1 | 42.199991 | right | feature_27: x=125; 4.9770; feature_15: x=103; 3.9504; feature_26: x=123; 3.1579; feature_9: x=111; 2.1316; feature_20: x=88; 2.0173 |

## ionosphere

TP=7, FP=0, FN=18; selected 2 correct detections and 2 mistakes.

AP=0.697656, ROC-AUC=0.756444, train threshold=49.583507.

| Case | Original row | Label | Score | Winning branch | Top feature contributions (original x; -log tail) |
|---|---:|---:|---:|---|---|
| TP | 196 | 1 | 54.272886 | right | feature_24: x=1; 3.2677; feature_14: x=1; 3.0445; feature_4: x=1; 2.7822; feature_10: x=1; 2.7822; feature_12: x=1; 2.7081 |
| TP | 136 | 1 | 53.801525 | left | feature_9: x=-1; 3.5553; feature_15: x=-0.9804; 3.4012; feature_23: x=-1; 3.1499; feature_1: x=-1; 3.0445; feature_5: x=-0.7569; 2.9492 |
| FN | 85 | 1 | 29.301328 | right | feature_6: x=1; 2.4567; feature_14: x=0.6791; 2.3026; feature_22: x=0.4552; 1.8814; feature_24: x=0.1642; 1.6094; feature_5: x=1; 1.5859 |
| FN | 63 | 1 | 32.491984 | right | feature_10: x=1; 2.7822; feature_32: x=1; 2.6391; feature_6: x=1; 2.4567; feature_28: x=1; 2.4567; feature_2: x=1; 2.4027 |

## ai4i

TP=7, FP=102, FN=61; selected 2 correct detections and 2 mistakes.

AP=0.076413, ROC-AUC=0.761973, train threshold=10.576306.

| Case | Original row | Label | Score | Winning branch | Top feature contributions (original x; -log tail) |
|---|---:|---:|---:|---|---|
| TP | 1784 | 1 | 13.765145 | left | Torque [Nm]: x=3.8; 8.6995; Process temperature [K]: x=308; 2.3914; Air temperature [K]: x=298.3; 1.3704; Tool wear [min]: x=57; 1.3038; Rotational speed [rpm]: x=2886; -0.0000 |
| TP | 5334 | 1 | 13.513080 | right | Rotational speed [rpm]: x=2706; 7.3132; Process temperature [K]: x=312.6; 3.0791; Air temperature [K]: x=303.4; 2.7567; Tool wear [min]: x=65; 0.3634; Torque [Nm]: x=9.8; 0.0007 |
| FP | 919 | 0 | 19.249707 | left | Air temperature [K]: x=295.4; 8.6995; Process temperature [K]: x=305.8; 8.6995; Rotational speed [rpm]: x=1407; 1.5856; Torque [Nm]: x=50.7; 0.1448; Tool wear [min]: x=192; 0.1203 |
| FN | 5941 | 1 | 4.343187 | right | Torque [Nm]: x=48.5; 1.6288; Process temperature [K]: x=310.7; 1.0300; Air temperature [K]: x=300.6; 0.8867; Tool wear [min]: x=78; 0.4479; Rotational speed [rpm]: x=1438; 0.3498 |

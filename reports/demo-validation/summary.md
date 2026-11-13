# DEMO / SYNTHETIC — NOT BENCHMARK RESULTS

Mean ± sample standard deviation (ddof=1). Ranking scores: higher = more anomalous.
Fit and scoring exclude loading, preprocessing, plotting and metric computation.
Splits may overlap; SD is descriptive variability, not a confidence interval.

| Dataset | Model | Protocol | Backend | Runs | AP | ROC-AUC | Fit (s) | Score (s) | Total (s) |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| synthetic-demo | ecod | fixed_train | numpy | 5 | 0.2787 ± 0.0019 | 0.5282 ± 0.0321 | 0.0015 ± 0.0029 | 0.0001 ± 0.0001 | 0.0016 ± 0.0030 |
| synthetic-demo | hbos | fixed_train | numpy | 5 | 0.2897 ± 0.0084 | 0.6460 ± 0.0926 | 0.0003 ± 0.0001 | 0.0001 ± 0.0000 | 0.0004 ± 0.0001 |
| synthetic-demo | iforest | fixed_train | sklearn | 5 | 0.2855 ± 0.0058 | 0.6081 ± 0.0589 | 0.0688 ± 0.0040 | 0.0041 ± 0.0007 | 0.0729 ± 0.0036 |
| synthetic-demo | lof | fixed_train | sklearn | 5 | 0.2873 ± 0.0688 | 0.6935 ± 0.1636 | 0.0019 ± 0.0006 | 0.0006 ± 0.0001 | 0.0024 ± 0.0007 |

## Coverage

- synthetic-demo / ecod / fixed_train: seeds 0,1,2,3,4 (5/5).
- synthetic-demo / hbos / fixed_train: seeds 0,1,2,3,4 (5/5).
- synthetic-demo / iforest / fixed_train: seeds 0,1,2,3,4 (5/5).
- synthetic-demo / lof / fixed_train: seeds 0,1,2,3,4 (5/5).

## ECOD examples

Selection: first two highest-scoring TP; highest-scoring FP and lowest-scoring FN when present.
Threshold is fixed from training scores, using score >= threshold. AP/AUC do not use it.

### synthetic-demo / fixed_train / seed 0

TP=2, FP=2, FN=2; selected 2 correct detections and 2 mistakes.

| Case | Row ID | Label | Anomaly score | Train threshold | Features |
|---|---|---:|---:|---:|---|
| TP | seed0-row60 | 1 | 11.407565 | 4.793528 | {"feature_1": "8.0", "feature_2": "8.0"} |
| TP | seed0-row61 | 1 | 11.407565 | 4.793528 | {"feature_1": "-8.0", "feature_2": "-8.0"} |
| FP | seed0-row62 | 0 | 11.407565 | 4.793528 | {"feature_1": "9.0", "feature_2": "9.0"} |
| FN | seed0-row64 | 1 | 1.477630 | 4.793528 | {"feature_1": "0.0", "feature_2": "0.0"} |

### synthetic-demo / fixed_train / seed 1

TP=2, FP=3, FN=2; selected 2 correct detections and 2 mistakes.

| Case | Row ID | Label | Anomaly score | Train threshold | Features |
|---|---|---:|---:|---:|---|
| TP | seed1-row60 | 1 | 11.407565 | 4.807428 | {"feature_1": "8.0", "feature_2": "8.0"} |
| TP | seed1-row61 | 1 | 11.407565 | 4.807428 | {"feature_1": "-8.0", "feature_2": "-8.0"} |
| FP | seed1-row62 | 0 | 11.407565 | 4.807428 | {"feature_1": "9.0", "feature_2": "9.0"} |
| FN | seed1-row64 | 1 | 1.394864 | 4.807428 | {"feature_1": "0.0", "feature_2": "0.0"} |

### synthetic-demo / fixed_train / seed 2

TP=2, FP=2, FN=2; selected 2 correct detections and 2 mistakes.

| Case | Row ID | Label | Anomaly score | Train threshold | Features |
|---|---|---:|---:|---:|---|
| TP | seed2-row60 | 1 | 11.407565 | 4.977042 | {"feature_1": "8.0", "feature_2": "8.0"} |
| TP | seed2-row61 | 1 | 11.407565 | 4.977042 | {"feature_1": "-8.0", "feature_2": "-8.0"} |
| FP | seed2-row62 | 0 | 11.407565 | 4.977042 | {"feature_1": "9.0", "feature_2": "9.0"} |
| FN | seed2-row64 | 1 | 1.497151 | 4.977042 | {"feature_1": "0.0", "feature_2": "0.0"} |

### synthetic-demo / fixed_train / seed 3

TP=2, FP=2, FN=2; selected 2 correct detections and 2 mistakes.

| Case | Row ID | Label | Anomaly score | Train threshold | Features |
|---|---|---:|---:|---:|---|
| TP | seed3-row60 | 1 | 11.407565 | 4.709055 | {"feature_1": "8.0", "feature_2": "8.0"} |
| TP | seed3-row61 | 1 | 11.407565 | 4.709055 | {"feature_1": "-8.0", "feature_2": "-8.0"} |
| FP | seed3-row62 | 0 | 11.407565 | 4.709055 | {"feature_1": "9.0", "feature_2": "9.0"} |
| FN | seed3-row65 | 1 | 1.436886 | 4.709055 | {"feature_1": "0.1", "feature_2": "0.1"} |

### synthetic-demo / fixed_train / seed 4

TP=2, FP=2, FN=2; selected 2 correct detections and 2 mistakes.

| Case | Row ID | Label | Anomaly score | Train threshold | Features |
|---|---|---:|---:|---:|---|
| TP | seed4-row60 | 1 | 11.407565 | 4.442203 | {"feature_1": "8.0", "feature_2": "8.0"} |
| TP | seed4-row61 | 1 | 11.407565 | 4.442203 | {"feature_1": "-8.0", "feature_2": "-8.0"} |
| FP | seed4-row62 | 0 | 11.407565 | 4.442203 | {"feature_1": "9.0", "feature_2": "9.0"} |
| FN | seed4-row64 | 1 | 1.440399 | 4.442203 | {"feature_1": "0.0", "feature_2": "0.0"} |

## Figures

![curves-00](curves-00.png)

![curves-01](curves-01.png)

![curves-02](curves-02.png)

![curves-03](curves-03.png)

![curves-04](curves-04.png)

![dataset-00](dataset-00.png)

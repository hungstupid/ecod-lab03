import csv
import sys
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score

run = Path(sys.argv[1])
with open(run / "trials.csv", newline="") as f:
    rows = list(csv.DictReader(f))

worst = 0.0
bad = []

for r in rows:
    f = (
        run / "scores" / r["dataset"]
        / f"trial_{r['trial']}" / f"{r['model']}.npz"
    )

    if not f.exists():
        bad.append(f"Thiếu file: {f}")
        continue

    with np.load(f) as z:
        auc = roc_auc_score(z["y_true"], z["scores"])
        worst = max(worst, abs(auc - float(r["roc_auc"])))

        if len(z["scores"]) != int(r["n_eval"]):
            bad.append(f"{f}: n_eval không khớp")

        if int(z["y_true"].sum()) != int(r["n_anomaly_eval"]):
            bad.append(f"{f}: số anomaly không khớp")

        if len(set(z["row_indices"].tolist())) != len(z["row_indices"]):
            bad.append(f"{f}: row_indices bị trùng")

print(f"Số lượt: {len(rows)}")
print(f"Sai lệch AUC lớn nhất: {worst:.2e}")
print(f"Số vấn đề: {len(bad)}")

for item in bad[:20]:
    print("-", item)

sys.exit(1 if bad or len(rows) != 250 or worst > 1e-9 else 0)

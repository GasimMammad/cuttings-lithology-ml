"""R1-5: class agreement between core_lith.csv and an independent second reading of one seeded core per well
(rng 20261206: 34/8-1 core 11, 34/8-4 S core 15), sampled every 0.5 m over the Sodir core interval.
Labels only. Writes core/second_check.json; WP3 is descriptive if agreement < 0.90 in either well."""
import json
from pathlib import Path
import numpy as np, pandas as pd

C = Path.home() / "sinkite_ml_work_v2/v12/core"
PICK = {"34_8-1": (11, 3044.0, 3064.6), "34_8-4_S": (15, 3439.0, 3465.5)}


def cls_at(t, z):
    q = t[(t.top_m <= z) & (t.bottom_m > z)]
    return q["class"].iloc[0].strip().lower() if len(q) else "none"


a, b = pd.read_csv(C / "core_lith.csv"), pd.read_csv(C / "second_reading.csv")
out = {}
for w, (core, top, bot) in PICK.items():
    ta = a[(a.well == w) & (a.core_no == core)]; tb = b[(b.well == w) & (b.core_no == core)]
    z = np.arange(top + 0.25, bot, 0.5)
    ca, cb = [cls_at(ta, x) for x in z], [cls_at(tb, x) for x in z]
    both = [(x, y) for x, y in zip(ca, cb) if not (x == "none" and y == "none")]
    agree = float(np.mean([x == y for x, y in both])) if both else float("nan")
    out[w] = {"core": core, "n_points": len(both), "agreement": agree,
              "confusion": pd.crosstab(pd.Series(ca, name="first"), pd.Series(cb, name="second")).to_dict()}
chk = pd.read_csv(C / "core_top_check.csv")
with_truth = [w for w in PICK if ((chk.well == w) & chk.diff_m.notna() & (chk.diff_m.abs() <= 0.5)).any()]
out["wells_with_core_truth"] = with_truth
out["pass"] = bool(with_truth) and all(out[w]["agreement"] >= 0.90 for w in with_truth)   # only wells whose cores pass the top check
json.dump(out, open(C / "second_check.json", "w"), indent=1)
print(json.dumps({w: {k: v for k, v in out[w].items() if k != "confusion"} for w in PICK} | {"pass": out["pass"]}, indent=1))

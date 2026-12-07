"""v12 WP4 labels: GR sand/clay/mixed/unstable labels for 34/8-1 and 34/8-4 S bags, from v11/label_zones.json
(zones fixed blind on 2 Dec 2026) with the unchanged 03_make_labels.label_well rule. Labels only: no photo,
no prediction, no XRF is read. Writes v12/labels/labels_new.csv and label_counts.txt."""
import sys, os, json, importlib.util
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"))
from pathlib import Path
import numpy as np, pandas as pd
spec = importlib.util.spec_from_file_location("ml", os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts/03_make_labels.py"))
ML = importlib.util.module_from_spec(spec); spec.loader.exec_module(ML)
V12 = Path.home() / "sinkite_ml_work_v2/v12"
Z = json.load(open(Path.home() / "sinkite_ml_work_v2/v11/label_zones.json"))
b = pd.read_csv(V12 / "data/bags13.csv", usecols=["well", "depth_m", "new_well", "tertiary", "shoe15"])
b = b[b.new_well].reset_index(drop=True)
out = []
for w, g in b.groupby("well", sort=True):
    z = Z[w]; gr = ML.load_gr(Path(z["gr_source"])) if "gr_curve" not in z else None
    if gr is None:
        import lasio
        df = lasio.read(z["gr_source"], engine="normal").df(); s = df[z["gr_curve"]].dropna(); gr = s[(s > 0) & (s < 500)].sort_index()
    zones = [{"range": tuple(q["range"]), "sand": tuple(q["sand"]), "shale": tuple(q["shale"])} for q in z["zones"]]
    vsh, lab, zid, _ = ML.label_well(g, gr, zones)
    out.append(pd.DataFrame({"well": w, "depth_m": g.depth_m.values, "tertiary": g.tertiary.values, "shoe15": g.shoe15.values,
                             "vsh": vsh, "label": lab, "zone": [z["zones"][i]["name"] if i >= 0 else "" for i in zid]}))
o = pd.concat(out, ignore_index=True); o.to_csv(V12 / "labels/labels_new.csv", index=False)
t = pd.crosstab([o.well, o.zone], o.label); print(t.to_string())
(V12 / "labels/label_counts.txt").write_text(t.to_string() + "\n")

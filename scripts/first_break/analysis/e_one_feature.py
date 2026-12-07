"""One untrained feature (share of bright, colourless pixels) against Si/Al, next to the network (EA, exploratory, feature seen post hoc among 15). Reads only."""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"))
import numpy as np, pandas as pd
from importlib import import_module
from scipy.stats import wilcoxon
M = import_module("52_v7_photo_to_xrf"); EV = M.EV
from features import FEATURE_NAMES
base, emb = EV.load_tables(); wells = base.well.values; d = base.depth_m.values.astype(float)
p = pd.read_csv(os.path.expanduser("~/sinkite_ml_work_v2/v7/step1_predictions.csv")); S = p.in_S.values.astype(bool); y = p.T1.values
f = base["bright_lowsat_frac"].values.astype(float); out = {}
for nm, q in (("bright", f), ("network", p.pred_RD.values), ("feat15", p.pred_RE.values)): out[nm] = M.per_well_hp(q, y, wells, d, S)
T = pd.DataFrame(out); print(T.round(3).to_string()); print(T.median().round(3).to_dict()); print("net>bright", wilcoxon(T.network - T.bright, alternative="greater").pvalue, (T.network > T.bright).sum())
# hit rate
hits = []
for w in np.unique(wells[S]):
    m = S & (wells == w); o = np.argsort(d[m]); hy, hq = M.highpass(d[m][o], y[m][o]), M.highpass(d[m][o], f[m][o]); ok = np.isfinite(hy) & np.isfinite(hq); hy, hq = hy[ok], hq[ok]; hits.append(((hy >= np.quantile(hy, .8)) & (hq >= np.quantile(hq, .8))).sum() / (hq >= np.quantile(hq, .8)).sum())
print("hit20 bright", np.median(hits).round(3), (np.array(hits) > .2).sum())
# nested check: pick best of 15 features by training wells only, apply to held-out well
E15 = base[FEATURE_NAMES].values.astype(float); R = {}
for k, n in enumerate(FEATURE_NAMES): R[n] = M.per_well_hp(E15[:, k], y, wells, d, S)
R = pd.DataFrame(R); sel = {}
for w in R.index:
    tr = R.drop(w).median(); best = tr.abs().idxmax(); sel[w] = (best, np.sign(tr[best]) * R.loc[w, best])
print("nested pick:", {w: (a, round(b, 2)) for w, (a, b) in sel.items()}, "median", round(np.median([b for a, b in sel.values()]), 3))

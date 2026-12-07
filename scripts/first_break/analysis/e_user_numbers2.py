"""User numbers for the baselines: mean colour, 15 features, network; depth (EA, exploratory). Reads only."""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"))
import numpy as np, pandas as pd
from importlib import import_module
M = import_module("52_v7_photo_to_xrf"); EV = M.EV
from features import FEATURE_NAMES
base, emb = EV.load_tables(); wells = base.well.values; d = base.depth_m.values.astype(float)
p = pd.read_csv(os.path.expanduser("~/sinkite_ml_work_v2/v7/step1_predictions.csv")); S = p.in_S.values.astype(bool); y = p.T1.values
E15 = base[FEATURE_NAMES].values.astype(float); R15 = base[["ref_" + c for c in FEATURE_NAMES]].values.astype(float)
Z = M.zwell_mat(E15, wells, S, R15); cols = [FEATURE_NAMES.index(c) for c in ("lab_L_mean", "lab_a_mean", "lab_b_mean")]
pc, _ = M.cv_predict(Z[:, cols], y, wells, d, S, "RE", lambda w: w)
preds = {"network": p.pred_RD.values, "features15": p.pred_RE.values, "mean_colour": pc, "depth": d}
for k, q in preds.items():
    out = []
    for w in np.unique(wells[S]):
        m = S & (wells == w); o = np.argsort(d[m]); dd, yy, qq = d[m][o], y[m][o], q[m][o]; hy, hq = M.highpass(dd, yy), M.highpass(dd, qq); ok = np.isfinite(hy) & np.isfinite(hq); dd, hy, hq = dd[ok], hy[ok], hq[ok]
        if k == "depth": hq = dd
        i, j = np.triu_indices(len(dd), 1); near = np.abs(dd[i] - dd[j]) <= 50; a = np.abs(hy[i] - hy[j]); big = near & (a >= np.quantile(a[near], .8))
        c = lambda mm: np.mean((np.sign(hy[i][mm] - hy[j][mm]) * np.sign(hq[i][mm] - hq[j][mm])) > 0)
        top = hy >= np.quantile(hy, .8); sel = hq >= np.quantile(hq, .8); out.append((c(near), c(big), (top & sel).sum() / sel.sum()))
    out = np.array(out); print(f"{k:12s} pair {np.median(out[:,0]):.2f} big-contrast pair {np.median(out[:,1]):.2f} hit20 {np.median(out[:,2]):.2f} (wells>0.20: {(out[:,2]>.2).sum()})", out[:, 2].round(2))

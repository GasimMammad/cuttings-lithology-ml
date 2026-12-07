"""What 0.32 means for a user: pair ranking, top-20% hit rate, from saved held-out predictions (EA, exploratory). Reads only."""
import sys, os, json
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"))
import numpy as np, pandas as pd
from importlib import import_module
from scipy.stats import spearmanr
M = import_module("52_v7_photo_to_xrf")
p = pd.read_csv(os.path.expanduser("~/sinkite_ml_work_v2/v7/step1_predictions.csv")); p = p[p.in_S].copy()
print(len(p), list(p.columns))
rows = []; rng = np.random.default_rng(0)
for w, g in p.groupby("well"):
    g = g.sort_values("depth_m"); d = g.depth_m.values; y = g.T1.values; q = g.pred_RD.values
    hy, hq = M.highpass(d, y), M.highpass(d, q); ok = np.isfinite(hy) & np.isfinite(hq); d, y, q, hy, hq = d[ok], y[ok], q[ok], hy[ok], hq[ok]; n = len(d)
    i, j = np.triu_indices(n, 1); near = np.abs(d[i] - d[j]) <= 50
    def conc(a, b, m): 
        s = np.sign(a[i][m] - a[j][m]) * np.sign(b[i][m] - b[j][m]); s = s[s != 0]; return (s > 0).mean()
    top = hy >= np.quantile(hy, .8); sel = hq >= np.quantile(hq, .8); hit = (top & sel).sum() / sel.sum()
    # real contrast pairs: measured difference above the well median absolute pair difference
    big = near & (np.abs(hy[i] - hy[j]) >= np.quantile(np.abs(hy[i] - hy[j])[near], .8))
    # top 10 picks
    k = max(5, int(round(n * .1))); t10 = np.argsort(-hq)[:k]; h10 = (hy[t10] >= np.quantile(hy, .8)).mean()
    null = np.mean([(top & np.roll(sel, s)).sum() / sel.sum() for s in range(8, n - 8)])
    # trivially raw top
    tr = y >= np.quantile(y, .8); sr = q >= np.quantile(q, .8)
    above = (hy[sel] > 0).mean()
    rows.append(dict(well=w, n=n, rho=spearmanr(hy, hq)[0], pair_hp=conc(hy, hq, near), pair_hp_all=conc(hy, hq, np.ones(len(i), bool)), pair_raw_near=conc(y, q, near), pair_big=conc(hy, hq, big), hit20=hit, hit20_null=null, hit10in20=h10, sel_above_median=above, hit20_raw=(tr & sr).sum() / sr.sum()))
T = pd.DataFrame(rows).set_index("well"); print(T.round(2).to_string()); print(T.median().round(3).to_string()); print("pos hit20>.2:", (T.hit20 > .2).sum())
rng = np.random.default_rng(1); 
for c in ("pair_hp", "pair_raw_near", "pair_big", "hit20", "sel_above_median"): 
    b = [np.median(rng.choice(T[c].values, len(T))) for _ in range(5000)]; print(c, np.round(np.percentile(b, [2.5, 97.5]), 2), "min/max", T[c].min().round(2), T[c].max().round(2))
# mean of picks required: fraction of true top 20 captured when the photo picks the top 20 / 40 %
cap = []
for w, g in p.groupby("well"):
    g = g.sort_values("depth_m"); hy, hq = M.highpass(g.depth_m.values, g.T1.values), M.highpass(g.depth_m.values, g.pred_RD.values); ok = np.isfinite(hy) & np.isfinite(hq); hy, hq = hy[ok], hq[ok]
    cap.append([((hy >= np.quantile(hy, .8)) & (hq >= np.quantile(hq, 1 - f))).sum() / (hy >= np.quantile(hy, .8)).sum() for f in (.1, .2, .3, .4, .5)])
print("capture of true top 20% by photo top 10/20/30/40/50%:", np.round(np.median(cap, 0), 2))
T.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "e_user_numbers.csv"))

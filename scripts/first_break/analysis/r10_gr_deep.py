"""Review item 5: Si/Al vs gamma ray below base Cretaceous with the SAME definition as r8 part D
(gamma ray averaged over (previous bag, bag]; +/-50 m high-pass split at casing shoes; Spearman per well).
Set: pre-Tertiary set P bags below base Cretaceous (63.BCU), shoe and liner shoes masked as in v8. Read only."""
import os, sys, json
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
R8 = __import__("r8_common_splits"); M, E, K = R8.M, R8.E, R8.K
base, emb, wells, d, s1, S, L = E.load()
shoe, cored, nshoe = E.masks(base, wells, d)
prev = np.full(len(d), np.nan)
for w in np.unique(wells):
    ix = np.flatnonzero(wells == w); o = ix[np.argsort(d[ix])]; prev[o[1:]] = d[o[:-1]]
grm, _ = K.gr_interval_mean(wells, prev, d)
ls = L["SI"] - L["AL"]
rows, nb = {}, {}
for w, bcu in E.BCU.items():
    m = (wells == w) & (d > bcu) & ~shoe & np.isfinite(grm) & np.isfinite(ls)
    if m.sum() < M.MIN_STRETCH: continue
    g = nshoe[m]; rows[w] = M.rho(M.highpass(d[m], ls[m], groups=g), M.highpass(d[m], grm[m], groups=g)); nb[w] = int(m.sum())
s = pd.Series(rows); mg = R8.merged(s)
out = {"per well": s.round(3).to_dict(), "bags": nb, "median": round(float(s.median()), 3), "n_neg": int((s < 0).sum()), "n": len(s),
       "p_less": float(wilcoxon(s, alternative="less").pvalue), "locations median": round(float(mg.median()), 3), "loc n_neg": int((mg < 0).sum()), "loc n": len(mg)}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "r10_gr_deep.json"), "w"), indent=1); print(out)

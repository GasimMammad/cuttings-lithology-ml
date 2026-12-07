"""v12 plan, R1 item 9: null SD of the shoe-split circular-shift null on the six old
eligible D wells (v8 JT labels, photo R-D twins-out preds not needed: the null SD
depends on n and autocorrelation; we use measured Si/Al (T1_J) and the stored
pre-Tertiary prediction column as two predictors). Exploratory planning numbers."""
import os, sys, json
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"))
os.chdir(os.path.expanduser("~/Projects/cuttings-lithology-ml-v2"))
from importlib import import_module
import numpy as np, pandas as pd
from scipy.stats import norm
M = import_module("52_v7_photo_to_xrf"); JT = import_module("67_v8_jt_score")

def circ_null_g(hp_p, hp_y, d, groups):
    sid = M.stretch_ids(d, 30.0, groups); keep = np.zeros(len(d), bool); order = {}
    for s in np.unique(sid):
        ix = np.flatnonzero(sid == s)
        if len(ix) >= M.MIN_STRETCH:
            keep[ix] = True; order[s] = ix[np.argsort(d[ix])]
    obs = M.rho(hp_p[keep], hp_y[keep]); null = []
    for f in np.linspace(0.02, 0.98, M.N_SHIFT):
        sh = hp_p.copy()
        for s, ix in order.items():
            L = len(ix); sh[ix] = np.roll(hp_p[ix], int(np.clip(round(f * L), 10, L - 10)))
        null.append(M.rho(sh[keep], hp_y[keep]))
    null = np.array(null); return obs, float((1 + (null >= obs).sum()) / 201), float(np.nanstd(null)), float(np.nanquantile(null, 0.95)), int(keep.sum())

wells, d, q, t, J, Lg = JT.load()
grp = q.n_shoes_above.values; Y = t.Y.values
el = pd.read_csv(JT.OUT / "jt_eligibility.csv"); el = el[el.eligible].well.tolist()
pcol = [c for c in q.columns if c not in ("well", "depth_m", "in_J", "n_shoes_above", "T1_J")]
print("pred columns available:", pcol)
rows = []
for col in ["T1_J", "pred_J"]:
    v = q[col].values.astype(float)
    for w in el:
        m = J & (wells == w) & np.isfinite(v) & np.isfinite(Y)
        hp_p = M.highpass(d[m], v[m], groups=grp[m]); hp_y = M.highpass(d[m], Y[m], groups=grp[m])
        o, p, sd, q95, nk = circ_null_g(hp_p, hp_y, d[m], grp[m])
        rows.append(dict(pred=col, well=w, n=int(m.sum()), n_kept=nk, rho=round(o, 3), p=round(p, 3), null_sd=round(sd, 3), null_q95=round(q95, 3)))
R = pd.DataFrame(rows); print(R.to_string(index=False))
sd = R.groupby("well").null_sd.median(); n = R.groupby("well").n_kept.first()
k = float(np.median(sd * np.sqrt(n)))  # SD ~ k / sqrt(n)
out = {"null_sd_median": round(float(sd.median()), 3), "null_sd_range": [round(float(sd.min()), 3), round(float(sd.max()), 3)],
       "k=sd*sqrt(n) median": round(k, 3)}
rng = np.random.default_rng(0)
for nn in (100, 150, 231, 327):
    s = k / np.sqrt(nn); crit = 1.645 * s
    for r in (0.2, 0.3):
        out[f"power one well n={nn} rho={r}"] = round(float(1 - norm.cdf((crit - r) / s)), 3)
for nA, nB in ((100, 150), (150, 200), (231, 327)):
    for r in (0.2, 0.3):
        sA, sB = k / np.sqrt(nA), k / np.sqrt(nB)
        zA = rng.normal(r / sA, 1, 20000); zB = rng.normal(r / sB, 1, 20000)
        pA = np.maximum(1 - norm.cdf(zA), 1 / 201); pB = np.maximum(1 - norm.cdf(zB), 1 / 201)
        from scipy.stats import chi2
        fp = 1 - chi2.cdf(-2 * (np.log(pA) + np.log(pB)), 4)
        out[f"power Fisher+both>0 nA={nA} nB={nB} rho={r}"] = round(float(((fp <= 0.05) & (zA > 0) & (zB > 0)).mean()), 3)
        out[f"power replicated (both p<=.05) nA={nA} nB={nB} rho={r}"] = round(float(((pA <= 0.05) & (pB <= 0.05)).mean()), 3)
print(json.dumps(out, indent=1))
json.dump({"per_well": rows, **out}, open(os.path.expanduser("~/sinkite_ml_work_v2/v12/prep/power_old_D.json"), "w"), indent=1)

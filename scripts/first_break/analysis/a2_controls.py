"""Exploratory controls for the First Break paper (run 1 Dec 2026, after all v7-v10 results were known).
Uses the functions of the project's script 52 unchanged; reads saved features; writes a2_controls.json here only.
1 reproduce the main result; 2 random 10-fold split of bags; 3 two areas held out in turn; 4 no within-well scaling;
5 depth only, unfiltered; 6 test-well scaling taken from its upper half only, scored on the lower half."""
import sys, json, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"))
import numpy as np, pandas as pd
from importlib import import_module
from sklearn.linear_model import LinearRegression
M = import_module("52_v7_photo_to_xrf")
base, emb = M.EV.load_tables(); wells = base.well.values; d = base.depth_m.values.astype(float)
x = M.xrf_table(base); L = {}
for e in ("SI", "AL"):
    v = np.log10(x[e].values.astype(float)); v[~(x[e].values > 0)] = np.nan; L[e] = v
tert = d < np.array([M.XS.TOP_SHETLAND[w] for w in wells]); S = tert & ~M.CM.shoe_mask(base) & np.isfinite(L["SI"]) & np.isfinite(L["AL"])
y = M.zwell(L["SI"] - L["AL"], wells, S); rgb = emb["rgb"].astype(float); X = M.zwell_mat(rgb, wells, S)
out = {"n": int(S.sum())}
def unf(p): 
    return pd.Series({w: M.rho(p[S & (wells == w)], y[S & (wells == w)]) for w in np.unique(wells[S])})
def rec(tag, p):
    out[tag] = {"filtered": M.summarise(M.per_well_hp(p, y, wells, d, S)), "unfiltered_median": float(unf(p).median())}
    r = out[tag]; print(tag, round(r["filtered"]["median_rho"], 3), r["filtered"]["n_pos"], round(r["filtered"]["wilcoxon_p"], 4), "unf", round(r["unfiltered_median"], 3), flush=True)
p0, _ = M.cv_predict(X, y, wells, d, S, "RD", lambda w: w); rec("lowo", p0)
for seed in range(3):
    f = np.random.default_rng(seed).integers(0, 10, len(y)); p = np.full(len(y), np.nan)
    for k in range(10):
        tr, te = S & (f != k), S & (f == k); p[te] = M.fit_rd(X[tr], y[tr]).predict(X[te])
    rec(f"random10_seed{seed}", p)
p, _ = M.cv_predict(X, y, wells, d, S, "RD", lambda w: w[:2]); rec("two_areas", p)
p, _ = M.cv_predict(rgb, y, wells, d, S, "RD", lambda w: w); rec("no_within_well_scaling", p)
for deg in (1, 3):
    z = M.zwell(d, wells, S); D = np.column_stack([z ** k for k in range(1, deg + 1)]); p = np.full(len(y), np.nan)
    for w in np.unique(wells[S]):
        tr, te = S & (wells != w), S & (wells == w); p[te] = LinearRegression().fit(D[tr], y[tr]).predict(D[te])
    rec(f"depth_only_deg{deg}", p)
for tag in ("full", "upper_half"):
    s = {}
    for w in np.unique(wells[S]):
        te = S & (wells == w); md = np.median(d[te]); up, lo = te & (d <= md), te & (d > md); tr = S & (wells != w); ref = te if tag == "full" else up
        sd = rgb[ref].std(0); sd[sd < 1e-9] = 1; P = M.fit_rd(X[tr], y[tr]).predict((rgb[lo] - rgb[ref].mean(0)) / sd)
        s[w] = M.rho(M.highpass(d[lo], P), M.highpass(d[lo], y[lo]))
    out["lower_half_scaled_by_" + tag] = M.summarise(pd.Series(s)); print("lower half, scale from", tag, out["lower_half_scaled_by_" + tag])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "a2_controls.json"), "w"), indent=1)

"""Review item 1 (6 Dec 2026): parent/sidetrack grouping.

34/8-3 and its sidetrack 34/8-3 A share Tertiary bag depths, so in the
leave-one-WELLBORE-out (LOWO) runs of v7/v8 each was scored with the other in
training. Here the same pipelines are rerun with the two held out together
(leave-one-LOCATION-out, 10 folds), everything else unchanged (same S set,
per-well z, StandardScaler->PCA32->Ridge fit on training folds only,
+/-50 m high-pass, Spearman per wellbore, circular-shift null).

Summaries: (a) over 11 wellbores, as in the main results; (b) over 10 locations,
the 34/8-3 pair entered once as the mean of its two wellbore rho.
Reads only; writes r7_grouped_holdout.json next to this script.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"))
from importlib import import_module

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

from features import FEATURE_NAMES

M = import_module("52_v7_photo_to_xrf")
EV = M.EV
XS = import_module("35_v3_xrf_shallow")
CM = import_module("42_v4_cement_mask")
E8 = import_module("63_v8_elements_when")

LOC = lambda w: "34_8-3" if w.startswith("34_8-3") else w
LOWO = lambda w: w
HERE = os.path.dirname(os.path.abspath(__file__))


def loc_series(s):
    s = s.dropna()
    g = s.groupby([LOC(w) for w in s.index]).mean()
    return g


def summ(s):
    s = s.dropna()
    out = {"n": int(len(s)), "median": round(float(s.median()), 4), "n_pos": int((s > 0).sum()),
           "wilcoxon_p": float(wilcoxon(s.values, alternative="greater").pvalue)}
    rng = np.random.default_rng(7)
    bs = np.median(rng.choice(s.values, (10000, len(s))), axis=1)
    out["boot95"] = [round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)]
    return out


def hit20(pred, y, wells, d, S):
    h = {}
    for w in np.unique(wells[S]):
        m = S & (wells == w) & np.isfinite(pred)
        o = np.argsort(d[m])
        hy, hq = M.highpass(d[m][o], y[m][o]), M.highpass(d[m][o], pred[m][o])
        ok = np.isfinite(hy) & np.isfinite(hq)
        hy, hq = hy[ok], hq[ok]
        top = hq >= np.quantile(hq, .8)
        h[w] = ((hy >= np.quantile(hy, .8)) & top).sum() / top.sum()
    return pd.Series(h)


def main():
    base, emb = EV.load_tables()
    wells = base.well.values
    d = base.depth_m.values.astype(float)
    x = M.xrf_table(base)
    tert = d < np.array([XS.TOP_SHETLAND[w] for w in wells])
    S = tert & ~CM.shoe_mask(base) & (x.SI.values > 0) & (x.AL.values > 0)
    T1 = M.zwell(np.log10(x.SI.values / x.AL.values), wells, S)
    X_RD = M.zwell_mat(emb["rgb"].astype(float), wells, S)
    E15 = base[FEATURE_NAMES].values.astype(float)
    R15 = base[["ref_" + c for c in FEATURE_NAMES]].values.astype(float)
    X_RE = M.zwell_mat(E15, wells, S, R15)
    lab = [FEATURE_NAMES.index(c) for c in ("lab_L_mean", "lab_a_mean", "lab_b_mean")]

    ref = pd.read_csv(os.path.expanduser("~/sinkite_ml_work_v2/v7/step1_predictions.csv"))
    assert (ref.well.values == wells).all() and np.allclose(ref.depth_m.values, d)

    L8 = E8.logs(E8.xrf(base))
    res, per = {}, {}
    for split, fold in (("LOWO", LOWO), ("grouped", LOC)):
        pRD, _ = M.cv_predict(X_RD, T1, wells, d, S, "RD", fold)
        if split == "LOWO":
            same = np.nanmax(np.abs(pRD[S] - ref.pred_RD.values[S]))
            res["reproduce_v7_pred_RD_max_abs_diff"] = float(same)
        pRE, _ = M.cv_predict(X_RE, T1, wells, d, S, "RE", fold)
        pMC, _ = M.cv_predict(X_RE[:, lab], T1, wells, d, S, "RE", fold)
        for nm, p in (("network", pRD), ("features15", pRE), ("mean_colour", pMC)):
            per[f"{split} {nm}"] = M.per_well_hp(p, T1, wells, d, S)
        per[f"{split} network hit20"] = hit20(pRD, T1, wells, d, S)
        # circular-shift null per wellbore
        cn = {}
        for w in np.unique(wells[S]):
            m = S & (wells == w) & np.isfinite(pRD)
            cn[w] = M.circ_null(M.highpass(d[m], pRD[m]), M.highpass(d[m], T1[m]), d[m])[1]
        res[f"{split} network circ_null_p"] = {k: round(v, 4) for k, v in cn.items()}
        res[f"{split} network n_wells_circ_p<=0.05"] = int(sum(v <= 0.05 for v in cn.values()))
        # Fe/Al, Ca/Al
        for e in ("FE", "CA"):
            T = M.zwell(L8[e] - L8["AL"], wells, S & np.isfinite(L8[e]))
            ok = S & np.isfinite(T)
            p, _ = M.cv_predict(X_RD, T, wells, d, ok, "RD", fold)
            per[f"{split} network {e}/Al"] = M.per_well_hp(p, T, wells, d, ok)
        # pixel count: best of 15 chosen and signed on the training wells only
        R = pd.DataFrame({n: M.per_well_hp(E15[:, k], T1, wells, d, S) for k, n in enumerate(FEATURE_NAMES)})
        pick = {}
        for w in R.index:
            tr = R.drop([v for v in R.index if fold(v) == fold(w)]).median()
            best = tr.abs().idxmax()
            pick[w] = np.sign(tr[best]) * R.loc[w, best]
            res.setdefault(f"{split} pixel pick", {})[w] = best
        per[f"{split} pixel count (nested pick)"] = pd.Series(pick)

    P = pd.DataFrame(per)
    P.round(4).to_csv(os.path.join(HERE, "r7_grouped_holdout_per_well.csv"))
    for c in P.columns:
        res[c] = {"wellbores": summ(P[c]), "locations": summ(loc_series(P[c]))}
    for split in ("LOWO", "grouped"):
        dd = (P[f"{split} network"] - P[f"{split} features15"]).dropna()
        res[f"{split} network>features15 paired p (11)"] = float(wilcoxon(dd, alternative="greater").pvalue)
        dl = loc_series(P[f"{split} network"]) - loc_series(P[f"{split} features15"])
        res[f"{split} network>features15 paired p (10 loc)"] = float(wilcoxon(dl, alternative="greater").pvalue)
    with open(os.path.join(HERE, "r7_grouped_holdout.json"), "w") as f:
        json.dump(res, f, indent=1, default=float)
    print(P.round(3).to_string())
    for c in P.columns:
        print(f"{c:42s} 11: {res[c]['wellbores']}\n{'':42s} 10: {res[c]['locations']}")
    for k, v in res.items():
        if not isinstance(v, dict) or "wellbores" not in v:
            print(k, v)


if __name__ == "__main__":
    main()

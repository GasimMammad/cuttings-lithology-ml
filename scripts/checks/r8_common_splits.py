"""Review items 1, 4 and 5 (6 Dec 2026). EXPLORATORY; reads only.

A  Jurassic-Triassic mud-log test: photo (R-D), colour-and-texture (R-E) and
   measured Si/Al on ONE split, 34/8-3 and 34/8-3 A held out together,
   summarised over 6 wells and over 5 locations (pair merged by its mean).
   Reproduces v9 k2b for R-D first.
B  Pre-Tertiary Si/Al (main result: 0.51, 9 of 10 wells) with the pair held out together.
C  v2 sand/clay classifier E2 (main result: AUC 0.73, 7 wells) and the relative-depth
   baseline with the pair held out together; 7 wells and 6 locations.
D  Measured Si/Al against wireline gamma ray, ONE definition for every well
   with a Tertiary curve: gamma ray averaged over the bag interval (previous
   bag depth, bag depth]; both series +/-50 m high-passed within stretches
   split at casing shoes; Spearman per well; bags of set S (Tertiary,
   shoe-masked, Si and Al > 0).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"))
os.chdir(os.path.expanduser("~/Projects/cuttings-lithology-ml-v2"))
from importlib import import_module

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, wilcoxon

import config as C
from features import FEATURE_NAMES

M = import_module("52_v7_photo_to_xrf")
T = import_module("58_v7_mudlog_tests")
E = import_module("63_v8_elements_when")
JT = import_module("67_v8_jt_score")
K = import_module("68_v9_checks")
EV = import_module("29_v2_evaluate")
TW = ["34_8-3", "34_8-3_A"]
LOC = lambda w: "34_8-3" if w.startswith("34_8-3") else w
HERE = os.path.dirname(os.path.abspath(__file__))


def merged(s):
    s = s.dropna()
    return s.groupby([LOC(w) for w in s.index]).mean()


def S5(s):
    s = s.dropna()
    r = T.summ(s)
    r.pop("per_well", None)
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}


def paired(a, b):
    dd = (a - b).dropna()
    return {"n": int(len(dd)), "n_a_higher": int((dd > 0).sum()),
            "wilcoxon_p_greater": float(wilcoxon(dd, alternative="greater").pvalue) if len(dd) >= 5 else None}


def part_a(res):
    wells, d, q, t, J, Lg = JT.load()
    base, emb, _, _, s1, S, L = E.load()
    grp = q.n_shoes_above.values
    el = pd.read_csv(JT.OUT / "jt_eligibility.csv")
    el = el[el.eligible].well.tolist()
    Y = t.Y.values
    lsial = L["SI"] - L["AL"]
    tert = d < np.array([E.XS.TOP_SHETLAND[w] for w in wells])
    P = ~tert & ~np.asarray(E.CM.shoe_mask(base)) & np.isfinite(lsial)
    okw = [w for w in np.unique(wells[P]) if (P & (wells == w)).sum() >= M.MIN_STRETCH]
    Pk = P & np.isin(wells, okw)
    TP = M.zwell(lsial, wells, P)
    XD = M.zwell_mat(emb["rgb"].astype(float), wells, P)
    XE = M.zwell_mat(base[FEATURE_NAMES].values.astype(float), wells, P,
                     base[["ref_" + c for c in FEATURE_NAMES]].values.astype(float))
    pw = lambda pred: JT.per_well(pred, Y, wells, d, J, grp, el)
    out = {"eligible wells": el}
    rows = {}
    for nm, X, kind in (("photo R-D", XD, "RD"), ("colour+texture R-E", XE, "RE")):
        for split, fold in (("LOWO", lambda w: w), ("twins out", LOC)):
            p, _ = M.cv_predict(X, TP, wells, d, Pk, kind, fold)
            rows[f"{nm} | {split}"] = pw(p)
    rows["measured Si/Al"] = pw(q.T1_J.values)
    R = pd.DataFrame(rows)
    out["per well"] = R.round(4).to_dict()
    for c in R:
        out[c] = {"6 wells": S5(R[c]), "5 locations": S5(merged(R[c]))}
    out["check: reproduces v8 R-E context (0.469)"] = round(float(R["colour+texture R-E | LOWO"].median()), 4)
    out["check: reproduces v9 k2b twins out (0.497)"] = round(float(R["photo R-D | twins out"].median()), 4)
    a, b = merged(R["photo R-D | twins out"]), merged(R["colour+texture R-E | twins out"])
    out["paired photo > colour+texture, twins out, 5 locations"] = paired(a, b)
    out["paired photo > measured Si/Al, twins out, 5 locations"] = paired(a, merged(R["measured Si/Al"]))
    res["A jurassic-triassic common split"] = out

    # B: pre-Tertiary Si/Al, pair grouped
    rb = {}
    for split, fold in (("LOWO", lambda w: w), ("twins out", LOC)):
        p, _ = M.cv_predict(XD, TP, wells, d, Pk, "RD", fold)
        s = M.per_well_hp(p, TP, wells, d, Pk)
        rb[split] = {"per well": s.round(4).to_dict(), "10 wells": S5(s), "locations": S5(merged(s))}
    res["B pre-Tertiary Si/Al"] = rb


def part_c(res):
    base, emb = EV.load_tables()
    wells = base.well.values
    X, use_pca = EV.build_inputs(base, emb)["E2"]
    lab = base.label.values
    ok = np.isfinite(X).all(1)
    isl = np.isin(lab, ["sand", "clay"])
    out = {}
    for split, fold in (("LOWO", lambda w: w), ("twins out", LOC)):
        p = np.full(len(base), np.nan)
        f = np.array([fold(w) for w in wells])
        for g in np.unique(f[isl]):
            tr = (f != g) & isl & ok
            clf = EV.make_clf(use_pca).fit(X[tr], lab[tr] == "sand")
            te = (f == g) & ok
            p[te] = clf.predict_proba(X[te])[:, 1]
        auc, dep = {}, {}
        for w in np.unique(wells[isl]):
            m = isl & (wells == w) & np.isfinite(p)
            y = lab[m] == "sand"
            if y.sum() >= EV.ELIG_MIN and (~y).sum() >= EV.ELIG_MIN:
                auc[w] = EV.auc(y, p[m])
                trm = isl & (np.array([fold(v) for v in wells]) != fold(w))
                sign = np.sign(spearmanr(base.depth_m.values[trm], lab[trm] == "sand")[0]) or 1.0
                dep[w] = EV.auc(y, sign * base.depth_m.values[m])
        a, b = pd.Series(auc), pd.Series(dep)
        out[split] = {"E2 per well": a.round(3).to_dict(), "depth per well": b.round(3).to_dict(),
                      "E2 7 wells median": round(float(a.median()), 4), "E2 7 wells mean": round(float(a.mean()), 4),
                      "E2 6 locations median": round(float(merged(a).median()), 4),
                      "depth 7 wells median": round(float(b.median()), 4),
                      "E2>0.5 Wilcoxon p (7)": float(wilcoxon(a - 0.5, alternative="greater").pvalue),
                      "E2>0.5 Wilcoxon p (6 loc)": float(wilcoxon(merged(a) - 0.5, alternative="greater").pvalue),
                      "E2>depth paired (7)": paired(a, b), "E2>depth paired (6 loc)": paired(merged(a), merged(b)),
                      "sand/clay per well": {w: [int(((lab == "sand") & (wells == w) & ok).sum()),
                                                 int(((lab == "clay") & (wells == w) & ok).sum())] for w in a.index}}
    res["C sand/clay AUC"] = out


def part_d(res):
    base, emb, wells, d, s1, S, L = E.load()
    _, _, nshoe = E.masks(base, wells, d)
    prev = np.full(len(d), np.nan)
    for w in np.unique(wells):
        ix = np.flatnonzero(wells == w)
        o = ix[np.argsort(d[ix])]
        prev[o[1:]] = d[o[:-1]]
    grm, ns = K.gr_interval_mean(wells, prev, d)
    lsial = L["SI"] - L["AL"]
    rows, nb = {}, {}
    for w in np.unique(wells[S]):
        m = S & (wells == w) & np.isfinite(grm) & np.isfinite(lsial)
        if m.sum() < M.MIN_STRETCH:
            continue
        g = nshoe[m]
        rows[w] = M.rho(M.highpass(d[m], lsial[m], groups=g), M.highpass(d[m], grm[m], groups=g))
        nb[w] = int(m.sum())
    s = pd.Series(rows)
    k3six = ["24_9-3", "34_4-6", "34_4-7", "34_7-4", "34_7-9", "34_7-10"]
    res["D Si/Al vs gamma ray (Tertiary, one definition)"] = {
        "per well": s.round(3).to_dict(), "bags": nb,
        "all wells": {"n": int(len(s)), "median": round(float(s.median()), 3), "n_neg": int((s < 0).sum()),
                      "wilcoxon_p_less": float(wilcoxon(s, alternative="less").pvalue)},
        "all locations": {"n": int(len(merged(s))), "median": round(float(merged(s).median()), 3),
                          "n_neg": int((merged(s) < 0).sum())},
        "the six K3 wells": round(float(s.reindex(k3six).median()), 3),
        "without 34/7-6 sands (1220-1300, 1350-1420 m)": None}
    # 34/7-6 without the two sand intervals (bags inside 1225-1300 m and 1360-1420 m removed)
    w = "34_7-6"
    m = S & (wells == w) & np.isfinite(grm) & np.isfinite(lsial)
    sand = ((d >= 1225) & (d <= 1300)) | ((d >= 1355) & (d <= 1420))
    m2 = m & ~sand
    g = nshoe[m2]
    res["D Si/Al vs gamma ray (Tertiary, one definition)"]["without 34/7-6 sands (1220-1300, 1350-1420 m)"] = {
        "n": int(m2.sum()), "rho": round(M.rho(M.highpass(d[m2], lsial[m2], groups=g), M.highpass(d[m2], grm[m2], groups=g)), 3)}


def main():
    res = {}
    part_a(res)
    part_c(res)
    part_d(res)
    with open(os.path.join(HERE, "r8_common_splits.json"), "w") as f:
        json.dump(res, f, indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()

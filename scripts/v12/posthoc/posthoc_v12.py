"""v12 POST HOC (exploratory, written 7 Dec 2026 after the single blind run; changes no frozen file).
Answers four external-review questions on P1 (S4_preT vs JA sand fraction Y, set D):
 1. how far the observed rho lies from the 200-shift null (null mean, SD, max, z) and a 2000-shift resolution check;
 2. a circular-shift null for the partial rho given measured Si/Al (S4 shifted; Y and Si/Al fixed);
 3. the Si/Al reliability below which classical measurement error alone could explain the photograph signal;
 4. moving-block bootstrap interval for rho, and the result in sand-fraction units (top vs bottom fifth).
Run from ~/Projects/cuttings-lithology-ml-v2 with .venv/bin/python."""
import sys, os, json, importlib.util
from pathlib import Path
sys.dont_write_bytecode = True
os.chdir(os.path.expanduser("~/Projects/cuttings-lithology-ml-v2"))
spec = importlib.util.spec_from_file_location("s12", os.path.expanduser("~/sinkite_ml_work_v2/v12/score_v12.py"))
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
import numpy as np, pandas as pd
M = S.M; V12 = S.V12

f = pd.read_csv(V12 / "labels/v12_bags.csv"); P = pd.read_csv(S.PRED)
assert (P.well.values == f.well.values).all()
ja = f[["well", "depth_m"]].merge(pd.read_csv(V12 / "labels/v12_bag_labels_JA.csv"), on=["well", "depth_m"], how="left"); assert len(ja) == len(f)
b13 = pd.read_csv(S.BAGS13, usecols=["well", "depth_m", "new_well", "xrf_SI", "xrf_AL"]); b13 = b13[b13.new_well]
j = f[["well", "depth_m"]].assign(depth_m=lambda x: x.depth_m.round(2)).merge(b13.assign(depth_m=b13.depth_m.round(2)), on=["well", "depth_m"], how="left"); assert len(j) == len(f)
sial = np.log10(j.xrf_SI.values) - np.log10(j.xrf_AL.values)
Y, S4 = ja.Y.values, P.S4_preT.values
d, wells, grp = f.depth_m.values, f.well.values, f.n_shoes_above.values
E = pd.read_csv(V12 / "labels/v12_eligibility.csv"); el = E[(E.set == "D") & E.eligible_final].well.tolist()
rng = np.random.default_rng(20261207)


def kept_order(dd, g):
    sid = M.stretch_ids(dd, 30.0, g); keep = np.zeros(len(dd), bool); order = {}
    for s in np.unique(sid):
        ix = np.flatnonzero(sid == s)
        if len(ix) >= M.MIN_STRETCH:
            keep[ix] = True; order[s] = ix[np.argsort(dd[ix])]
    return keep, order


def shifted(x, order, fr):
    sh = x.copy()
    for ix in order.values():
        L = len(ix); sh[ix] = np.roll(x[ix], int(np.clip(round(fr * L), 10, L - 10)))
    return sh


out = {"note": "EXPLORATORY post hoc analysis after the single blind run; not part of the frozen v12 plan."}
for w in el:
    m = f.D.values & (wells == w); o = np.argsort(d[m], kind="stable")
    dd, s4, y, si, g = d[m][o], S4[m][o], Y[m][o], sial[m][o], grp[m][o]
    ok = np.isfinite(s4) & np.isfinite(y); dd, s4, y, si, g = dd[ok], s4[ok], y[ok], si[ok], g[ok]
    hs, hy = M.highpass(dd, s4, groups=g), M.highpass(dd, y, groups=g)
    oks = np.isfinite(si); hsi = np.full(len(dd), np.nan); hsi[oks] = M.highpass(dd[oks], si[oks], groups=g[oks])
    keep, order = kept_order(dd, g)
    r = {}
    # 1. null distribution, 200 (frozen grid) and 2000 fractions
    obs = M.rho(hs[keep], hy[keep]); r["rho_kept"] = obs
    for ns in (200, 2000):
        nl = np.array([M.rho(shifted(hs, order, fr)[keep], hy[keep]) for fr in np.linspace(0.02, 0.98, ns)])
        r[f"null_{ns}"] = dict(mean=float(nl.mean()), sd=float(nl.std(ddof=1)), max=float(nl.max()), q99=float(np.quantile(nl, 0.99)),
                               n_ge_obs=int((nl >= obs).sum()), p=float((1 + (nl >= obs).sum()) / (1 + ns)), z=float((obs - nl.mean()) / nl.std(ddof=1)))
    # 2. partial rho given Si/Al, with a circular null (shift S4 only), on kept bags with finite Si/Al
    kk = keep & np.isfinite(hsi)
    pobs = S.partial_rank(hs[kk], hy[kk], hsi[kk])
    pn = np.array([S.partial_rank(shifted(hs, order, fr)[kk], hy[kk], hsi[kk]) for fr in np.linspace(0.02, 0.98, 2000)])
    r["partial_kept"] = dict(n=int(kk.sum()), partial=pobs, null_mean=float(np.nanmean(pn)), null_sd=float(np.nanstd(pn, ddof=1)), null_max=float(np.nanmax(pn)),
                             n_ge_frozen_value_all_bags=None,
                             p_2000=float((1 + (pn >= pobs).sum()) / 2001), z=float((pobs - np.nanmean(pn)) / np.nanstd(pn, ddof=1)))
    # 3. reliability tipping point (classical error in Si/Al only), same bags as the reported partial (all D bags, high-passed)
    a = np.isfinite(hsi)
    rSY, rSX, rYX = M.rho(hs[a], hy[a]), M.rho(hs[a], hsi[a]), M.rho(hy[a], hsi[a])
    r["partial_kept"]["n_null_ge_reported_partial_all_bags"] = int((pn >= S.partial_rank(hs[np.isfinite(hsi)], hy[np.isfinite(hsi)], hsi[np.isfinite(hsi)])).sum())
    r["tipping"] = dict(rho_S4_Y=rSY, rho_S4_SiAl=rSX, rho_Y_SiAl=rYX, reliability_at_which_partial_is_zero=float(rSX * rYX / rSY),
                        partial_check=S.partial_rank(hs[a], hy[a], hsi[a]))
    # 4. moving-block bootstrap (blocks of 10 bags inside each kept stretch), 2000 reps
    bl = 10; bs = []
    for _ in range(2000):
        idx = []
        for ix in order.values():
            L = len(ix); nb = int(np.ceil(L / bl)); st = rng.integers(0, L - bl + 1, nb)
            idx.extend(np.concatenate([ix[s:s + bl] for s in st])[:L])
        idx = np.array(idx); bs.append(M.rho(hs[idx], hy[idx]))
    r["block_bootstrap_rho_95"] = [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]
    # 5. sand-fraction units: top and bottom fifth by local (high-passed) score and by raw score, all D bags
    def fifths(score):
        q = np.quantile(score, [0.2, 0.8]); top, bot = score >= q[1], score <= q[0]
        return dict(n_fifth=int(top.sum()), mean_sand_top=float(y[top].mean()), mean_sand_bottom=float(y[bot].mean()), mean_sand_all=float(y.mean()),
                    share_ge50_top=float((y[top] >= 0.5).mean()), share_ge50_bottom=float((y[bot] >= 0.5).mean()), share_ge50_all=float((y >= 0.5).mean()))
    r["fifths_local_score"] = fifths(hs); r["fifths_raw_score"] = fifths(s4)
    r["fifths_raw_SiAl"] = fifths(np.where(np.isfinite(si), si, np.nanmedian(si)))
    out[w] = r

json.dump(out, open(V12 / "posthoc/posthoc_v12.json", "w"), indent=1, default=float)
print(json.dumps(out, indent=1, default=float))

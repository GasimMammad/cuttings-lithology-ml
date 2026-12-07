"""v11 blind test of frozen cuttings-photo models in 34/8-1 and 34/8-4 S (plan: V11_PLAN.md).
Modes (run from ~/Projects/cuttings-lithology-ml-v2 with its venv):
  --replay      gate (b): rebuild the v7 LOWO primary for the 11 old wells and compare per-well rho and circular p to step1_results.json
  --candidates  sand-audit candidates in the new wells from wireline GR and bag depths only (no XRF read)
  --blind       the single scoring run; refuses to run unless PLAN_HASH.txt matches the files and no previous blind output exists
All model code is imported from the repository (scripts 52, 63, 03, 35); nothing is refitted on the new wells."""
import sys, os, json, hashlib, re, traceback, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"))
import numpy as np, pandas as pd, lasio
from importlib import import_module
from scipy.stats import chi2, spearmanr, theilslopes
import config as C
from features import FEATURE_NAMES

M = import_module("52_v7_photo_to_xrf"); EV = import_module("29_v2_evaluate"); XS = import_module("35_v3_xrf_shallow")
CM = import_module("42_v4_cement_mask"); L3 = import_module("03_make_labels")
V11 = Path.home() / "sinkite_ml_work_v2/v11"; FEAT = V11 / "features"; OUTD = V11 / "results"
NEW = ["34_8-1", "34_8-4_S"]
TOPSH = {"34_8-1": 2006.0, "34_8-4_S": 2030.0}
SHOES = {"34_8-1": [437.0, 903.0, 1754.0, 2379.0], "34_8-4_S": [417.0, 1146.0, 2161.0, 3662.0]}
XRF = {w: Path(f"/Volumes/T9/DISKOS_Data/161537853/{w}/DRILLING/{w}_CUTTINGS_XRF_1.LAS") for w in NEW}
ANALYSIS = {w: next(Path(f"/Volumes/T9/DISKOS_Data/161537853/{w}/DRILLING").glob(f"{w}_CUTTINGS_ANALYSIS_*_ENCL_1.CSV")) for w in NEW}
EL = ["SI", "AL", "FE", "CA", "BA", "CL", "S"]
PRIOR = {"a": -0.108, "b": 15.93, "band": 0.19, "mad_range": (0.020, 0.049)}
HASHED = ["V11_PLAN.md", "score_v11.py", "extract_v11.py", "label_zones.json", "features/meta.csv", "features/resnet50_rgb.npy", "features/eng_tiles.csv", "/Users/gasimmammadov/Projects/cuttings-lithology-ml-v2/results/v3/sodir_casing_table.csv"]
NEEDED = ["SI", "AL", "FE", "CA", "BA", "CL"]


def sha(p):
    return hashlib.sha256(open(p if str(p).startswith("/") else V11 / p, "rb").read()).hexdigest()


def ahash(a):
    return hashlib.sha256(np.ascontiguousarray(np.nan_to_num(np.asarray(a, float))).tobytes()).hexdigest()


# ------------------------------------------------------------------ old wells (exactly the v7 sets)
def old_tables():
    base, emb = EV.load_tables()
    wells, d = base.well.values, base.depth_m.values.astype(float)
    x = M.xrf_table(base)
    L = {e: np.log10(x[e].values.astype(float) + (0 if e in ("SI", "AL", "BA", "CA") else 1.0)) for e in M.ELEM}
    for e in ("SI", "AL", "BA", "CA"):
        L[e][~(x[e].values > 0)] = np.nan
    V8 = import_module("63_v8_elements_when"); L8 = V8.logs(V8.xrf(base))
    tert = d < np.array([XS.TOP_SHETLAND[w] for w in wells]); shoe = CM.shoe_mask(base)
    has = np.isfinite(L["SI"]) & np.isfinite(L["AL"])
    S, P = tert & ~shoe & has, ~tert & ~shoe & has
    E15 = base[FEATURE_NAMES].values.astype(float); R15 = base[["ref_" + c for c in FEATURE_NAMES]].values.astype(float)
    return dict(base=base, wells=wells, d=d, L=L, L8=L8, S=S, P=P, rgb=emb["rgb"].astype(float), E15=E15, R15=R15)


# ------------------------------------------------------------------ new wells (photos only until join_xrf)
def new_tables():
    meta = pd.read_csv(FEAT / "meta.csv"); rgb = np.load(FEAT / "resnet50_rgb.npy").astype(float)
    t = pd.read_csv(FEAT / "eng_tiles.csv")
    eng = t.groupby(["well", "depth_m"], as_index=False)[FEATURE_NAMES].median()
    ref = t[t.tile == "r1c1"].groupby(["well", "depth_m"], as_index=False)[FEATURE_NAMES].first().rename(columns={c: "ref_" + c for c in FEATURE_NAMES})
    b = meta.merge(eng, on=["well", "depth_m"], how="left").merge(ref, on=["well", "depth_m"], how="left")
    assert len(b) == len(rgb) == len(meta) and b[FEATURE_NAMES].notna().all().all(), "features incomplete"
    wells, d = b.well.values, b.depth_m.values.astype(float)
    tert = d < np.array([TOPSH[w] for w in wells])
    shoe = np.zeros(len(b), bool); found = {}
    for w in NEW:
        sel = wells == w; found[w] = []
        for s in SHOES[w]:
            hit = sel & (d >= s) & (d <= s + 15.0); shoe |= hit
            if hit.any(): found[w].append(s)
            if s + 15 >= d[sel].min() and s <= d[sel].max(): assert hit.any(), f"gate (c): shoe {s} of {w} masks no bag"
        assert found[w], f"gate (c): no shoe masks any bag in {w}"
    return dict(base=b, wells=wells, d=d, rgb=rgb, E15=b[FEATURE_NAMES].values.astype(float), R15=b[["ref_" + c for c in FEATURE_NAMES]].values.astype(float),
                tert=tert, shoe=shoe, sel=tert & ~shoe, pre=~tert & ~shoe, shoes_in_range=found)


def join_xrf(N):
    """Called only in --blind mode."""
    L, L8 = {}, {}
    for w in NEW:
        t = lasio.read(str(XRF[w]), engine="normal").df(); t.index = np.round(t.index.values.astype(float), 2); t = t[~t.index.duplicated()]
        m = N["wells"] == w
        for e in set(M.ELEM) | set(EL):
            if e not in t.columns: continue
            L.setdefault(e, np.full(len(N["d"]), np.nan))[m] = t[e].reindex(np.round(N["d"][m], 2)).values
    missing = [e for e in set(M.ELEM) | set(EL) if e not in L]
    for e in set(M.ELEM) | set(EL): L.setdefault(e, np.full(len(N["d"]), np.nan))
    L["_missing"] = missing
    raw = L
    Lg = {e: np.log10(raw[e].astype(float) + (0 if e in ("SI", "AL", "BA", "CA", "FE") else 1.0)) for e in raw if not e.startswith("_")}
    for e in ("SI", "AL", "BA", "CA", "FE"):
        Lg[e][~(raw[e] > 0)] = np.nan
    return Lg, raw


# ------------------------------------------------------------------ scoring helpers
def well_score(pred, y, d, m):
    """rho_kept and circular p (circ_null), per_well_hp rho, unfiltered rho; m = rows of one well to score."""
    o = np.argsort(d[m]); dd, pp, yy = d[m][o], pred[m][o], y[m][o]
    ok = np.isfinite(pp) & np.isfinite(yy); dd, pp, yy = dd[ok], pp[ok], yy[ok]
    if len(dd) < M.MIN_STRETCH:
        return dict(n=int(len(dd)), testable=False)
    hp_p, hp_y = M.highpass(dd, pp), M.highpass(dd, yy)
    r, p = M.circ_null(hp_p, hp_y, dd)
    return dict(n=int(len(dd)), testable=bool(np.isfinite(r)), rho_kept=r, circ_p=p, rho_hp=M.rho(hp_p, hp_y), rho_unfiltered=M.rho(pp, yy))


def fisher(ps):
    ps = [p for p in ps if np.isfinite(p)]
    return float(chi2.sf(-2 * np.log(ps).sum(), 2 * len(ps))) if ps else np.nan


def rule(scores):
    t = {w: s for w, s in scores.items() if s.get("testable")}
    if len(t) == 2:
        f = fisher([s["circ_p"] for s in t.values()]); ok = f <= 0.05 and all(s["rho_kept"] > 0 for s in t.values())
        return dict(fisher_p=f, verdict="PASS" if ok else "FAIL", replicated_each=all(s["circ_p"] <= 0.05 for s in t.values()), wells_tested=list(t))
    if len(t) == 1:
        s = list(t.values())[0]; return dict(fisher_p=s["circ_p"], verdict="PASS (one-well test)" if (s["circ_p"] <= 0.05 and s["rho_kept"] > 0) else "FAIL (one-well test)", wells_tested=list(t))
    return dict(verdict="NOT TESTABLE")


def holm(p):
    k = sorted(p, key=p.get); out, run = {}, 0.0
    for i, key in enumerate(k):
        run = max(run, min(1.0, (len(k) - i) * p[key])); out[key] = run
    return out


def fit_predict(Xo, yo, so, Xn, kind="RD"):
    ok = so & np.isfinite(yo) & np.isfinite(Xo).all(1)
    mdl = M.fit_rd(Xo[ok], yo[ok]) if kind == "RD" else M.fit_re(Xo[ok], yo[ok])
    out = np.full(len(Xn), np.nan); g = np.isfinite(Xn).all(1); out[g] = mdl.predict(Xn[g]); return out, int(ok.sum())


def _js(o):
    return float(o) if isinstance(o, (np.floating, np.integer)) else (bool(o) if isinstance(o, np.bool_) else str(o))


def save(res):
    OUTD.mkdir(exist_ok=True); tmp = OUTD / "blind_results.json.tmp"
    json.dump(res, open(tmp, "w"), indent=1, default=_js); os.replace(tmp, OUTD / "blind_results.json")


def precheck():
    """Headers, depth units, depth count and matched Tertiary sel depths only (no element values)."""
    N = new_tables(); out = {}
    for w in NEW:
        las = lasio.read(str(XRF[w]), engine="normal", ignore_data=True); mn = [c.mnemonic for c in las.curves]
        dl = lasio.read(str(XRF[w]), engine="normal").index  # depth index only
        dset = set(np.round(np.asarray(dl, float), 2)); m = N["sel"] & (N["wells"] == w)
        n = int(sum(round(x, 2) in dset for x in N["d"][m]))
        out[w] = dict(mnemonics_needed_present={e: e in mn for e in NEEDED}, depth_unit=str(las.curves[0].unit), n_depths=len(dset), matched_tertiary_sel=n)
        assert all(out[w]["mnemonics_needed_present"].values()) and n >= 30, out[w]
    print(json.dumps(out, indent=1)); json.dump(out, open(V11 / "precheck.json", "w"), indent=1)


def freeze():
    O = old_tables(); wo, So, Po = O["wells"], O["S"], O["P"]
    Xo = M.zwell_mat(O["rgb"], wo, So); T1o = M.zwell(O["L"]["SI"] - O["L"]["AL"], wo, So)
    XoP = M.zwell_mat(O["rgb"], wo, Po); okw = [w for w in np.unique(wo[Po]) if (Po & (wo == w)).sum() >= M.MIN_STRETCH]; Pk = Po & np.isin(wo, okw)
    TPo = M.zwell(O["L"]["SI"] - O["L"]["AL"], wo, Po)
    import subprocess
    pf = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True).stdout
    h = {f: sha(f) for f in HASHED}; h.update(fit_S=ahash(np.c_[Xo[So], T1o[So]]), fit_P=ahash(np.c_[XoP[Pk], TPo[Pk]]), n_fit_S=int(So.sum()), n_fit_P=int(Pk.sum()),
                                               pip_freeze=hashlib.sha256(pf.encode()).hexdigest(), frozen_at=time.strftime("%Y-%m-%d %H:%M:%S"))
    open(V11 / "pip_freeze.txt", "w").write(pf); json.dump(h, open(V11 / "PLAN_HASH.txt", "w"), indent=1); print(json.dumps(h, indent=1))


# ------------------------------------------------------------------ modes
def replay():
    O = old_tables(); w, d, S = O["wells"], O["d"], O["S"]
    T1 = M.zwell(O["L"]["SI"] - O["L"]["AL"], w, S); X = M.zwell_mat(O["rgb"], w, S)
    p, _ = M.cv_predict(X, T1, w, d, S, "RD", lambda x: x)
    ref = json.load(open(C.WORK_DIR / "v7/step1_results.json")); ok, rows = True, []
    for ww in np.unique(w[S]):
        m = S & (w == ww) & np.isfinite(p); hp_p, hp_y = M.highpass(d[m], p[m]), M.highpass(d[m], T1[m]); r, pc = M.circ_null(hp_p, hp_y, d[m])
        a, b = ref["primary"]["per_well"][ww], ref["circular_null"]["per_well"][ww]
        good = abs(M.rho(hp_p, hp_y) - a) < 5e-4 and abs(r - b["rho_kept"]) < 5e-4 and abs(pc - b["p"]) < 5e-4; ok &= good
        rows.append(f"{ww}: rho {M.rho(hp_p, hp_y):.4f} (stored {a:.4f}), kept {r:.4f} ({b['rho_kept']:.4f}), circ p {pc:.4f} ({b['p']:.4f}) {'OK' if good else 'MISMATCH'}")
    msg = "\n".join(rows) + f"\nGATE (b) {'PASSED' if ok else 'FAILED'}"; print(msg); OUTD.mkdir(exist_ok=True); open(OUTD / "gate_b_replay.txt", "w").write(msg)


def bags(w, photo_depths):
    t = pd.read_csv(ANALYSIS[w], skiprows=1, usecols=["MD (m)"])          # depth column only
    dd = np.array(sorted(set(np.round(photo_depths, 2)) | set(np.round(pd.to_numeric(t["MD (m)"], errors="coerce").dropna().values, 2))))
    b = pd.DataFrame({"d": dd[1:], "a": dd[:-1]}); return b[b.d - b.a <= 12].reset_index(drop=True)


def audit_geometry(N):
    """Sand-audit rule (SAND_AUDIT_RULE.md) on the new wells' GR zones; returns per sand the inside and flank bag depths. No XRF."""
    Z = json.load(open(V11 / "label_zones.json")); AU = import_module("pandas")  # noqa
    out = []
    for w in NEW:
        zones = [z for z in Z[w]["zones"] if z["range"][1] <= TOPSH[w]]
        if not zones: out.append(dict(well=w, note="no Tertiary label zone")); continue
        gr = L3.load_gr(Path(Z[w]["gr_source"])); D = gr.index.values.astype(float); G = gr.values.astype(float)
        k = max(3, int(round(3 / np.median(np.diff(D)))) | 1); Gs = pd.Series(G).rolling(k, center=True, min_periods=1).median().values
        V, Zi = np.full(len(D), np.nan), np.full(len(D), -1)
        for zi, z in enumerate(zones):
            cl, sh, _ = L3.anchored_endmembers(gr, z); m = (D >= z["range"][0]) & (D <= z["range"][1]); V[m] = (Gs[m] - cl) / (sh - cl); Zi[m] = zi
        b = bags(w, N["d"][N["wells"] == w])
        b["v"] = [np.nanmean(V[(D > a) & (D <= dd)]) if np.isfinite(V[(D > a) & (D <= dd)]).sum() > 3 else np.nan for a, dd in zip(b.a, b.d)]
        runs, s = [], None
        for i in range(len(D) + 1):
            on = i < len(D) and np.isfinite(V[i]) and V[i] < 0.30 and (s is None or Zi[i] == Zi[s])
            if on and s is None: s = i
            if not on and s is not None: runs.append([D[s], D[i - 1], Zi[s]]); s = None
        mg = []
        for t0, u, z in runs:
            if mg and z == mg[-1][2] and t0 - mg[-1][1] <= 2: mg[-1][1] = u
            else: mg.append([t0, u, z])
        sm = [q for q in mg if q[1] - q[0] >= 3]
        for t0, u, z in mg:
            if u - t0 < 20: continue
            ins = (b.a >= t0 + 2) & (b.d <= u - 2)
            far = np.array([all(y < tt - 5 or x > uu + 5 for tt, uu, _ in sm) for x, y in zip(b.a, b.d)])
            fl = far & (b.v > .6).values & (((b.d >= t0 - 80) & (b.d < t0)) | ((b.a > u) & (b.a <= u + 80))).values
            out.append(dict(well=w, top=round(t0, 1), base=round(u, 1), thick=round(u - t0, 1), n_in=int(ins.sum()), n_fl=int(fl.sum()),
                            testable=bool(ins.sum() >= 3 and fl.sum() >= 3), inside=list(b.d[ins].round(2)), flank=list(b.d[fl].round(2))))
    return out


def candidates():
    N = new_tables(); A = audit_geometry(N)
    pd.DataFrame([{k: v for k, v in a.items() if k not in ("inside", "flank")} for a in A]).to_csv(V11 / "audit_candidates.csv", index=False)
    cnt = {w: dict(tertiary_scaling_bags=int((N["sel"] & (N["wells"] == w)).sum()), pre_tertiary_bags=int((N["pre"] & (N["wells"] == w)).sum()), shoes_in_range=N["shoes_in_range"][w]) for w in NEW}
    json.dump(cnt, open(V11 / "bag_counts.json", "w"), indent=1); print(json.dumps(cnt, indent=1)); print(pd.read_csv(V11 / "audit_candidates.csv").to_string())


def blind():
    h = json.load(open(V11 / "PLAN_HASH.txt"))
    bad = [f for f in HASHED if sha(f) != h[f]]
    assert not bad, f"files changed since the plan was frozen: {bad}"
    assert not (OUTD / "blind_started.json").exists() and not (OUTD / "blind_results.json").exists(), "the blind run already started once; this run would not be the first"
    O, N = old_tables(), new_tables()
    wo, do, So, Po = O["wells"], O["d"], O["S"], O["P"]; wn, dn, sel, pre = N["wells"], N["d"], N["sel"], N["pre"]
    # ---- inputs, scaled within well over photo-only sets
    Xo, Xn = M.zwell_mat(O["rgb"], wo, So), M.zwell_mat(N["rgb"], wn, sel)
    Zo, Zn = M.zwell_mat(O["E15"], wo, So, O["R15"]), M.zwell_mat(N["E15"], wn, sel, N["R15"])
    XoP, XnP = M.zwell_mat(O["rgb"], wo, Po), M.zwell_mat(N["rgb"], wn, pre)
    lab = [FEATURE_NAMES.index(c) for c in ("lab_L_mean", "lab_a_mean", "lab_b_mean")]
    T1o = M.zwell(O["L"]["SI"] - O["L"]["AL"], wo, So)
    okw = [w for w in np.unique(wo[Po]) if (Po & (wo == w)).sum() >= M.MIN_STRETCH]; Pk = Po & np.isin(wo, okw)
    TPo = M.zwell(O["L"]["SI"] - O["L"]["AL"], wo, Po)
    import subprocess
    pf = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True).stdout
    assert hashlib.sha256(pf.encode()).hexdigest() == h["pip_freeze"], "environment changed since the freeze"
    assert ahash(np.c_[Xo[So], T1o[So]]) == h["fit_S"], "fit set S changed"
    assert ahash(np.c_[XoP[Pk], TPo[Pk]]) == h["fit_P"], "fit set P changed"
    # ---- all predictions and the audit geometry BEFORE any chemistry of the new wells is read
    preds, nfit = {}, {}
    preds["M1"], nfit["S"] = fit_predict(Xo, T1o, So, Xn)
    preds["M3_mean_colour"], _ = fit_predict(Zo[:, lab], T1o, So, Zn[:, lab], "RE")
    preds["M4_colour_texture"], _ = fit_predict(Zo, T1o, So, Zn, "RE")
    preds["M2_pixel_count"] = N["E15"][:, FEATURE_NAMES.index("bright_lowsat_frac")].copy()
    for e, nm in (("FE", "S2_FeAl"), ("CA", "S3_CaAl")):
        To = M.zwell(O["L8"][e] - O["L8"]["AL"], wo, So & np.isfinite(O["L8"][e])); preds[nm], nfit[nm] = fit_predict(Xo, To, So & np.isfinite(To), Xn)
    preds["S4_preT"], nfit["P"] = fit_predict(XoP, TPo, Pk, XnP)
    audit = audit_geometry(N)
    OUTD.mkdir(exist_ok=True)
    pre_join = {"Xn": ahash(Xn), "Zn": ahash(Zn), "XnP": ahash(XnP), "preds": {k: ahash(v) for k, v in preds.items()}}
    json.dump({"time": time.strftime("%Y-%m-%d %H:%M:%S"), "pre_join": pre_join, "n_fit": nfit}, open(OUTD / "blind_started.json", "w"), indent=1)
    # ---- XRF join (first time any chemistry of the new wells is read)
    Ln, raw = join_xrf(N); score = sel & np.isfinite(Ln["SI"]) & np.isfinite(Ln["AL"])
    T1n = M.zwell(Ln["SI"] - Ln["AL"], wn, score)
    res = {"pre_join": pre_join, "n_fit": nfit, "missing_curves": raw["_missing"], "errors": {},
           "bag_counts": {w: int((score & (wn == w)).sum()) for w in NEW}, "endpoints": {}}
    pd.DataFrame({"well": wn, "depth_m": dn, "sel": sel, "score": score, "pre": pre, "T1": T1n, **preds}).to_csv(OUTD / "blind_predictions.csv", index=False)

    def endpoint(name, pred, y, sset):
        sc = {w: well_score(pred, y, dn, sset & (wn == w)) for w in NEW}; r = rule(sc); r["per_well"] = sc; res["endpoints"][name] = r; return r

    def safe(tag, fn):
        try:
            fn()
        except Exception:
            res["errors"][tag] = traceback.format_exc(); print("ERROR in", tag, res["errors"][tag])
        try:
            save(res)
        except Exception:
            res["errors"][tag + "_save"] = traceback.format_exc(); print("SAVE ERROR", tag)

    def primary():
        P1 = endpoint("P1_M1_SiAl", preds["M1"], T1n, score)
        for w, s in P1["per_well"].items():
            if s.get("testable"):
                m = score & (wn == w); o = np.argsort(dn[m]); hr = M.highpass(dn[m][o], (Ln["SI"] - Ln["AL"])[m][o]); hr = hr[np.isfinite(hr)]
                s["mad"] = float(np.median(np.abs(hr - np.median(hr))))
                pr = PRIOR["a"] + PRIOR["b"] * s["mad"]; s["prior_pred_rho"] = pr; s["prior_band"] = [pr - PRIOR["band"], pr + PRIOR["band"]]
                s["observed_rho_hp_in_band"] = bool(abs(s["rho_hp"] - pr) <= PRIOR["band"]); s["extrapolation"] = not (PRIOR["mad_range"][0] <= s["mad"] <= PRIOR["mad_range"][1])

    def secondaries():
        sec = {"S1_pixel_count_SiAl": endpoint("S1_pixel_count_SiAl", preds["M2_pixel_count"], T1n, score)}
        for e, nm in (("FE", "S2_FeAl"), ("CA", "S3_CaAl")):
            Tn = M.zwell(Ln[e] - Ln["AL"], wn, score & np.isfinite(Ln[e])); sec[nm] = endpoint(nm, preds[nm], Tn, score & np.isfinite(Tn))
        scoreP = pre & np.isfinite(Ln["SI"]) & np.isfinite(Ln["AL"]); TPn = M.zwell(Ln["SI"] - Ln["AL"], wn, scoreP)
        sec["S4_preTertiary_SiAl"] = endpoint("S4_preTertiary_SiAl", preds["S4_preT"], TPn, scoreP)
        hp = holm({k: (v["fisher_p"] if np.isfinite(v.get("fisher_p", np.nan)) else 1.0) for k, v in sec.items()})
        for k, v in sec.items():
            v["holm_p"] = hp[k]; v["verdict_holm"] = "PASS" if (hp[k] <= 0.05 and v["verdict"].startswith("PASS")) else "FAIL"

    def baselines():
        for nm in ("M3_mean_colour", "M4_colour_texture"):
            endpoint("base_" + nm, preds[nm], T1n, score)
        old = [w for w in np.unique(wo[So])]
        sgn = np.sign(np.nanmean([M.rho(M.highpass(do[So & (wo == w)], do[So & (wo == w)]), M.highpass(do[So & (wo == w)], T1o[So & (wo == w)])) for w in old]))
        endpoint("base_relative_depth_hp", sgn * dn, T1n, score)
        sgn_u = np.sign(np.nanmean([M.rho(do[So & (wo == w)], T1o[So & (wo == w)]) for w in old]))
        res["depth_only_unfiltered"] = {w: M.rho(sgn_u * dn[score & (wn == w)], T1n[score & (wn == w)]) for w in NEW}

    def descriptive():
        desc = {}
        for w in NEW:
            m = score & (wn == w)
            if m.sum() < M.MIN_STRETCH:
                continue
            o = np.argsort(dn[m]); dd = dn[m][o]
            hpp, hpy = M.highpass(dd, preds["M1"][m][o]), M.highpass(dd, T1n[m][o])
            ctrl = np.column_stack([M.highpass(dd, v[m][o]) for v in (Ln["BA"], Ln["CA"] - Ln["AL"], Ln["CL"])])
            lp, la = M.lag_profile(hpp, hpy, dd)
            top = hpy >= np.nanquantile(hpy, .8); pick = hpp >= np.nanquantile(hpp, .8)
            desc[w] = dict(partial_T1P=M.partial_rho(hpp, hpy, ctrl), rho_pred_vs_hpBa=M.rho(hpp, M.highpass(dd, Ln["BA"][m][o])), lag_profile=lp,
                           noskill={k: la[k] * lp[0] for k in la}, top_fifth_hit=float((top & pick).sum() / max(pick.sum(), 1)))
        res["descriptive"] = desc

    def audit_scores():
        aud = []
        for a in audit:
            if not a.get("testable"):
                aud.append({k: v for k, v in a.items() if k not in ("inside", "flank")}); continue
            w = a["well"]; m = wn == w; key = dict(zip(np.round(dn[m], 2), np.arange(len(dn))[m]))
            si = lambda ds: np.array([raw["SI"][key[x]] / raw["AL"][key[x]] for x in ds if x in key and raw["AL"][key[x]] > 0])
            pm = lambda ds: np.array([preds["M1"][key[x]] for x in ds if x in key and np.isfinite(preds["M1"][key[x]])])
            pw = lambda p_, q_: float(np.mean([(x > y) + .5 * (x == y) for x in p_ for y in q_])) if len(p_) and len(q_) else np.nan
            aud.append(dict({k: v for k, v in a.items() if k not in ("inside", "flank")}, pairs_won_SiAl=pw(si(a["inside"]), si(a["flank"])), pairs_won_M1=pw(pm(a["inside"]), pm(a["flank"]))))
        res["sand_audit"] = aud

    for tag, fn in (("primary", primary), ("secondaries", secondaries), ("baselines", baselines), ("descriptive", descriptive), ("sand_audit", audit_scores)):
        safe(tag, fn)
    for k, v in res["endpoints"].items():
        print(k, v.get("verdict"), "fisher", v.get("fisher_p"), {w: {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in s.items()} for w, s in v["per_well"].items()})
    print("errors:", list(res["errors"]))


if __name__ == "__main__":
    {"--replay": replay, "--candidates": candidates, "--precheck": precheck, "--freeze": freeze, "--blind": blind}[sys.argv[1]]()

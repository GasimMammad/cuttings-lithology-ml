"""Sand audit, frozen rule (SAND_AUDIT_RULE.md). Read only; writes sand_audit.csv, sand_audit.json here."""
import sys, os, json, warnings
sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"))
import numpy as np, pandas as pd, lasio
from importlib import import_module
import config as C
L3 = import_module("03_make_labels"); M39 = import_module("39_v3b_interval_targets"); EV = import_module("29_v2_evaluate")
HERE = os.path.dirname(os.path.abspath(__file__)); P, W = C.SSD_ROOT / "Wells", C.WORK_DIR
base, _ = EV.load_tables(); feat = base[["well", "depth_m", "bright_lowsat_frac"]]; pred = pd.read_csv(W / "v7/step1_predictions.csv")[["well", "depth_m", "pred_RD"]]
ml = pd.concat([pd.read_csv(W / "v7/step3/bag_labels_A.csv")[["well", "depth_m", "sand"]], pd.read_csv(W / "v8/jt_bag_labels_A.csv")[["well", "depth_m", "sand"]]]).drop_duplicates(["well", "depth_m"])
cache = {}
for w, zones in C.LABEL_ZONES.items():
    gr = L3.load_gr(P / C.GR_SOURCES[w][0]); D = gr.index.values.astype(float); G = gr.values.astype(float)
    k = max(3, int(round(3 / np.median(np.diff(D)))) | 1); Gs = pd.Series(G).rolling(k, center=True, min_periods=1).median().values
    V, Z = np.full(len(D), np.nan), np.full(len(D), -1)
    for zi, z in enumerate(zones):
        cl, sh, _ = L3.anchored_endmembers(gr, z); m = (D >= z["range"][0]) & (D <= z["range"][1]); V[m] = (Gs[m] - cl) / (sh - cl); Z[m] = zi
    x = lasio.read(str(P / w / "DRILLING" / f"{w}_CUTTINGS_XRF_1.LAS"), engine="normal").df(); x.index = np.round(x.index.values.astype(float), 2); x = x[~x.index.duplicated()]
    bags = M39.bag_depths(w, []); b = pd.DataFrame({"d": bags[1:], "a": bags[:-1]}); b = b[b.d - b.a <= 12].reset_index(drop=True)
    for e in ("SI", "AL"): b[e] = [x[e].get(round(q, 2), np.nan) for q in b.d]
    b = b[(b.SI > 0) & (b.AL > 0)].reset_index(drop=True); b["r"] = b.SI / b.AL
    for t in (ml, feat, pred): b = b.merge(t[t.well == w].drop(columns="well"), left_on="d", right_on="depth_m", how="left").drop(columns="depth_m")
    vb = lambda a, d: np.nanmean(V[(D > a) & (D <= d)]) if np.isfinite(V[(D > a) & (D <= d)]).sum() > 3 else np.nan
    b["v"] = [vb(p, q) for p, q in zip(b.a, b.d)]; b["gr"] = [np.median(G[(D > p) & (D <= q)]) if ((D > p) & (D <= q)).any() else np.nan for p, q in zip(b.a, b.d)]
    cache[w] = (D, V, Z, b)
def bodies(D, V, Z, cut=.30, gap=2):
    out, s = [], None
    for i in range(len(D) + 1):
        on = i < len(D) and np.isfinite(V[i]) and V[i] < cut and (s is None or Z[i] == Z[s])
        if on and s is None: s = i
        if not on and s is not None: out.append([D[s], D[i - 1], Z[s]]); s = None
    mg = []
    for t, u, z in out:
        if mg and z == mg[-1][2] and t - mg[-1][1] <= gap: mg[-1][1] = u
        else: mg.append([t, u, z])
    return mg
auc = lambda p, q: float(np.mean([(a > c) + .5 * (a == c) for a in p for c in q])) if len(p) and len(q) else np.nan
def masks(b, B, t, u, tol, flank, off=0.0, sep=5):
    a, d = b.a + off, b.d + off; sm = [q for q in B if q[1] - q[0] >= 3]
    far = np.array([all(y < tt - sep or x > uu + sep for tt, uu, _ in sm) for x, y in zip(a, d)])
    return ((a >= t + tol) & (d <= u - tol)).values, far & (b.v > .6).values & (((d >= t - flank) & (d < t)) | ((a > u) & (a <= u + flank))).values
def run(mint=20, tol=2, flank=80, cut=.30):
    R = []
    for w, (D, V, Z, b) in cache.items():
        B = bodies(D, V, Z, cut)
        for t, u, z in B:
            if u - t < mint: continue
            i, f = masks(b, B, t, u, tol, flank)
            if i.sum() < 3 or f.sum() < 3: continue
            A, F = b[i], b[f]; pk = lambda X: X.loc[(X.r - X.r.median()).abs().sort_values(kind="stable").index]
            ph = lambda X: [float(v) for v in X.d if os.path.exists(P / w / "DRILLING" / f"{w}_CUTTINGS_PHOTO_M_{int(round(v*100))}_W_1.JPG")]
            R.append(dict(well=w, top=float(t), base=float(u), n_in=int(i.sum()), n_fl=int(f.sum()), sial_in=A.r.median(), sial_fl=F.r.median(), auc=auc(A.r, F.r), auc_net=auc(A.pred_RD.dropna(), F.pred_RD.dropna()), auc_bright=auc(A.bright_lowsat_frac.dropna(), F.bright_lowsat_frac.dropna()),
                          gr_in=A.gr.median(), gr_fl=F.gr.median(), logged_sand=A.sand.mean(), photo_in=(ph(pk(A)) or [np.nan])[0], photo_fl=(ph(pk(F)) or [np.nan])[0]))
    return pd.DataFrame(R)
T = run(); pd.set_option("display.width", 260); pd.set_option("display.max_columns", 30); print(T.round(2).to_string()); T.to_csv(f"{HERE}/sand_audit.csv", index=False)
out = dict(n=len(T), wells=int(T.well.nunique()), above=int((T.auc > .5).sum()), net_above=int((T.auc_net > .5).sum()), bright_above=int((T.auc_bright > .5).sum()), auc_min_kept=float(T.auc[T.auc > .5].min()), logged=dict(n=int(T.logged_sand.notna().sum()), median=float(T.logged_sand.median()), lo=float(T.logged_sand.min()), hi=float(T.logged_sand.max())))
S = [(m, t, f, q) for m in (15, 20, 30) for t in (0, 2, 5, 10) for f in (50, 80, 120) for q in [run(m, t, f)]]
out["sens"] = [dict(mint=m, tol=t, flank=f, n=len(q), wells=int(q.well.nunique()) if len(q) else 0, fail=[f"{a} {x:.0f} {y:.2f}" for a, x, y in zip(q.well, q.top, q.auc) if y <= .5] if len(q) else []) for m, t, f, q in S]
for c in (.2, .4): q = run(cut=c); out[f"cut{c}"] = dict(n=len(q), wells=int(q.well.nunique()), fail=[f"{a} {x:.0f} {y:.2f}" for a, x, y in zip(q.well, q.top, q.auc) if y <= .5])
lag = {}
for _, r in T.iterrows():
    D, V, Z, b = cache[r.well]; B = bodies(D, V, Z); L = {}
    for o in range(-20, 21, 5): i, f = masks(b, B, r.top, r.base, 2, 80, o); L[o] = auc(b.r[i], b.r[f]) if i.sum() >= 2 and f.sum() >= 3 else None
    lag[f"{r.well} {r.top:.0f}"] = L
out["lag"] = lag
rng = np.random.default_rng(20261201); cnt = []
MK = {}
for _, r in T.iterrows(): D, V, Z, b = cache[r.well]; MK[(r.well, r.top)] = masks(b, bodies(D, V, Z), r.top, r.base, 2, 80)
for _ in range(2000):
    c = 0
    for w in T.well.unique():
        b = cache[w][3]; v = np.roll(b.r.values, rng.integers(10, len(b) - 10))
        for (ww, t), (i, f) in MK.items():
            if ww == w: c += auc(v[i], v[f]) > .5
    cnt.append(c)
out["null"] = dict(mean=float(np.mean(cnt)), p=float((1 + np.sum(np.array(cnt) >= out["above"])) / 2001))
json.dump(out, open(f"{HERE}/sand_audit.json", "w"), indent=1); print({k: v for k, v in out.items() if k not in ("sens", "lag")}); print("sens fails other than 34/7-6:", [(s["mint"], s["tol"], s["flank"], x) for s in out["sens"] for x in s["fail"] if not x.startswith("34_7-6")]); print("34_7-6 lag", {k: v for k, v in lag.items() if k.startswith("34_7-6")})

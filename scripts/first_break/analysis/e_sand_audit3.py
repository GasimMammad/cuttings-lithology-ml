"""Feasibility 3: sensitivity of the sand audit, Al dilution, circular-shift null (EA, exploratory). Reads only; writes e_sand_audit3.csv."""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"))
import numpy as np, pandas as pd, lasio, warnings; warnings.filterwarnings("ignore")
from importlib import import_module
import config as C
L3 = import_module("03_make_labels"); M39 = import_module("39_v3b_interval_targets")
HERE = os.path.dirname(os.path.abspath(__file__)); P = C.SSD_ROOT / "Wells"; W = C.WORK_DIR
ml = pd.concat([pd.read_csv(W / "v7/step3/bag_labels_A.csv")[["well", "depth_m", "sand"]], pd.read_csv(W / "v8/jt_bag_labels_A.csv")[["well", "depth_m", "sand"]]]).drop_duplicates(["well", "depth_m"])
cache = {}
for w, zones in C.LABEL_ZONES.items():
    gr = L3.load_gr(P / C.GR_SOURCES[w][0]); D = gr.index.values.astype(float); G = gr.values.astype(float)
    k = max(3, int(round(3 / np.median(np.diff(D)))) | 1); Gs = pd.Series(G).rolling(k, center=True, min_periods=1).median().values
    V = np.full(len(D), np.nan); Z = np.full(len(D), -1)
    for zi, z in enumerate(zones):
        cl, sh, _ = L3.anchored_endmembers(gr, z); m = (D >= z["range"][0]) & (D <= z["range"][1]); V[m] = (Gs[m] - cl) / (sh - cl); Z[m] = zi
    x = lasio.read(str(P / w / "DRILLING" / f"{w}_CUTTINGS_XRF_1.LAS"), engine="normal").df(); x.index = np.round(x.index.values.astype(float), 2); x = x[~x.index.duplicated()]
    bags = M39.bag_depths(w, []); b = pd.DataFrame({"d": bags[1:], "a": bags[:-1]}); b = b[b.d - b.a <= 12].reset_index(drop=True)
    for e in ("SI", "AL", "CA"): b[e] = [x[e].get(round(q, 2), np.nan) for q in b.d]
    b = b[(b.SI > 0) & (b.AL > 0)].reset_index(drop=True); b["r"] = b.SI / b.AL
    b = b.merge(ml[ml.well == w].drop(columns="well"), left_on="d", right_on="depth_m", how="left")
    def vb(a, d):
        m = (D > a) & (D <= d); v = V[m]; return np.nanmean(v) if np.isfinite(v).sum() > 3 else np.nan
    b["v"] = [vb(a, d) for a, d in zip(b.a, b.d)]
    cache[w] = (D, V, Z, zones, b)
def bodies(D, V, Z, cut, gap):
    out = []; s = None
    for i in range(len(D) + 1):
        on = i < len(D) and np.isfinite(V[i]) and V[i] < cut and (s is None or Z[i] == Z[s])
        if on and s is None: s = i
        if not on and s is not None: out.append([D[s], D[i - 1], Z[s]]); s = None
    mg = []
    for t, u, z in out:
        if mg and z == mg[-1][2] and t - mg[-1][1] <= gap: mg[-1][1] = u
        else: mg.append([t, u, z])
    return mg
def auc(p, q): return np.mean([(a > c) + .5 * (a == c) for a in p for c in q])
def run(mint=20, tol=2, flank=80, cut=.30, sep=5, nin=3, nfl=3, keep=False):
    rows = []
    for w, (D, V, Z, zones, b) in cache.items():
        B = bodies(D, V, Z, cut, 2); sm = [q for q in B if q[1] - q[0] >= 3]
        for t, u, z in B:
            if u - t < mint: continue
            ins = ((b.a >= t + tol) & (b.d <= u - tol)).values
            far = np.array([all(d < tt - sep or a > uu + sep for tt, uu, _ in sm) for a, d in zip(b.a, b.d)])
            fl = far & (b.v > .6).values & (((b.d >= t - flank) & (b.d < t)) | ((b.a > u) & (b.a <= u + flank))).values
            if ins.sum() < nin or fl.sum() < nfl: continue
            A, F = b[ins], b[fl]
            rows.append(dict(well=w, top=round(t), base=round(u), n_in=ins.sum(), n_fl=fl.sum(), up=((b.d[fl] < t).sum()), dn=((b.a[fl] > u).sum()), r_in=A.r.median(), r_fl=F.r.median(), r_up=F.r[F.d < t].median(), r_dn=F.r[F.a > u].median(), auc=auc(A.r, F.r), al_loss=1 - A.AL.median() / F.AL.median(), ca_in=A.CA.median() / 1e4, ca_fl=F.CA.median() / 1e4, wellsite=A.sand.mean()))
    return pd.DataFrame(rows)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
T = run(); print(T.round(2).to_string()); T.to_csv(f"{HERE}/e_sand_audit3.csv", index=False)
print("\nsensitivity: mint tol flank cut -> n sands, wells, n AUC<=0.5, which, median AUC others")
for mint in (15, 20, 30):
    for tol in (0, 2, 5, 10):
        for flank in (50, 80, 120):
            q = run(mint, tol, flank)
            bad = q[q.auc <= .5]; print(mint, tol, flank, len(q), q.well.nunique(), len(bad), [f"{a} {t}" for a, t in zip(bad.well, bad.top)], round(q[q.auc > .5].auc.median(), 2))
for cut in (.2, .4):
    q = run(cut=cut); bad = q[q.auc <= .5]; print("cut", cut, len(q), q.well.nunique(), [f"{a} {t} {x:.2f}" for a, t, x in zip(bad.well, bad.top, bad.auc)])

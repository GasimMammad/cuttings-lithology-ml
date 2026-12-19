"""Feasibility: do wireline sands appear in the bags? (EA, exploratory, 1 Dec 2026). Reads only; writes e_sand_audit_*.csv here."""
import sys, os
sys.dont_write_bytecode = True
R = os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"); sys.path.insert(0, R)
import numpy as np, pandas as pd, lasio, warnings; warnings.filterwarnings("ignore")
from importlib import import_module
import config as C
L3 = import_module("03_make_labels"); M39 = import_module("39_v3b_interval_targets")
HERE = os.path.dirname(os.path.abspath(__file__)); W = C.WORK_DIR
TOL = float(sys.argv[1]) if len(sys.argv) > 1 else 5.0; MINT = float(sys.argv[2]) if len(sys.argv) > 2 else 15.0
idx = pd.read_csv(W / "02_index.csv"); idx = idx[idx.processing == "standard"]
sig = pd.read_csv(W / "v3_results/signals_per_depth.csv")[["well", "depth_m", "DRY_WEIGHT"]].drop_duplicates(["well", "depth_m"])
mt = pd.read_csv(W / "v7/step3/bag_labels_A.csv")[["well", "depth_m", "sand", "clay"]]
mj = pd.read_csv(W / "v8/jt_bag_labels_A.csv")[["well", "depth_m", "sand", "clay"]]
ml = pd.concat([mt, mj]).drop_duplicates(["well", "depth_m"])
pr = pd.concat([pd.read_csv(W / "v7/step1_predictions.csv")[["well", "depth_m", "pred_RD"]]])
rows, brows = [], []
for w, zones in C.LABEL_ZONES.items():
    gr = L3.load_gr(C.SSD_ROOT / "Wells" / C.GR_SOURCES[w][0]); D = gr.index.values.astype(float); G = gr.values.astype(float)
    step = np.median(np.diff(D)); k = max(3, int(round(3 / step)) | 1)
    Gs = pd.Series(G).rolling(k, center=True, min_periods=1).median().values
    x = lasio.read(str(C.SSD_ROOT / "Wells" / w / "DRILLING" / f"{w}_CUTTINGS_XRF_1.LAS"), engine="normal").df()
    x.index = np.round(x.index.values.astype(float), 2); x = x[~x.index.duplicated()]
    ph = idx[idx.well == w].depth_m.values
    bags = M39.bag_depths(w, ph); b = pd.DataFrame({"d": bags[1:], "a": bags[:-1]}); b = b[b.d - b.a <= 12]
    b["sial"] = [(x.SI.get(round(d, 2), np.nan) / x.AL.get(round(d, 2), np.nan)) if round(d, 2) in x.index else np.nan for d in b.d]
    b["photo"] = b.d.isin(np.round(ph, 2))
    b = b.merge(sig[sig.well == w].drop(columns="well"), left_on="d", right_on="depth_m", how="left").drop(columns="depth_m")
    b = b.merge(ml[ml.well == w].drop(columns="well"), left_on="d", right_on="depth_m", how="left").drop(columns="depth_m")
    # Vsh on zones
    V = np.full(len(D), np.nan); Z = np.full(len(D), -1)
    for zi, z in enumerate(zones):
        cl, sh, _ = L3.anchored_endmembers(gr, z); m = (D >= z["range"][0]) & (D <= z["range"][1]); V[m] = (Gs[m] - cl) / (sh - cl); Z[m] = zi
    bodies = []; s = None
    for i in range(len(D) + 1):
        on = i < len(D) and np.isfinite(V[i]) and V[i] < 0.30 and (s is None or Z[i] == Z[s])
        if on and s is None: s = i
        if not on and s is not None:
            bodies.append([D[s], D[i - 1], Z[s]]); s = None
    mg = []
    for t, u, z in bodies:
        if mg and z == mg[-1][2] and t - mg[-1][1] <= 2: mg[-1][1] = u
        else: mg.append([t, u, z])
    allb = [m for m in mg if m[1] - m[0] >= 3]
    iv = []
    for a, d in zip(b.a, b.d):
        m = (D > a) & (D <= d); iv.append((np.nanmean(V[m]) if np.isfinite(V[m]).sum() > 3 else np.nan, np.nanmax(Z[m]) if m.any() else -1))
    b["vsh"] = [q[0] for q in iv]
    far = np.array([all(d < t - 10 or a > u + 10 for t, u, z in allb) for a, d in zip(b.a, b.d)])
    for t, u, z in mg:
        if u - t < MINT: continue
        ins = (b.a >= t + TOL) & (b.d <= u - 0.0)
        fl = far & (b.vsh > 0.60) & (((b.d >= t - 80) & (b.d < t)) | ((b.a > u) & (b.a <= u + 80)))
        fl = fl & b.sial.notna(); ii = ins & b.sial.notna()
        A, B = b[ii], b[fl]
        auc = np.nan
        if len(A) and len(B): auc = np.mean([(p > q) + 0.5 * (p == q) for p in A.sial for q in B.sial])
        rows.append(dict(well=w, zone=zones[int(z)]["name"], top=round(t, 1), base=round(u, 1), thick=round(u - t, 1), gr=round(np.median(G[(D >= t) & (D <= u)]), 1),
            n_in=len(A), n_fl=len(B), sial_in=A.sial.median(), sial_fl=B.sial.median(), auc=auc, ml_in=A.sand.mean(), n_ml=A.sand.notna().sum(), ml_fl=B.sand.mean(),
            wt_in=A.DRY_WEIGHT.median(), wt_fl=B.DRY_WEIGHT.median(), photo_in=int(A.photo.sum())))
T = pd.DataFrame(rows); T["ratio"] = T.sial_in / T.sial_fl
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); pd.set_option("display.max_rows", 200)
T.to_csv(f"{HERE}/e_sand_audit_tol{int(TOL)}.csv", index=False); print(T.round(2).to_string())

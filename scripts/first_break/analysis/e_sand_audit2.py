"""Feasibility 2: sand audit with lag scan, log support, mixing estimate. Reads only (EA, exploratory)."""
import sys, os
sys.dont_write_bytecode = True
R = os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"); sys.path.insert(0, R)
import numpy as np, pandas as pd, lasio, warnings; warnings.filterwarnings("ignore")
from importlib import import_module
import config as C
L3 = import_module("03_make_labels"); M39 = import_module("39_v3b_interval_targets")
HERE = os.path.dirname(os.path.abspath(__file__)); W = C.WORK_DIR; P = C.SSD_ROOT / "Wells"
LOGS = {"24_9-3": ("LOGS/24_9-3_ISF_LSS_GR__COMPOSITED.LAS", "DT", "LOGS/24_9-3_FDC_CNL_GR__COMPOSITED.LAS", "RHOB"), "24_9-4": (None, None, None, None),
 "34_4-6": ("LOGS/34_4-6_ISF_LSS_GR__COMPOSITED.LAS", "DT", "LOGS/34_4-6_LDT_CNL_NGT__COMPOSITED.LAS", "RHOB"), "34_4-7": ("LOGS/34_4-7_DIFL_AC_GR__COMPOSITED.LAS", "AC", "LOGS/34_4-7_CDL_CNL_GR__COMPOSITED.LAS", "DEN"),
 "34_7-4": ("LOGS/34_7-4_DIFL_AC_GR__COMPOSITED.LAS", "AC", None, None), "34_7-9": ("LOGS/34_7-9_DIFL_AC_GR__COMPOSITED.LAS", "AC", "LOGS/34_7-9_CDL_CNL_GR__COMPOSITED.LAS", "DEN"),
 "34_7-10": ("LOGS/34_7-10_DIFL_AC_GR__COMPOSITED.LAS", "AC", None, None), "34_7-6": ("34_7-6_DIFL_AC_GR__COMPOSITED.LAS", "AC", "34_7-6_CDL_CNL_SL__COMPOSITED.LAS", "DEN"),
 "34_8-3": (None, None, "LOGS/34_8-3_LDT_CNL_NGT__COMPOSITED.LAS", "RHOB"), "34_8-3_A": (None, None, "LOGS/34_8-3_A_LDT_CNL_NGT__COMPOSITED.LAS", "RHOB")}
def curve(w, f, c):
    if f is None: return None
    s = lasio.read(str(P / w / f), engine="normal").df()[c]; s = s[(s > 0)]; return s
NOFL = {}
rows = []
for w, zones in C.LABEL_ZONES.items():
    gr = L3.load_gr(P / C.GR_SOURCES[w][0]); D = gr.index.values.astype(float); G = gr.values.astype(float)
    k = max(3, int(round(3 / np.median(np.diff(D)))) | 1); Gs = pd.Series(G).rolling(k, center=True, min_periods=1).median().values
    V = np.full(len(D), np.nan); Z = np.full(len(D), -1)
    for zi, z in enumerate(zones):
        cl, sh, _ = L3.anchored_endmembers(gr, z); m = (D >= z["range"][0]) & (D <= z["range"][1]); V[m] = (Gs[m] - cl) / (sh - cl); Z[m] = zi
    x = lasio.read(str(P / w / "DRILLING" / f"{w}_CUTTINGS_XRF_1.LAS"), engine="normal").df(); x.index = np.round(x.index.values.astype(float), 2); x = x[~x.index.duplicated()]
    bags = M39.bag_depths(w, []); b = pd.DataFrame({"d": bags[1:], "a": bags[:-1]}); b = b[b.d - b.a <= 12].reset_index(drop=True)
    b["sial"] = [(x.SI.get(round(d, 2), np.nan) / x.AL.get(round(d, 2), np.nan)) for d in b.d]; b = b[np.isfinite(b.sial)].reset_index(drop=True)
    # interval Vsh at offset o: bag rock comes from (a+o, d+o]
    def bodies():
        out = []; s = None
        for i in range(len(D) + 1):
            on = i < len(D) and np.isfinite(V[i]) and V[i] < 0.30 and (s is None or Z[i] == Z[s])
            if on and s is None: s = i
            if not on and s is not None: out.append([D[s], D[i - 1], Z[s]]); s = None
        mg = []
        for t, u, z in out:
            if mg and z == mg[-1][2] and t - mg[-1][1] <= 2: mg[-1][1] = u
            else: mg.append([t, u, z])
        return mg
    B = bodies(); thick = [q for q in B if q[1] - q[0] >= 20]; small = [q for q in B if q[1] - q[0] >= 3]
    sn, den = curve(w, LOGS[w][0], LOGS[w][1]), curve(w, LOGS[w][2], LOGS[w][3])
    def vb(a, d):
        m = (D > a) & (D <= d); v = V[m]; return np.nanmean(v) if np.isfinite(v).sum() > 3 else np.nan
    for t, u, z in thick:
        res = {}
        for o in range(-20, 21, 5):
            A = b.a + o; E = b.d + o
            ins = (A >= t + 2) & (E <= u - 2)
            vv = np.array([vb(p, q) if (p > t - 90 and q < u + 90) else np.nan for p, q in zip(A, E)])
            far = np.array([all(q < tt - 5 or p > uu + 5 for tt, uu, _ in small) for p, q in zip(A, E)])
            fl = far & (vv > 0.6) & (((E >= t - 80) & (E < t)) | ((A > u) & (A <= u + 80)))
            a1, b1 = b.sial[ins].values, b.sial[fl].values
            res[o] = (len(a1), len(b1), np.mean([(p > q) + .5 * (p == q) for p in a1 for q in b1]) if len(a1) and len(b1) else np.nan, np.median(a1) if len(a1) else np.nan, np.median(b1) if len(b1) else np.nan)
        sh = (D > t - 80) & (D < u + 80) & (V > 0.6)
        sup = lambda s: (round(s[(s.index > t + 2) & (s.index < u - 2)].median(), 2), round(s[((s.index > t - 60) & (s.index < t - 5)) | ((s.index > u + 5) & (s.index < u + 60))].median(), 2)) if s is not None else None
        n0, nf, auc0, m0, f0 = res[0]; best = max((v[2], k) for k, v in res.items() if np.isfinite(v[2])) if any(np.isfinite(v[2]) for v in res.values()) else (np.nan, 0)
        rows.append(dict(well=w, zone=zones[int(z)]["name"], top=round(t), base=round(u), n_in=n0, n_fl=nf, in_=m0, fl=f0, auc=auc0, best_auc=best[0], best_off=best[1], sonic=sup(sn), dens=sup(den)))
T = pd.DataFrame(rows); pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(T.round(2).to_string()); T.to_csv(f"{HERE}/e_sand_audit2.csv", index=False)

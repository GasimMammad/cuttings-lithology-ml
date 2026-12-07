"""v12 WP1: one 13-well bag table (the 11 old wells + 34/8-1 and 34/8-4 S), same definitions as v7/v11.
Writes ~/sinkite_ml_work_v2/v12/data/: bags13.csv (well, depth, flags, XRF elements, dry weight, 15 features + r1c1 ref), rgb13.npy.
Run from ~/Projects/cuttings-lithology-ml-v2 with .venv/bin/python, PYTHONDONTWRITEBYTECODE=1."""
import sys, os, importlib.util
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"))
import numpy as np, pandas as pd, lasio
from features import FEATURE_NAMES
spec = importlib.util.spec_from_file_location("sv", os.path.expanduser("~/sinkite_ml_work_v2/v11/score_v11.py")); sv = importlib.util.module_from_spec(spec); spec.loader.exec_module(sv)
M, XS, CM, BL = sv.M, sv.XS, sv.CM, sv.import_module("34_v3_baselines")
OUT = Path.home() / "sinkite_ml_work_v2/v12/data"; OUT.mkdir(parents=True, exist_ok=True)
EL = ["SI", "AL", "K", "FE", "CA", "TI", "ZR", "SR", "BA", "CL", "S", "ZN", "PB", "MN", "P", "MG"]

# ---- old wells, exactly as v7
base, emb = sv.EV.load_tables(); wo, do = base.well.values, base.depth_m.values.astype(float)
xo = pd.DataFrame(np.nan, index=base.index, columns=EL)
for w in np.unique(wo):
    t = lasio.read(str(sv.C.SSD_ROOT / "Wells" / w / "DRILLING" / f"{w}_CUTTINGS_XRF_1.LAS"), engine="normal").df(); t.index = np.round(t.index.values.astype(float), 2); t = t[~t.index.duplicated()]
    m = wo == w; xo.loc[m, [e for e in EL if e in t]] = t[[e for e in EL if e in t]].reindex(np.round(do[m], 2)).values
old = pd.DataFrame({"well": wo, "depth_m": do, "new_well": False, "tertiary": do < np.array([XS.TOP_SHETLAND[w] for w in wo]), "shoe15": CM.shoe_mask(base),
                    "dry_weight_g": BL.dry_weight(base), "label_v2": base.label.values})
old = pd.concat([old, xo.add_prefix("xrf_"), base[FEATURE_NAMES].reset_index(drop=True), base[["ref_" + c for c in FEATURE_NAMES]].reset_index(drop=True)], axis=1)
rgb_old = emb["rgb"].astype(np.float32)

# ---- new wells, exactly as v11 (features from extract_v11.py)
N = sv.new_tables(); b = N["base"]; wn, dn = N["wells"], N["d"]
xn = pd.DataFrame(np.nan, index=b.index, columns=EL); dw = np.full(len(b), np.nan)
for w in sv.NEW:
    t = lasio.read(str(sv.XRF[w]), engine="normal").df(); t.index = np.round(t.index.values.astype(float), 2); t = t[~t.index.duplicated()]
    m = wn == w; xn.loc[m, [e for e in EL if e in t]] = t[[e for e in EL if e in t]].reindex(np.round(dn[m], 2)).values
    a = pd.read_csv(sv.ANALYSIS[w], skiprows=1); s = pd.to_numeric(a["Dry Weight (g)"], errors="coerce"); s.index = np.round(pd.to_numeric(a["MD (m)"], errors="coerce").values, 2); s = s[~s.index.duplicated()]
    dw[m] = s.reindex(np.round(dn[m], 2)).values
new = pd.DataFrame({"well": wn, "depth_m": dn, "new_well": True, "tertiary": N["tert"], "shoe15": N["shoe"], "dry_weight_g": dw, "label_v2": "not_labelled"})
new = pd.concat([new, xn.add_prefix("xrf_"), b[FEATURE_NAMES].reset_index(drop=True), b[["ref_" + c for c in FEATURE_NAMES]].reset_index(drop=True)], axis=1)
allb = pd.concat([old, new], ignore_index=True); rgb = np.vstack([rgb_old, N["rgb"].astype(np.float32)])
assert len(allb) == len(rgb) == len(base) + len(b)
allb["has_SiAl"] = (allb.xrf_SI > 0) & (allb.xrf_AL > 0)
allb["set_S"] = allb.tertiary & ~allb.shoe15 & allb.has_SiAl; allb["set_P"] = ~allb.tertiary & ~allb.shoe15 & allb.has_SiAl
allb.to_csv(OUT / "bags13.csv", index=False); np.save(OUT / "rgb13.npy", rgb)
print(allb.groupby("well").agg(bags=("depth_m", "size"), S=("set_S", "sum"), P=("set_P", "sum"), top=("depth_m", "min"), bottom=("depth_m", "max")).to_string())
print("total", len(allb), "S", int(allb.set_S.sum()), "P", int(allb.set_P.sum()))

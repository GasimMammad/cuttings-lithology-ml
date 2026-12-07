"""R10 (7 Dec 2026): the eleven-well primary test WITHOUT within-well input scaling, rerun reproducibly.
Same set S, target T1, LOWO folds, fit_rd (StandardScaler -> PCA 32 -> Ridge, all fitted on training wells only) and scoring
(block / per_well_hp, +/-50 m high-pass) as script 52 v7's primary; the only change is X = raw ResNet features instead of zwell_mat.
Replaces the unsaved R1b-CALC (f). Read only; writes analysis/r10_no_scaling.json. Run from the v2 repository root with the v2 venv."""
import json, os, sys
from importlib import import_module
import numpy as np
sys.path.insert(0, os.path.join(os.getcwd(), "scripts"))
M = import_module("52_v7_photo_to_xrf")
base, emb = M.EV.load_tables()
wells = base.well.values; d = base.depth_m.values.astype(float); x = M.xrf_table(base)
L = {e: np.log10(x[e].values.astype(float)) for e in ("SI", "AL")}
for e in ("SI", "AL"):
    L[e][~(x[e].values > 0)] = np.nan
tert = d < np.array([M.XS.TOP_SHETLAND[w] for w in wells]); shoe = M.CM.shoe_mask(base)
S = tert & ~shoe & np.isfinite(L["SI"]) & np.isfinite(L["AL"])
T1 = M.zwell(L["SI"] - L["AL"], wells, S)
rgb = emb["rgb"].astype(float)
out = {}
for tag, X in (("with within-well scaling (primary, check)", M.zwell_mat(rgb, wells, S)), ("no within-well scaling", rgb)):
    p, _ = M.cv_predict(X, T1, wells, d, S, "RD", lambda w: w)
    r, s = M.block(p, T1, wells, d, S, tag); out[tag] = r
    print(tag, round(r["median_rho"], 4), "pos", r.get("n_pos"), "p", r.get("wilcoxon_p"), np.round(r.get("boot95_median", []), 2))
assert abs(out["with within-well scaling (primary, check)"]["median_rho"] - 0.3205) < 5e-4
json.dump(out, open(os.path.expanduser("~/sinkite_ml_work_v2/first_break/analysis/r10_no_scaling.json"), "w"), indent=1, default=float)

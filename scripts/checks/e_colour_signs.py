"""Which colours follow Si/Al? Local (+/-50 m) rank correlation of mean L*, a*, b* and 15 features with Si/Al, Fe/Al per well (EA, exploratory). Reads only."""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"))
import numpy as np, pandas as pd
from importlib import import_module
M = import_module("52_v7_photo_to_xrf"); EV = M.EV
from features import FEATURE_NAMES
base, emb = EV.load_tables(); wells = base.well.values; d = base.depth_m.values.astype(float)
p = pd.read_csv(os.path.expanduser("~/sinkite_ml_work_v2/v7/step1_predictions.csv")); S = p.in_S.values.astype(bool); y = p.T1.values
import lasio, config as C
fe = np.full(len(y), np.nan); ca = fe.copy()
for w in np.unique(wells):
    l = lasio.read(str(C.SSD_ROOT / "Wells" / w / "DRILLING" / f"{w}_CUTTINGS_XRF_1.LAS"), engine="normal").df(); l.index = np.round(l.index.values.astype(float), 2); l = l[~l.index.duplicated()]
    m = wells == w; q = l.reindex(np.round(d[m], 2)); fe[m] = np.log10(q.FE.where(q.FE > 0).values / q.AL.where(q.AL > 0).values); ca[m] = np.log10(q.CA.where(q.CA > 0).values / q.AL.where(q.AL > 0).values)
E15 = base[FEATURE_NAMES].values.astype(float)
for nm, t in (("SiAl", y), ("FeAl", fe), ("CaAl", ca)):
    rows = {}
    for w in np.unique(wells[S]):
        m = S & (wells == w) & np.isfinite(t); o = np.argsort(d[m]); h = M.highpass(d[m][o], t[m][o])
        rows[w] = [M.rho(M.highpass(d[m][o], E15[m, k][o]), h) for k in range(len(FEATURE_NAMES))]
    T = pd.DataFrame(rows, index=FEATURE_NAMES).T
    print("\n", nm); print(pd.DataFrame({"median": T.median(), "n+": (T > 0).sum(), "absmed": T.abs().median()}).round(2).T.to_string())

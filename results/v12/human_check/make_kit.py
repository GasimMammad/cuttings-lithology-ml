"""Builds the blinded human check of the v12 mud-log transcriptions (7 Dec 2026). Run once, before any human reading.
Sample: seeded (rng 20261207), stratified by well x set (D below base Cretaceous, T Tertiary) x (first AI reader saw any sand in the tile: yes/no),
4 tiles per stratum (all if fewer). Stratifying on the AI reading is safe because the reader never sees it. Writes tiles/, answer_sheet.csv,
key.csv (tile -> manifest tile; reveals depths only, which the tile shows anyway) and kit_hash.json."""
import sys, os, json, hashlib, shutil, importlib.util
from pathlib import Path
sys.dont_write_bytecode = True
os.chdir(os.path.expanduser("~/Projects/cuttings-lithology-ml-v2"))
spec = importlib.util.spec_from_file_location("s12", os.path.expanduser("~/sinkite_ml_work_v2/v12/score_v12.py"))
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
import numpy as np, pandas as pd
K = S.V12 / "human_check"; (K / "tiles").mkdir(exist_ok=True)
man = pd.read_csv(S.V12 / "readers/manifest.csv")
A, _ = S.read_reader("JA")
sandy = (A.assign(s=A.sand + A.ssst).groupby("tile").s.max() > 0)
man["sandy"] = man.tile_name.map(sandy).fillna(False)
rng = np.random.default_rng(20261207); pick = []
for (w, st, sd), g in man.groupby(["well", "set", "sandy"]):
    g = g.sort_values("top_m"); k = min(4, len(g)); pick.append(g.iloc[np.sort(rng.choice(len(g), k, replace=False))])
P = pd.concat(pick).sample(frac=1, random_state=20261207).reset_index(drop=True)          # shuffled order, so strata are not visible
P["tile_id"] = [f"H{i + 1:02d}" for i in range(len(P))]
src = S.V12 / "mudlog/tiles"
for r in P.itertuples():
    f = src / r.tile
    if not f.exists():
        f = next(src.rglob(r.tile_name))
    shutil.copy(f, K / "tiles" / f"{r.tile_id}_{r.well}_{int(r.top_m)}-{int(r.base_m)}m.png")
for w in S.NEW:
    shutil.copy(S.V12 / f"readers/legend_{w}.png", K / f"legend_{w}.png")
shutil.copy(S.V12 / "readers/JA/34_8-1_D/reader_rules.md", K / "reader_rules.md"); shutil.copy(S.V12 / "readers/reader_rules_v12_sheets.md", K / "reader_rules_v12_sheets.md")
CL = list(S.CL)
rows = [dict(tile_id=r.tile_id, well=r.well, tile_top_m=r.top_m, tile_bottom_m=r.base_m, block_top_m=r.top_m, block_bottom_m=r.base_m, **{c: "" for c in CL}, unsure="", note="") for r in P.itertuples()]
pd.DataFrame(rows).to_csv(K / "answer_sheet.csv", index=False)
P[["tile_id", "well", "set", "top_m", "base_m", "tile_name"]].to_csv(K / "key.csv", index=False)   # no AI-derived column
print(P.groupby(["well", "set", "sandy"]).size().to_string()); print("tiles", len(P), "classes", CL)

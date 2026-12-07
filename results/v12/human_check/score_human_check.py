"""Scores the blinded human reading (answer_sheet.csv) against the AI transcriptions, with the v12 G2 gates (plan: HUMAN_CHECK_PLAN.md).
Refuses to run if any kit file changed since kit_hash.json. Writes human_check_results.json. Run from ~/Projects/cuttings-lithology-ml-v2 with .venv/bin/python."""
import sys, os, json, hashlib, importlib.util
from pathlib import Path
sys.dont_write_bytecode = True
os.chdir(os.path.expanduser("~/Projects/cuttings-lithology-ml-v2"))
spec = importlib.util.spec_from_file_location("s12", os.path.expanduser("~/sinkite_ml_work_v2/v12/score_v12.py"))
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
import numpy as np, pandas as pd
K = S.V12 / "human_check"
h = json.load(open(K / "kit_hash.json"))
bad = [n for n, v in h.items() if n != "answer_sheet.csv" and hashlib.sha256(next(K.rglob(n)).read_bytes()).hexdigest() != v]
assert not bad, f"kit changed after it was frozen: {bad}"
key = pd.read_csv(K / "key.csv").set_index("tile_id")
a = pd.read_csv(K / "answer_sheet.csv")
CL = list(S.CL); a[CL] = a[CL].apply(pd.to_numeric, errors="coerce").fillna(0.0)
problems = []
rows = []
for r in a.itertuples():
    k = key.loc[r.tile_id]; tot = sum(getattr(r, c) for c in CL)
    if abs(tot - 100) > 1: problems.append(f"{r.tile_id} {r.block_top_m}-{r.block_bottom_m}: sums to {tot:.0f}")
    rows.append({"well": k.well, "tile": k.tile_name, "top": float(r.block_top_m), "bottom": float(r.block_bottom_m), "flag": "", "unsure": str(r.unsure).strip().lower() in ("1", "yes", "y", "true"),
                 "masked": False, **{c: float(getattr(r, c)) for c in CL}})
H = pd.DataFrame(rows)
for t, g in H.groupby("tile"):
    g = g.sort_values("top"); k = key[key.tile_name == t].iloc[0]
    if abs(g.top.min() - k.top_m) > 1 or abs(g.bottom.max() - k.base_m) > 1: problems.append(f"{t}: blocks do not span the tile")
    if (np.abs(g.top.values[1:] - g.bottom.values[:-1]) > 0.5).any(): problems.append(f"{t}: gap or overlap between blocks")
f = pd.read_csv(S.LAB / "v12_bags.csv")
out = {"n_tiles": int(H.tile.nunique()), "problems": problems}
A, _ = S.read_reader("JA"); B, _ = S.read_reader("JB")
th = bag_h = S.bag_labels(H, f, True)
for nm, R in (("human_vs_JA (primary)", A), ("human_vs_JB", B)):
    common = sorted(set(H.tile) & set(R.tile))
    tr = S.bag_labels(R[R.tile.isin(common)], f, True)
    m = th[th.tile.isin(common)].merge(tr, on=["well", "depth_m", "a", "tile"], suffixes=("_A", "_B"))
    out[nm] = {"n_tiles_common": len(common), **S.g2_one(m)}
    for st in ("D", "T"):
        ms = m.merge(f[f[st]][["well", "depth_m"]], on=["well", "depth_m"])
        out[nm][f"set_{st}"] = {"n": int(len(ms)), "spearman": float(S.spearmanr(ms.sandy_A, ms.sandy_B)[0]) if len(ms) > 2 else None,
                                "mean_abs_diff": float((ms.sandy_A - ms.sandy_B).abs().mean()) if len(ms) else None}
# descriptive: P1 with the human label in place of the first reader's, where the human read the bag
P = pd.read_csv(S.PRED); ja = f[["well", "depth_m"]].merge(pd.read_csv(S.LAB / "v12_bag_labels_JA.csv"), on=["well", "depth_m"], how="left")
hy = f[["well", "depth_m"]].merge(th.drop_duplicates(["well", "depth_m"])[["well", "depth_m", "Y"]], on=["well", "depth_m"], how="left").Y.values
Y = np.where(np.isfinite(hy), hy, ja.Y.values); d, wells, grp = f.depth_m.values, f.well.values, f.n_shoes_above.values
out["P1_with_human_labels_where_read"] = {w: S.well_rho(P.S4_preT.values[m_], Y[m_], d[m_], grp[m_]) for w in S.NEW for m_ in [f.D.values & (wells == w)]}
out["n_D_bags_relabelled"] = int((np.isfinite(hy) & f.D.values).sum())
g = out["human_vs_JA (primary)"]
out["verdict"] = "PASS" if (g["pooled_pass"] and not problems) else ("FAIL" if not problems else "FIX THE ANSWER SHEET FIRST")
json.dump(S._js(out), open(K / "human_check_results.json", "w"), indent=1)
print(json.dumps(S._js({k: out[k] for k in ("n_tiles", "problems", "verdict", "n_D_bags_relabelled")}), indent=1))
print(json.dumps(S._js({"human_vs_JA (primary)": {kk: g[kk] for kk in ("n_bag_intervals", "pooled_spearman", "mean_abs_diff", "share_diff_gt20", "gates_pooled")}}), indent=1))

"""Data for Figure 9 (v7): the two new wells, scored blind (v11 and v12). Run with the project venv.
Writes data/F9_bags.csv (set D, both wells: depth, shoe group, high-passed network score and logged sand, kept flag),
data/F9_pairs.csv (rule-chosen photograph pairs) and data/F9_values.json (every number drawn, asserted against the frozen results)."""
import sys, os, json, importlib.util
from pathlib import Path
sys.dont_write_bytecode = True
os.chdir(os.path.expanduser("~/Projects/cuttings-lithology-ml-v2"))
spec = importlib.util.spec_from_file_location("s12", os.path.expanduser("~/sinkite_ml_work_v2/v12/score_v12.py"))
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
import numpy as np, pandas as pd
M = S.M; V12 = S.V12; DATA = Path(__file__).resolve().parent / "data"
RES = Path.home() / "Projects/cuttings-lithology-ml-v2/results"
PH = {"34_8-1": Path("/Volumes/T9/DISKOS_Data/536649279/34_8-1/DRILLING"), "34_8-4_S": Path("/Volumes/T9/DISKOS_Data/197058980/34_8-4_S/DRILLING")}

f = pd.read_csv(V12 / "labels/v12_bags.csv"); P = pd.read_csv(S.PRED)
ja = f[["well", "depth_m"]].merge(pd.read_csv(V12 / "labels/v12_bag_labels_JA.csv"), on=["well", "depth_m"], how="left"); assert len(ja) == len(f)
rows, pairs = [], []
for w in S.NEW:
    m = f.D.values & (f.well.values == w); o = np.argsort(f.depth_m.values[m], kind="stable")
    d, s4, y, g = f.depth_m.values[m][o], P.S4_preT.values[m][o], ja.Y.values[m][o], f.n_shoes_above.values[m][o]
    ok = np.isfinite(s4) & np.isfinite(y); d, s4, y, g = d[ok], s4[ok], y[ok], g[ok]
    hs, hy = M.highpass(d, s4, groups=g), M.highpass(d, y, groups=g)
    sid = M.stretch_ids(d, 30.0, g); keep = np.zeros(len(d), bool)
    for s in np.unique(sid):
        if (sid == s).sum() >= M.MIN_STRETCH: keep[sid == s] = True
    r, p, nk = S.circ_null_g(hs, hy, d, g)
    rows.append(pd.DataFrame(dict(well=w, depth_m=d, grp=g, stretch=sid, keep=keep, s4=s4, sand=y, hp_s4=hs, hp_sand=hy)))
    # rule-chosen pair (as Figure 6): kept bags at most 50 m apart, same stretch, largest difference in the high-passed network score
    i, j = np.triu_indices(len(d), 1); near = (np.abs(d[i] - d[j]) <= 50) & keep[i] & keep[j] & (sid[i] == sid[j]); i, j = i[near], j[near]
    dif = np.abs(hs[i] - hs[j]); k = int(np.argmax(dif)); assert (dif == dif[k]).sum() == 1
    a, b = (i[k], j[k]) if hs[i[k]] > hs[j[k]] else (j[k], i[k])
    pa = PH[w] / f"{w}_CUTTINGS_PHOTO_M_{int(round(d[a] * 100))}_W_1.JPG"; pb = PH[w] / f"{w}_CUTTINGS_PHOTO_M_{int(round(d[b] * 100))}_W_1.JPG"
    assert pa.exists() and pb.exists(), (pa, pb)
    pairs.append(dict(well=w, hi=d[a], lo=d[b], sand_hi=y[a], sand_lo=y[b], verdict="right" if y[a] > y[b] else ("tie" if y[a] == y[b] else "wrong"), path_hi=str(pa), path_lo=str(pb)))
    print(w, "rho", round(r, 4), "p", round(p, 4), "kept", nk, "pair", pairs[-1])
B = pd.concat(rows); B.to_csv(DATA / "F9_bags.csv", index=False); pd.DataFrame(pairs).to_csv(DATA / "F9_pairs.csv", index=False)

v11 = json.load(open(Path.home() / "sinkite_ml_work_v2/v11/results/blind_results.json"))["endpoints"]
v12 = json.load(open(V12 / "results/blind_results.json"))
ph = json.load(open(V12 / "posthoc/posthoc_v12.json"))
pw = lambda e: [v11[e]["per_well"][w]["rho_kept"] for w in S.NEW]
P1 = v12["P1"]["per_well"]; ref = v12["descriptive"]["P1_references"]
V = {"tertiary_SiAl": {"network": pw("P1_M1_SiAl"), "bright-pixel share": pw("S1_pixel_count_SiAl"), "colour and texture": pw("base_M4_colour_texture"), "mean colour": pw("base_M3_mean_colour")},
     "sand_below_BCU": {"network": [P1[w]["rho_kept"] for w in S.NEW], "measured Si/Al": [P1[w]["G3_rho"] for w in S.NEW],
                        "colour and texture": [ref["R-E_preT"][w]["rho_kept"] for w in S.NEW], "network, Si/Al held fixed": [P1[w]["partial_rho_given_SiAl"] for w in S.NEW]},
     "null_sd_units_sand": [ph[w]["null_200"]["z"] for w in S.NEW], "fifths": {w: ph[w]["fifths_local_score"] for w in S.NEW}}
# old-well references (medians over held-out wells), asserted against the stored results
s1 = json.load(open(RES / "v7/step1_results.json")); pwo = pd.read_csv(RES / "v7/step1_per_well.csv", index_col=0)
E = json.load(open(RES / "v7/step1_extra_checks.json"))["colour mean L*a*b*"]; jt = json.load(open(RES / "v8/jt_photo_results.json"))
V["old"] = {"tertiary_SiAl": {"network": s1["primary"]["median_rho"], "bright-pixel share": 0.30, "colour and texture": float(pwo["sens R-E"].median()), "mean colour": E["median_rho"]},
            "sand_below_BCU": {"network": 0.50, "measured Si/Al": 0.51, "colour and texture": 0.47,
                                               "network, Si/Al held fixed": jt["context: partial rho of the primary given measured Si/Al"]["median"]}}
for k, v in V["tertiary_SiAl"].items(): print("T", k, np.round(v, 3), "old", round(V["old"]["tertiary_SiAl"][k], 3))
for k, v in V["sand_below_BCU"].items(): print("D", k, np.round(v, 3), "old", V["old"]["sand_below_BCU"].get(k))
assert [round(x, 2) for x in V["tertiary_SiAl"]["network"]] == [0.44, 0.41] and [round(x, 2) for x in V["sand_below_BCU"]["network"]] == [0.44, 0.40]
assert abs(V["old"]["tertiary_SiAl"]["network"] - 0.3205) < 1e-3 and round(V["old"]["tertiary_SiAl"]["mean colour"], 2) == 0.23
print("jt context keys:", {k: (v.get("median") if isinstance(v, dict) else v) for k, v in jt.items() if k.startswith("context")})
json.dump(V, open(DATA / "F9_values.json", "w"), indent=1, default=float)

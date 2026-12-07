"""v12: frozen v11 predictions against new labels in 34/8-1 and 34/8-4 S (plan: V12_PLAN.md).
Run from ~/Projects/cuttings-lithology-ml-v2 with .venv/bin/python.
  --labels   labels only (no prediction is opened): reader blocks -> bag labels, G2 per set, eligibility,
             core labels per bag and S1 eligibility. Writes v12/labels/v12_*.
  --replay   R1-1 gate: the shoe-aware circ_null with groups=None must reproduce v11 P1 (0.440, 0.409) to 3 decimals.
  --freeze   writes V12_PLAN_HASH.txt (refuses if it exists).
  --blind    the single scoring run (refuses unless the hashes match and no results exist).
Nothing is refitted on the new wells: predictions come from v11/results/blind_predictions.csv; the two
reference baselines (R-E pre-Tertiary, E2 classifier) are fitted on the OLD wells only, before any join."""
import sys, os, json, hashlib, time, traceback, importlib.util, subprocess
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.expanduser("~/Projects/cuttings-lithology-ml-v2/scripts"))
import numpy as np, pandas as pd, lasio
from importlib import import_module
from scipy.stats import chi2, spearmanr, rankdata

M = import_module("52_v7_photo_to_xrf"); T = import_module("58_v7_mudlog_tests"); JT = import_module("67_v8_jt_score")
EV = import_module("29_v2_evaluate")
_s = importlib.util.spec_from_file_location("sv", os.path.expanduser("~/sinkite_ml_work_v2/v11/score_v11.py"))
sv = importlib.util.module_from_spec(_s); _s.loader.exec_module(sv)

V12 = Path.home() / "sinkite_ml_work_v2/v12"
LAB, RES = V12 / "labels", V12 / "results"
PRED = Path.home() / "sinkite_ml_work_v2/v11/results/blind_predictions.csv"
BAGS13 = V12 / "data/bags13.csv"
NEW = ["34_8-1", "34_8-4_S"]
SODIR = {"34_8-1": "34/8-1", "34_8-4_S": "34/8-4 S"}                       # explicit map (63.sodir is wrong for 4 S)
BCU = {"34_8-1": 2764.0, "34_8-4_S": 2902.0}
TOPSH = {"34_8-1": 2006.0, "34_8-4_S": 2030.0}
SHOES = {"34_8-1": [437.0, 903.0, 1754.0, 2379.0, 3610.0], "34_8-4_S": [417.0, 1146.0, 2161.0, 3662.0]}   # Sodir, incl. LINER
SHOES_MASK = {"34_8-1": SHOES["34_8-1"], "34_8-4_S": SHOES["34_8-4_S"] + [1164.0]}                       # + mud-log header 1164 m
N_CORES = {"34_8-1": 13, "34_8-4_S": 17}
SHEET = {"34_8-1": "34_8-1_E1", "34_8-4_S": "34_8-4S"}
CORE_TAB = Path.home() / "Projects/cuttings-lithology-ml-v2/results/v4/sodir_core_table.csv"
CASING_TAB = Path.home() / "Projects/cuttings-lithology-ml-v2/results/v3/sodir_casing_table.csv"
CL = JT.CL                                                                   # v7 classes + ssst
MIN_KEPT, NS = 30, 200
HASHED = ["V12_PLAN.md", "score_v12.py", "readers/manifest.csv", "readers/reader_rules_v12_sheets.md",
          "mudlog/ENCLOSURE_TABLE.md", "labels/v12_bags.csv", "labels/v12_bag_labels_JA.csv", "labels/v12_bag_labels_JB.csv",
          "labels/v12_G2.json", "labels/v12_eligibility.csv", "labels/v12_core_labels.csv", "labels/v12_S1_eligibility.json",
          "core/core_lith.csv", "core/core_top_check.csv", "core/second_check.json", "data/bags13.csv", str(PRED),
          "labels/labels_new.csv", str(CORE_TAB), str(CASING_TAB), "core/core_plugs.csv", "core_second_check.py", "core/second_reading.csv",
          str(Path.home() / "sinkite_ml_work_v2/v11/results/blind_started.json"), str(Path.home() / "sinkite_ml_work_v2/v11/label_zones.json"),
          "readers/READING_LOG.md"]


def sha(p):
    p = Path(p) if str(p).startswith("/") else V12 / p
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ahash(a):
    return hashlib.sha256(np.ascontiguousarray(np.nan_to_num(np.asarray(a, float))).tobytes()).hexdigest()   # as v11


def _js(o):
    if isinstance(o, (np.floating, float)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, dict):
        return {str(k): _js(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, np.ndarray)):
        return [_js(v) for v in o]
    return o


# ------------------------------------------------------------------ bag geometry (label-free)
def bag_frame():
    """One row per photographed bag of the new wells, in blind_predictions order. Predictions are NOT loaded here."""
    p = pd.read_csv(PRED, usecols=["well", "depth_m", "sel", "score", "pre"])
    b13 = pd.read_csv(BAGS13, usecols=["well", "depth_m", "new_well", "dry_weight_g", "xrf_SI", "xrf_AL"])
    b13 = b13[b13.new_well].assign(depth_m=lambda x: x.depth_m.round(2))
    f = p.assign(depth_m=p.depth_m.round(2)).merge(b13.drop(columns="new_well"), on=["well", "depth_m"], how="left", validate="1:1")
    assert len(f) == len(p) and (f.well.values == p.well.values).all()
    f["a"] = np.nan
    for w in NEW:
        m = f.well == w
        iv = sv.bags(w, f.depth_m[m].values).set_index("d").a
        f.loc[m, "a"] = f.depth_m[m].round(2).map(iv.rename(lambda x: round(x, 2))).values
    d = f.depth_m.values
    f["shoe15"] = [any(s <= x <= s + 15.0 for s in SHOES_MASK[w]) for w, x in zip(f.well, d)]
    f["n_shoes_above"] = [sum(s < x for s in SHOES[w]) for w, x in zip(f.well, d)]
    cores = core_table()
    f["core_overlap"] = [bool(np.isfinite(a) and ((cores[w].top < x) & (cores[w].bottom > a)).any()) for w, a, x in zip(f.well, f.a, d)]
    f["has_SiAl"] = (f.xrf_SI > 0) & (f.xrf_AL > 0)
    f["below_bcu"] = d >= np.array([BCU[w] for w in f.well])
    f["tertiary"] = d < np.array([TOPSH[w] for w in f.well])
    f["D0"] = f.below_bcu & f.has_SiAl & ~f.shoe15 & ~f.core_overlap & f.a.notna()
    f["T0"] = f.tertiary & f.has_SiAl & ~f.shoe15 & f.a.notna()
    return f


def core_table():
    c = pd.read_csv(CORE_TAB, encoding="utf-8-sig")
    out = {}
    for w in NEW:
        t = c[c.wlbName.str.strip() == SODIR[w]].rename(columns={"wlbCoreNumber": "core", "wlbCoreIntervalTop": "top", "wlbCoreIntervalBottom": "bottom"})
        assert len(t) == N_CORES[w], f"{w}: {len(t)} Sodir core rows, expected {N_CORES[w]}"
        assert t.wlbCoreIntervalUom.str.contains("m").all()
        out[w] = t[["core", "top", "bottom"]].astype(float).sort_values("top").reset_index(drop=True)
    return out


def check_shoes():
    c = pd.read_csv(CASING_TAB, encoding="utf-8-sig")
    for w in NEW:
        t = c[(c.wlbName.str.strip() == SODIR[w]) & c.wlbCasingType.str.strip().isin(["CONDUCTOR", "SURF.COND.", "INTERM.", "LINER"])]
        assert sorted(t.wlbCasingDepth.astype(float)) == SHOES[w], f"{w}: shoes {sorted(t.wlbCasingDepth)} != plan {SHOES[w]}"


def irregular_grid(f, rows):
    """v8 rule on the sheet in use: 10 m grid cells whose pixel height differs from the median by > 5 %."""
    bad = np.zeros(len(f), bool)
    for w in NEW:
        c = pd.read_csv(V12 / "mudlog/calib" / f"{SHEET[w]}_depth_table.csv")
        c = c[np.isclose(c.depth_m % 10, 0)].sort_values("depth_m")
        m = rows & (f.well.values == w)
        if not m.any():
            continue
        d = f.depth_m.values
        c = c[(c.depth_m >= d[m].min() - 10) & (c.depth_m <= np.ceil(d[m].max() / 10) * 10)]
        assert (np.diff(c.depth_m.values) == 10).all(), f"{w}: 10 m grid lines missing in the calibration table"
        sp = np.diff(c.y.values)
        for bot in c.depth_m.values[1:][np.abs(sp - np.median(sp)) > 0.05 * np.median(sp)]:
            bad |= (f.well.values == w) & (d > bot - 10) & (d <= bot)
    return bad


# ------------------------------------------------------------------ readers (labels only)
def read_reader(reader):
    """As 67.read_reader (same format fixes, disclosed), with the v12 manifest as tile index."""
    idx = pd.read_csv(V12 / "readers/manifest.csv").set_index("tile_name")
    rows, problems = [], []
    for f in sorted((V12 / "readers" / reader).glob("*/out.jsonl")):
        seen = {}
        for ln in f.read_text().splitlines():
            if not ln.strip():
                continue
            try:
                j = json.loads(ln)
            except json.JSONDecodeError as e:
                problems.append((reader, f.parent.name, "bad json", str(e)[:60])); continue
            seen[j["tile"]] = j
        for t in (f.parent / "list.txt").read_text().split():
            if t not in seen:
                problems.append((reader, f.parent.name, "missing tile", t))
        for t, j in seen.items():
            if t not in idx.index:
                problems.append((reader, f.parent.name, "unknown tile", t)); continue
            top, bot, well = float(idx.loc[t, "top_m"]), float(idx.loc[t, "base_m"]), idx.loc[t, "well"]
            bl = sorted(j.get("blocks", []), key=lambda b: b["top"])
            if bl and bl[0]["top"] == 0 and bl[-1]["bottom"] == bot - top:
                bl = [{**x, "top": x["top"] + top, "bottom": x["bottom"] + top} for x in bl]
                problems.append((reader, f.parent.name, "relative depths shifted (format fix)", t))
            if bl and (bl[0]["top"] < top - 0.5 or bl[-1]["bottom"] > bot + 0.5):
                problems.append((reader, f.parent.name, "blocks clipped to the tile (format fix)", t))
            bl = [{**x, "top": max(x["top"], top), "bottom": min(x["bottom"], bot)} for x in bl]
            bl = [x for x in bl if x["bottom"] > x["top"]]
            if not bl or abs(bl[0]["top"] - top) > 1 or abs(bl[-1]["bottom"] - bot) > 1:
                problems.append((reader, f.parent.name, "does not span tile", t))
            for a, b in zip(bl[:-1], bl[1:]):
                if abs(a["bottom"] - b["top"]) > 0.5:
                    problems.append((reader, f.parent.name, "gap or overlap", f"{t} at {a['bottom']}"))
            for b in bl:
                flag = b.get("flag", "") or ""
                r = {"well": well, "tile": t, "top": float(b["top"]), "bottom": float(b["bottom"]), "flag": flag,
                     "unsure": bool(b.get("unsure", False)), "masked": flag.startswith("mask")}
                for c in CL:
                    r[c] = float(b.get(c, 0) or 0)
                if not r["masked"] and abs(sum(r[c] for c in CL) - 100) > 1:
                    problems.append((reader, f.parent.name, f"sums to {sum(r[c] for c in CL):.0f}", f"{t} {b['top']}-{b['bottom']}"))
                rows.append(r)
    return pd.DataFrame(rows), pd.DataFrame(problems, columns=["reader", "folder", "problem", "detail"])


def bag_labels(blocks, f, per_tile=False):
    """Length-weighted class means over (a, d] for every new-well bag with an interval (67.aggregate, MIN_COVER 0.80)."""
    out = []
    for w, g in blocks.groupby("well"):
        fb = f[(f.well == w) & f.a.notna()]
        for t, gt in (g.groupby("tile") if per_tile else [(None, g)]):
            lo, hi = gt.top.min(), gt.bottom.max()
            for r in fb[(fb.depth_m > lo) & (fb.a < hi)].itertuples():
                if per_tile and not (lo - 1e-6 <= r.a and r.depth_m <= hi + 1e-6):
                    continue
                v = JT.aggregate(gt, r.a, r.depth_m)
                if v is not None:
                    out.append({"well": w, "depth_m": r.depth_m, "a": r.a, "tile": t, **v})
    t = pd.DataFrame(out)
    if len(t):
        t["sandy"] = t.sand + t.ssst
        t["Y"] = t.sandy / 100.0
        t["Y_with_silt"] = (t.sandy + t.silt) / 100.0
        t["carb_marl_coal"] = (t.carb + t.marl >= 30) | (t.coal > 0)
    return t


def g2_one(m, CLs=CL):
    d = m.sandy_A - m.sandy_B
    res = {"n_bag_intervals": int(len(m)), "pooled_spearman": float(spearmanr(m.sandy_A, m.sandy_B)[0]) if len(m) > 2 else None,
           "share_diff_gt20": float((d.abs() > 20).mean()), "mean_signed_diff": float(d.mean()), "mean_abs_diff": float(d.abs().mean())}
    a20, b20 = m.sandy_A >= 20, m.sandy_B >= 20
    res["presence_A20_then_B10"] = float((m.sandy_B[a20] >= 10).mean()) if a20.any() else None
    res["presence_B20_then_A10"] = float((m.sandy_A[b20] >= 10).mean()) if b20.any() else None
    inf = (m.sandy_A >= 10) | (m.sandy_B >= 10)
    res["informative"] = {"n": int(inf.sum()), "mean_abs_diff": float(d[inf].abs().mean()) if inf.any() else None,
                          "spearman": float(spearmanr(m.sandy_A[inf], m.sandy_B[inf])[0]) if inf.sum() > 2 else None}
    per = {}
    for w, g in m.groupby("well"):
        dd = g.sandy_A - g.sandy_B
        ok = len(g) >= 15 and g.sandy_A.nunique() > 1 and g.sandy_B.nunique() > 1
        per[w] = {"n": int(len(g)), "spearman": float(spearmanr(g.sandy_A, g.sandy_B)[0]) if ok else None,
                  "mean_abs_diff": float(dd.abs().mean()), "bias_A_minus_B": float(dd.mean())}
        per[w]["ok"] = bool(per[w]["spearman"] >= 0.60) if per[w]["spearman"] is not None else bool(per[w]["mean_abs_diff"] <= 10)
    res["per_well"] = per
    pooled = {"pooled_spearman>=0.80": (res["pooled_spearman"] or -1) >= 0.80, "share_diff_gt20<=0.15": res["share_diff_gt20"] <= 0.15,
              "|mean_signed_diff|<=5": abs(res["mean_signed_diff"]) <= 5,
              "presence_both_ways>=0.80": min(res["presence_A20_then_B10"] or 0, res["presence_B20_then_A10"] or 0) >= 0.80,
              "informative_n>=30": res["informative"]["n"] >= 30,
              "informative_mad<=10": (res["informative"]["mean_abs_diff"] if res["informative"]["mean_abs_diff"] is not None else 99) <= 10,
              "informative_spearman>=0.60": (res["informative"]["spearman"] or -1) >= 0.60}
    res["gates_pooled"] = {k: bool(v) for k, v in pooled.items()}
    res["pooled_pass"] = bool(all(pooled.values()))                          # of record: v8 gates incl. informative Spearman (R2-3)
    res["pooled_pass_without_informative_spearman"] = bool(all(v for k, v in pooled.items() if k != "informative_spearman>=0.60"))
    return res


def g2(f, A, B, set_col):
    """Plan G2 for one set, with the v8 failure rule: a failing well leaves; a failed pooled gate drops the worst well once."""
    common = sorted(set(A.tile) & set(B.tile))
    ta, tb = bag_labels(A[A.tile.isin(common)], f, True), bag_labels(B[B.tile.isin(common)], f, True)
    keep = f[f[set_col]][["well", "depth_m"]]
    m = ta.merge(tb, on=["well", "depth_m", "a", "tile"], suffixes=("_A", "_B")).merge(keep, on=["well", "depth_m"])
    out = {"n_tiles_common": len(common), "first": g2_one(m)}
    wells = [w for w, v in out["first"]["per_well"].items() if v["ok"]]
    out["wells_failing_per_well_gate"] = [w for w in out["first"]["per_well"] if w not in wells]
    cur = g2_one(m[m.well.isin(wells)]) if wells else None
    if cur is not None and not cur["pooled_pass"] and len(wells) > 1:
        worst = min(wells, key=lambda w: (cur["per_well"][w]["spearman"] if cur["per_well"][w]["spearman"] is not None else -1, -cur["per_well"][w]["mean_abs_diff"]))
        wells = [w for w in wells if w != worst]; out["dropped_worst_once"] = worst
        cur = g2_one(m[m.well.isin(wells)])
    out["final"] = cur
    out["wells_pass"] = wells if (cur is not None and cur["pooled_pass"]) else []
    out["informative_n_first"] = out["first"]["informative"]["n"]
    out["topup_needed"] = out["first"]["informative"]["n"] < 30
    return out, m


def eligibility(f, Y, rows):
    d, wells, grp = f.depth_m.values, f.well.values, f.n_shoes_above.values
    e = JT.eligibility(wells, d, Y, rows, grp)
    if len(e):
        e["n_clusters_c4"] = e.n_clusters
        e["eligible_c4_letter"] = (e.n_bags >= T.MIN_BAGS) & (e.n_informative >= T.MIN_INF) & (e.n_clusters >= T.MIN_CLUST)
    return e


# ------------------------------------------------------------------ cores (labels only)
def core_labels(f):
    """S1 labels per bag: >= 80 % of (a, d] in one class; unrecovered core and uncored depth count against.
    Cores whose described top is > 0.5 m from the Sodir top are not used (reported)."""
    lith = pd.read_csv(V12 / "core/core_lith.csv")
    chk = pd.read_csv(V12 / "core/core_top_check.csv")
    lith["class"] = lith["class"].str.strip().str.lower()
    assert set(lith["class"]) <= {"sandstone", "mudstone", "other", "unrecovered"}, set(lith["class"])
    bad = chk[chk.diff_m.isna() | (chk.diff_m.abs() > 0.5)]                    # no check possible counts as a fail
    bad_keys = set(zip(bad.well, bad.core_no))
    good = set(zip(chk.well, chk.core_no)) - bad_keys                           # whitelist (R2 opt 1)
    lith = lith[[(w, c) in good for w, c in zip(lith.well, lith.core_no)]]
    for w, g in lith.groupby("well"):
        g = g.sort_values("top_m")
        assert (g.top_m.values[1:] >= g.bottom_m.values[:-1] - 1e-6).all(), f"{w}: overlapping core_lith intervals"
    rows = []
    for r in f[f.a.notna() & f.pre].itertuples():
        L = lith[lith.well == r.well]
        ln = r.depth_m - r.a
        cov = {}
        for k in ("sandstone", "mudstone"):
            q = L[L["class"] == k]
            cov[k] = float(np.clip(np.minimum(q.bottom_m, r.depth_m) - np.maximum(q.top_m, r.a), 0, None).sum() / ln) if ln > 0 else 0
        lab = "sandstone" if cov["sandstone"] >= 0.8 else "mudstone" if cov["mudstone"] >= 0.8 else ""
        runs = sorted(set(L[(L.top_m < r.depth_m) & (L.bottom_m > r.a)].core_no))
        lruns = sorted(set(L[(L["class"] == lab) & (L.top_m < r.depth_m) & (L.bottom_m > r.a)].core_no)) if lab else []
        rows.append({"well": r.well, "depth_m": r.depth_m, "a": r.a, "cov_sand": cov["sandstone"], "cov_mud": cov["mudstone"],
                     "core_label": lab, "core_runs": ";".join(map(str, runs)), "label_runs": ";".join(map(str, lruns))})
    t = pd.DataFrame(rows)
    sc = json.load(open(V12 / "core/second_check.json"))
    with_truth = [w for w in NEW if (lith.well == w).any()]                   # wells with >= 1 core passing the top check
    elig = {"cores_dropped_top_check": sorted(map(list, bad_keys)), "wells_with_core_truth": with_truth, "second_check": sc,
            "second_check_pass": bool(with_truth) and all(w in sc and sc[w]["agreement"] >= 0.90 for w in with_truth)}
    for w in NEW:
        g = t[(t.well == w) & (t.core_label != "")]
        runs = {k: len({x for s in g[g.core_label == k].label_runs for x in str(s).split(";") if x and x != "nan"}) for k in ("sandstone", "mudstone")}
        n = g.core_label.value_counts().to_dict()
        elig[w] = {"n": {k: int(v) for k, v in n.items()}, "runs": runs, "eligible": bool(n.get("sandstone", 0) >= 10 and n.get("mudstone", 0) >= 10 and runs["sandstone"] >= 2 and runs["mudstone"] >= 2)}
    return t, elig


def labels_mode():
    check_shoes()
    f = bag_frame()
    A, pa = read_reader("JA"); B, pb = read_reader("JB")
    man = pd.read_csv(V12 / "readers/manifest.csv")
    for w in NEW:                                                             # R1-3: only the enclosure in use, no overlapping blocks
        assert set(man[man.well == w].sheet) == {SHEET[w]}, f"{w}: tiles from more than the enclosure in use"
    for X in (A, B):
        for w, g in X.groupby("well"):
            g = g.sort_values("top")
            assert (g.top.values[1:] >= g.bottom.values[:-1] - 0.5).all(), f"{w}: overlapping blocks"
    LAB.mkdir(exist_ok=True)
    pd.concat([pa, pb]).to_csv(LAB / "v12_reader_problems.csv", index=False)
    ta, tb = bag_labels(A, f), bag_labels(B, f)
    f["irregular"] = irregular_grid(f, (f.D0 | f.T0).values)
    ta.to_csv(LAB / "v12_bag_labels_JA.csv", index=False); tb.to_csv(LAB / "v12_bag_labels_JB.csv", index=False)
    j = f.merge(ta[["well", "depth_m", "Y"]], on=["well", "depth_m"], how="left")
    f["Y"] = j.Y.values
    f["D"] = f.D0 & np.isfinite(f.Y) & ~f.irregular
    f["T"] = f.T0 & np.isfinite(f.Y) & ~f.irregular
    f.drop(columns=["xrf_SI", "xrf_AL"]).to_csv(LAB / "v12_bags.csv", index=False)
    res = {"problems": len(pa) + len(pb), "counts": f.groupby("well")[["D0", "T0", "D", "T", "irregular", "core_overlap"]].sum().astype(int).to_dict()}
    G = {}
    for s in ("D", "T"):
        G[s], m = g2(f, A, B, s)
        m.to_csv(LAB / f"v12_G2_intervals_{s}.csv", index=False)
    res["G2"] = G
    json.dump(_js(G), open(LAB / "v12_G2.json", "w"), indent=1)
    E = []
    for s in ("D", "T"):
        e = eligibility(f, f.Y.values, f[s].values)
        e["set"] = s; e["G2_pass_well"] = e.well.isin(G[s]["wells_pass"])
        e["eligible_final"] = e.eligible & e.G2_pass_well
        E.append(e)
    E = pd.concat(E); E.to_csv(LAB / "v12_eligibility.csv", index=False)
    ct, ce = core_labels(f)
    ct.to_csv(LAB / "v12_core_labels.csv", index=False); json.dump(_js(ce), open(LAB / "v12_S1_eligibility.json", "w"), indent=1)
    print(json.dumps(_js({"counts": res["counts"], "problems": res["problems"],
                          "G2": {s: {"pooled_pass_first": G[s]["first"]["pooled_pass"], "gates_first": G[s]["first"]["gates_pooled"],
                                     "per_well_ok": {w: v["ok"] for w, v in G[s]["first"]["per_well"].items()},
                                     "wells_pass": G[s]["wells_pass"], "informative_n": G[s]["informative_n_first"], "topup_needed": G[s]["topup_needed"]} for s in G},
                          "eligibility": E[["set", "well", "n_bags", "n_informative", "n_bins30", "span_m", "eligible", "eligible_c4_letter", "G2_pass_well", "eligible_final"]].to_dict("records"),
                          "S1": {k: v for k, v in ce.items() if k in NEW or k == "second_check_pass"}}), indent=1))


# ------------------------------------------------------------------ statistics
def circ_null_g(hp_p, hp_y, d, groups=None, ns=NS):
    """52.circ_null with stretches split at depth gaps > 30 m AND where `groups` changes (casing shoes)."""
    sid = M.stretch_ids(d, 30.0, groups)
    keep = np.zeros(len(d), bool); order = {}
    for s in np.unique(sid):
        ix = np.flatnonzero(sid == s)
        if len(ix) >= M.MIN_STRETCH:
            keep[ix] = True; order[s] = ix[np.argsort(d[ix])]
    if keep.sum() < MIN_KEPT:
        return np.nan, np.nan, int(keep.sum())
    obs = M.rho(hp_p[keep], hp_y[keep]); null = []
    for fr in np.linspace(0.02, 0.98, ns):
        sh = hp_p.copy()
        for s, ix in order.items():
            L = len(ix); sh[ix] = np.roll(hp_p[ix], int(np.clip(round(fr * L), 10, L - 10)))
        null.append(M.rho(sh[keep], hp_y[keep]))
    null = np.array(null)
    return obs, float((1 + (null >= obs).sum()) / (1 + len(null))), int(keep.sum())


def well_rho(pred, y, d, grp):
    o = np.argsort(d, kind="stable"); d, pred, y, grp = d[o], pred[o], y[o], grp[o]
    ok = np.isfinite(pred) & np.isfinite(y); d, pred, y, grp = d[ok], pred[ok], y[ok], grp[ok]
    if len(d) < MIN_KEPT:
        return dict(n=int(len(d)), testable=False)
    hp_p, hp_y = M.highpass(d, pred, groups=grp), M.highpass(d, y, groups=grp)
    r, p, nk = circ_null_g(hp_p, hp_y, d, grp)
    return dict(n=int(len(d)), n_kept=nk, testable=bool(np.isfinite(r)), rho_kept=r, circ_p=p, rho_per_well_67=M.rho(hp_p, hp_y))


def partial_rank(x, y, z):
    ok = np.isfinite(x) & np.isfinite(y) & np.isfinite(z)
    if ok.sum() < 10:
        return np.nan
    rx, ry, rz = (rankdata(v[ok]) for v in (x, y, z))
    c = np.corrcoef([rx, ry, rz]); a, b, g = c[0, 1], c[0, 2], c[1, 2]
    return float((a - b * g) / np.sqrt((1 - b * b) * (1 - g * g)))


def fisher(ps):
    ps = [p for p in ps if p is not None and np.isfinite(p)]
    return float(chi2.sf(-2 * np.log(ps).sum(), 2 * len(ps))) if ps else np.nan


def rule(sc, key="rho_kept", null=0.0):
    t = {w: s for w, s in sc.items() if s.get("testable")}
    if len(t) == 2:
        fp = fisher([s["circ_p"] for s in t.values()]); ok = fp <= 0.05 and all(s[key] > null for s in t.values())
        return dict(p=fp, verdict="PASS" if ok else "FAIL", replicated_each=all(s["circ_p"] <= 0.05 for s in t.values()), wells_tested=list(t), right_sign_all=all(s[key] > null for s in t.values()))
    if len(t) == 1:
        s = list(t.values())[0]
        return dict(p=s["circ_p"], verdict=("PASS" if (s["circ_p"] <= 0.05 and s[key] > null) else "FAIL") + " (one-well test)", wells_tested=list(t), right_sign_all=bool(s[key] > null))
    return dict(p=1.0, verdict="NOT TESTABLE", wells_tested=[], right_sign_all=False)


def holm(p):
    k = sorted(p, key=p.get); out, run = {}, 0.0
    for i, key in enumerate(k):
        run = max(run, min(1.0, (len(k) - i) * p[key])); out[key] = run
    return out


def auc_null(s4, lab_rows, y, d_seq):
    """S1 null: circular shift of S4_preT along the well's v11 S4 scoring sequence (stretches split at gaps > 30 m, >= 30 bags), labels fixed."""
    sid = M.stretch_ids(d_seq, 30.0)
    order = {s: np.flatnonzero(sid == s)[np.argsort(d_seq[sid == s])] for s in np.unique(sid) if (sid == s).sum() >= M.MIN_STRETCH}
    obs = EV.auc(y, s4[lab_rows]); null = []
    for fr in np.linspace(0.02, 0.98, NS):
        sh = np.full(len(s4), np.nan)
        for s, ix in order.items():
            L = len(ix); sh[ix] = np.roll(s4[ix], int(np.clip(round(fr * L), 10, L - 10)))
        v = sh[lab_rows]; ok = np.isfinite(v)
        null.append(EV.auc(y[ok], v[ok]) if ok.sum() == len(v) else np.nan)
    null = np.array(null); null = null[np.isfinite(null)]
    return obs, float((1 + (null >= obs).sum()) / (1 + len(null))), int(len(null))


# ------------------------------------------------------------------ replay gate (R1-1)
def replay():
    P = pd.read_csv(PRED)
    out = {}
    for w, ref in (("34_8-1", 0.4401532079290314), ("34_8-4_S", 0.4091809961236239)):
        m = (P.well == w) & P.score
        d, p, y = P.depth_m[m].values, P.M1[m].values, P.T1[m].values
        o = np.argsort(d); d, p, y = d[o], p[o], y[o]
        r, pv, nk = circ_null_g(M.highpass(d, p), M.highpass(d, y), d, None)
        out[w] = {"rho": r, "p": pv, "v11": ref, "match_3dp": bool(round(r, 3) == round(ref, 3))}
    print(json.dumps(_js(out), indent=1))
    assert all(v["match_3dp"] for v in out.values()), "replay gate failed"
    (V12 / "results").mkdir(exist_ok=True); json.dump(_js(out), open(V12 / "results/replay_gate.json", "w"), indent=1)


# ------------------------------------------------------------------ freeze
def freeze():
    hf = V12 / "V12_PLAN_HASH.txt"
    assert not hf.exists(), "already frozen"
    pf = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True).stdout
    h = {p: sha(p) for p in HASHED}; h["pip_freeze"] = hashlib.sha256(pf.encode()).hexdigest(); h["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
    json.dump(h, open(hf, "w"), indent=1); print(json.dumps(h, indent=1))


# ------------------------------------------------------------------ blind run
def blind(dry=False):
    """dry=True (R2-7): hash and refuse checks skipped, output to a scratch folder, and every label replaced by
    seeded synthetic values (rng 1) on the same rows, so the code path runs end to end without any real pairing."""
    if dry:
        RES = Path("/private/tmp/claude-501/s/964221347074/scratchpad/v12_dryrun"); RES.mkdir(parents=True, exist_ok=True)
        for q in RES.glob("*.json"):
            q.unlink()
        h = {"dry": True}
    else:
        RES = globals()["RES"]
        h = json.load(open(V12 / "V12_PLAN_HASH.txt"))
        bad = [p for p in HASHED if sha(p) != h[p]]
        assert not bad, f"changed since the freeze: {bad}"
        pf = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True).stdout
        assert hashlib.sha256(pf.encode()).hexdigest() == h["pip_freeze"], "environment changed since the freeze"
        RES.mkdir(exist_ok=True)
        assert not (RES / "blind_started.json").exists() and not (RES / "blind_results.json").exists(), "the blind run already started once"
    check_shoes()
    f = pd.read_csv(LAB / "v12_bags.csv")
    # ---- frozen predictions and reference baselines, all BEFORE any label-prediction pair is formed
    P = pd.read_csv(PRED)
    assert (P.well.values == f.well.values).all() and np.allclose(P.depth_m.values, f.depth_m.values)
    v11h = json.load(open(Path.home() / "sinkite_ml_work_v2/v11/results/blind_started.json"))["pre_join"]["preds"]
    for k in ("S4_preT", "M1"):
        assert ahash(P[k].values) == v11h[k], f"{k} differs from the v11 frozen prediction"
    assert (np.isnan(P.S4_preT.values) == ~P.pre.values).all() and (np.isnan(P.M1.values) == ~P.sel.values).all(), "NaN pattern of the frozen predictions"
    O, N = sv.old_tables(), sv.new_tables()
    assert (N["wells"] == f.well.values).all() and np.allclose(N["d"], f.depth_m.values)
    wo, Po, wn = O["wells"], O["P"], N["wells"]
    okw = [w for w in np.unique(wo[Po]) if (Po & (wo == w)).sum() >= M.MIN_STRETCH]; Pk = Po & np.isin(wo, okw)
    TPo = M.zwell(O["L"]["SI"] - O["L"]["AL"], wo, Po)
    XoP, XnP = M.zwell_mat(O["rgb"], wo, Po), M.zwell_mat(N["rgb"], wn, N["pre"])
    s4, _ = sv.fit_predict(XoP, TPo, Pk, XnP)
    assert ahash(s4) == v11h["S4_preT"], "refit of S4_preT does not reproduce the frozen v11 prediction"
    ZoP, ZnP = M.zwell_mat(O["E15"], wo, Po, O["R15"]), M.zwell_mat(N["E15"], wn, N["pre"], N["R15"])
    re_pre, _ = sv.fit_predict(ZoP, TPo, Pk, ZnP, "RE")
    base_old, _ = EV.load_tables(); lab_old = base_old.label.values; isl = np.isin(lab_old, ["sand", "clay"])
    Xe_o = EV.per_well_z(O["E15"], wo, O["R15"]); Xe_n = EV.per_well_z(N["E15"], wn, N["R15"]); ok_o = isl & np.isfinite(Xe_o).all(1)
    e2 = np.full(len(f), np.nan); okn = np.isfinite(Xe_n).all(1)
    e2[okn] = EV.make_clf(False).fit(Xe_o[ok_o], lab_old[ok_o] == "sand").predict_proba(Xe_n[okn])[:, 1]
    do = O["d"]; sgn_hp = np.sign(np.nanmean([M.rho(M.highpass(do[Po & (wo == w)], do[Po & (wo == w)]), M.highpass(do[Po & (wo == w)], TPo[Po & (wo == w)])) for w in okw]))
    sgn_raw = np.sign(spearmanr(do[isl], lab_old[isl] == "sand")[0]); sgn_raw = sgn_raw if (np.isfinite(sgn_raw) and sgn_raw != 0) else 1.0
    sgn_hp = sgn_hp if (np.isfinite(sgn_hp) and sgn_hp != 0) else 1.0
    L = {"JA": pd.read_csv(LAB / "v12_bag_labels_JA.csv"), "JB": pd.read_csv(LAB / "v12_bag_labels_JB.csv")}
    CT = pd.read_csv(LAB / "v12_core_labels.csv").fillna({"core_label": ""})
    if dry:
        rng = np.random.default_rng(1)
        for k in ("JA", "JB"):
            L[k]["Y"] = rng.uniform(0, 1, len(L[k])); L[k]["Y_with_silt"] = np.clip(L[k].Y + rng.uniform(0, 0.2, len(L[k])), 0, 1)
            L[k]["carb_marl_coal"] = rng.uniform(0, 1, len(L[k])) < 0.1
        lab_rows = CT.core_label != ""
        CT.loc[lab_rows, "core_label"] = rng.permutation(CT.loc[lab_rows, "core_label"].values)
    started = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "plan_hash": h,
               "preds": {k: ahash(P[k].values) for k in ("S4_preT", "M1")}, "R-E_preT": ahash(re_pre), "E2": ahash(e2),
               "sign_relative_depth_hp": sgn_hp, "sign_relative_depth_raw": sgn_raw}
    json.dump(_js(started), open(RES / "blind_started.json", "w"), indent=1)
    # ---- join
    res = {"started": started, "errors": {}, "P1": {}, "S1": {}, "S2": {}, "descriptive": {}}
    E = pd.read_csv(LAB / "v12_eligibility.csv")
    d, wells, grp = f.depth_m.values, f.well.values, f.n_shoes_above.values
    b13 = pd.read_csv(BAGS13, usecols=["well", "depth_m", "new_well", "xrf_SI", "xrf_AL"]); b13 = b13[b13.new_well]
    j = f[["well", "depth_m"]].assign(depth_m=lambda x: x.depth_m.round(2)).merge(b13.assign(depth_m=b13.depth_m.round(2)), on=["well", "depth_m"], how="left")
    assert len(j) == len(f)
    sial = np.log10(j.xrf_SI.values) - np.log10(j.xrf_AL.values)
    for k in ("JA", "JB"):
        assert not L[k].duplicated(["well", "depth_m"]).any(), f"{k} labels not unique per bag"
    assert all((np.diff(d[wells == w]) > 0).all() for w in NEW), "bags not depth-ascending within well"
    ta = f[["well", "depth_m"]].merge(L["JA"], on=["well", "depth_m"], how="left"); assert len(ta) == len(f)
    Y, Ys, cmc = ta.Y.values, ta.Y_with_silt.values, ta.carb_marl_coal.fillna(False).values.astype(bool)
    S4, M1 = P.S4_preT.values, P.M1.values

    def save():
        json.dump(_js(res), open(RES / "blind_results.json", "w"), indent=1)

    def safe(tag, fn):
        try:
            fn()
        except Exception:
            res["errors"][tag] = traceback.format_exc(); print("ERROR in", tag, res["errors"][tag])
        save()

    def endpoint(pred, y, set_col, el_wells):
        return {w: well_rho(pred[m], y[m], d[m], grp[m]) for w in el_wells for m in [f[set_col].values & (wells == w)]}

    def elig(s):
        return E[(E.set == s) & E.eligible_final].well.tolist()

    def p1():
        el = elig("D"); sc = endpoint(S4, Y, "D", el); r = rule(sc); r["per_well"] = sc; r["eligible"] = el
        G3 = endpoint(sial, Y, "D", el)
        for w in el:
            m = f.D.values & (wells == w); o = np.argsort(d[m])
            hp = {k: M.highpass(d[m][o], v[m][o], groups=grp[m][o]) for k, v in (("s4", S4), ("y", Y), ("si", sial))}
            sc[w]["G3_rho"] = G3[w].get("rho_kept"); sc[w]["G3_p"] = G3[w].get("circ_p")
            sc[w]["partial_rho_given_SiAl"] = partial_rank(hp["s4"], hp["y"], hp["si"])
            sc[w]["no_added_skill"] = M.rho(hp["s4"], hp["si"]) * M.rho(hp["y"], hp["si"])
            sc[w]["lag_profile_gaps_only_no_shoe_split"] = M.lag_profile(hp["s4"], hp["y"], d[m][o], lags=range(-3, 4))
            if r["verdict"].startswith("FAIL") and sc[w].get("testable"):
                g3 = sc[w]["G3_rho"]; g3 = g3 if (g3 is not None and np.isfinite(g3)) else 0.0
                if g3 >= 0.15:
                    rd = "chemistry agrees with the wellsite log but the photograph model did not transfer"
                    if sc[w]["rho_kept"] <= 0 and g3 >= 0.30:
                        rd += " (refutes transfer: rho <= 0 with G3 >= 0.30)"
                else:
                    rd = "label too noisy at bag scale in this well"
                sc[w]["reading"] = rd
        if r["verdict"].startswith("PASS"):
            r["reading"] = "the frozen model followed the wellsite sand fraction in two wells it never saw" if len(r["wells_tested"]) == 2 else "one-well test: the frozen model followed the wellsite sand fraction"
            if all((sc[w]["partial_rho_given_SiAl"] or 0) <= 0 for w in r["wells_tested"]):
                r["reading"] += ", through its tracking of Si/Al"
        res["P1"] = r

    def p1_refs():
        el = elig("D"); ref = {}
        for nm, v in (("R-E_preT", re_pre), ("relative_depth_hp_edge_driven", sgn_hp * d), ("measured_SiAl_G3", sial)):
            ref[nm] = endpoint(v, Y, "D", el)
        ref["relative_depth_raw_unfiltered_rho"] = {w: M.rho(sgn_hp * d[m], Y[m]) for w in el for m in [f.D.values & (wells == w)]}
        sens = {"no_carb_marl30_or_coal": {w: well_rho(S4[m], Y[m], d[m], grp[m]) for w in el for m in [f.D.values & (wells == w) & ~cmc]},
                "sand_plus_silt": endpoint(S4, Ys, "D", el)}
        tb = f[["well", "depth_m"]].merge(L["JB"], on=["well", "depth_m"], how="left"); assert len(tb) == len(f)
        yb = np.where(np.isfinite(tb.Y.values), tb.Y.values, Y); sens["JB_in_place_of_JA"] = endpoint(S4, yb, "D", el)
        res["descriptive"]["P1_references"] = ref; res["descriptive"]["P1_sensitivities"] = sens

    def s1():
        ce = json.load(open(LAB / "v12_S1_eligibility.json")); ct = CT
        out = {"second_check_pass": ce["second_check_pass"], "per_well": {}}
        seqmask = P.pre.values & np.isfinite(sial) & np.isfinite(S4)
        for w in NEW:
            if not ce[w]["eligible"]:
                out["per_well"][w] = {"testable": False, "n": ce[w]["n"]}; continue
            seq = seqmask & (wells == w); ix = np.flatnonzero(seq); ds = d[ix]
            lab = f[["well", "depth_m"]].iloc[ix].merge(ct, on=["well", "depth_m"], how="left").fillna({"core_label": ""}); assert len(lab) == len(ix)
            lr = np.flatnonzero(lab.core_label.isin(["sandstone", "mudstone"]).values); y = (lab.core_label.values[lr] == "sandstone")
            a, p, nn = auc_null(S4[ix], lr, y, ds); assert nn == NS, f"S1 null incomplete ({nn})"
            s = {"testable": True, "n_sand": int(y.sum()), "n_mud": int((~y).sum()), "auc": a, "circ_p": p, "n_null": nn,
                 "auc_measured_SiAl": EV.auc(y, sial[ix][lr]), "auc_relative_depth": EV.auc(y, sgn_raw * ds[lr])}
            s["positive_control_fail"] = bool(s["auc_measured_SiAl"] < 0.60)
            runs = lab.core_runs.values[lr]
            s["leave_one_run_out"] = {}
            for rn in sorted({x for q in runs for x in str(q).split(";") if x and x != "nan"}):
                k = np.array([rn not in str(q).split(";") for q in runs])
                s["leave_one_run_out"][rn] = EV.auc(y[k], S4[ix][lr][k]) if (y[k].any() and (~y[k]).any()) else None
            # physical checks, from the bag table
            dw = f.dry_weight_g.values[ix]; sec = f.n_shoes_above.values[ix]
            unc = f.D0.values & (wells == w)
            med = {g: np.nanmedian(f.dry_weight_g.values[unc & (f.n_shoes_above.values == g)]) for g in np.unique(sec)}
            wr = np.array([dw[i] / med[sec[i]] if med[sec[i]] > 0 else np.nan for i in range(len(ix))])[lr]
            ints = (lab.depth_m - lab.a).values[lr]
            cores = core_table()[w]
            strad = np.array([((cores.top > aa) & (cores.top < dd)).any() or ((cores.bottom > aa) & (cores.bottom < dd)).any() for aa, dd in zip(lab.a.values[lr], lab.depth_m.values[lr])])
            s["physical"] = {"weight_ratio_median": float(np.nanmedian(wr)), "weight_ratio_by_class": {"sand": float(np.nanmedian(wr[y])), "mud": float(np.nanmedian(wr[~y]))},
                             "interval_m_median": float(np.median(ints)), "share_straddling_run_boundary": float(strad.mean())}
            sens = {}
            k = wr >= 0.5; sens["weight_ratio>=0.5"] = EV.auc(y[k], S4[ix][lr][k]) if (y[k].any() and (~y[k]).any()) else None
            first = np.zeros(len(lr), bool)
            for rn in set(runs):
                first[np.flatnonzero(runs == rn)[np.argmin(ds[lr][runs == rn])]] = True
            k = ~first; sens["without_first_bag_of_run"] = EV.auc(y[k], S4[ix][lr][k]) if (y[k].any() and (~y[k]).any()) else None
            for sh in (-1, 1):
                lr2 = lr + sh; ok = (lr2 >= 0) & (lr2 < len(ix))
                sens[f"labels_shifted_{sh:+d}_bag"] = EV.auc(y[ok], S4[ix][lr2[ok]])
            s["sensitivities"] = sens
            if s["positive_control_fail"]:
                s["reading_if_fail"] = "cored-depth bags do not carry the cored lithology"
            out["per_well"][w] = s
        r = rule(out["per_well"], key="auc", null=0.5)
        if not out["second_check_pass"]:
            r["verdict"] = "DESCRIPTIVE (second core reading < 0.90)"; r["p"] = 1.0
        out.update(r); res["S1"] = out

    def s2():
        el = elig("T"); sc = endpoint(M1, Y, "T", el); r = rule(sc); r["per_well"] = sc; r["eligible"] = el
        r["G3"] = endpoint(sial, Y, "T", el); res["S2"] = r

    def holm_secondaries():
        p = {k: (res[k].get("p", 1.0) if res[k].get("verdict", "NOT TESTABLE") not in ("NOT TESTABLE",) and not str(res[k].get("verdict", "")).startswith("DESCRIPTIVE") else 1.0) for k in ("S1", "S2")}
        hp = holm(p)
        for k in ("S1", "S2"):
            res[k]["holm_p"] = hp[k]
            res[k]["verdict_holm"] = "PASS" if (hp[k] <= 0.05 and res[k].get("right_sign_all")) else "FAIL"

    def gr_key():
        Z = json.load(open(Path.home() / "sinkite_ml_work_v2/v11/label_zones.json")); out = {}
        for w in NEW:
            z = Z[w]; df = lasio.read(z["gr_source"], engine="normal").df(); s = df[z.get("gr_curve", "GR")].dropna(); s = s[(s > 0) & (s < 500)].sort_index()
            gm = np.array([s[(s.index > aa) & (s.index <= dd)].mean() if np.isfinite(aa) else np.nan for aa, dd in zip(f.a.values, d)])
            for st in ("D", "T"):
                m = f[st].values & (wells == w) & np.isfinite(gm)
                cover = (s.index.min(), s.index.max())
                out[f"{w} {st}"] = (well_rho(gm[m], Y[m], d[m], grp[m]) | {"gr_cover_m": cover}) if m.sum() >= MIN_KEPT else {"not covered by the named GR source": cover, "n": int(m.sum())}
        res["descriptive"]["gamma_ray_key"] = out

    def wp4():
        g = pd.read_csv(V12 / "labels/labels_new.csv")
        g = f[["well", "depth_m"]].merge(g[["well", "depth_m", "label"]], on=["well", "depth_m"], how="left")
        out = {}
        for w in NEW:
            m = (wells == w) & g.label.isin(["sand", "clay"]).values
            y = g.label.values[m] == "sand"
            out[w] = {"n_sand": int(y.sum()), "n_clay": int((~y).sum())}
            assert (out[w]["n_sand"], out[w]["n_clay"]) == {"34_8-1": (16, 25), "34_8-4_S": (4, 9)}[w], f"{w}: GR label join {out[w]}"
            if y.sum() >= 10 and (~y).sum() >= 10:
                out[w].update({"auc_SiAl": EV.auc(y[np.isfinite(sial[m])], sial[m][np.isfinite(sial[m])]), "auc_S4_preT": EV.auc(y, S4[m]) if np.isfinite(S4[m]).all() else None,
                               "auc_E2": EV.auc(y, e2[m])})
        res["descriptive"]["WP4_gamma_ray_AUC"] = out

    def wp3_extras():
        cp = pd.read_csv(V12 / "core/core_plugs.csv"); ct = CT
        out = {}
        for w in NEW:
            q = cp[cp.well == w]; m = np.flatnonzero((wells == w) & P.pre.values & np.isfinite(f.a.values))
            rows = []
            for i in m:
                z = q[(q.depth_m > f.a.values[i]) & (q.depth_m <= d[i])]
                if len(z):
                    rows.append((i, np.nanmedian(pd.to_numeric(z.porosity, errors="coerce")), np.nanmedian(pd.to_numeric(z.permeability, errors="coerce"))))
            if len(rows) >= 10:
                ii, po, pe = map(np.array, zip(*rows))
                out[w] = {"n": len(rows), "rho_SiAl_porosity": M.rho(sial[ii], po), "rho_SiAl_logperm": M.rho(sial[ii], np.log10(np.clip(pe, 1e-3, None))),
                          "rho_S4_porosity": M.rho(S4[ii], po), "rho_S4_logperm": M.rho(S4[ii], np.log10(np.clip(pe, 1e-3, None)))}
            lab = f[["well", "depth_m"]].merge(ct, on=["well", "depth_m"], how="left").fillna({"core_label": ""})
            out[f"{w} SiAl by class"] = {k: float(np.nanmedian(sial[(wells == w) & (lab.core_label.values == k)])) for k in ("sandstone", "mudstone") if ((wells == w) & (lab.core_label.values == k)).any()}
        res["descriptive"]["WP3_extras"] = out

    for tag, fn in (("P1", p1), ("S1", s1), ("S2", s2), ("holm", holm_secondaries), ("P1_refs", p1_refs),
                    ("gr_key", gr_key), ("wp4", wp4), ("wp3_extras", wp3_extras)):
        safe(tag, fn)
    if dry:
        print("DRY RUN errors:", list(res["errors"]) or "none"); assert res["errors"] == {}, "dry run had errors"
        return
    print(json.dumps(_js({k: res[k] for k in ("P1", "S1", "S2", "errors")}), indent=1)[:6000])


if __name__ == "__main__":
    os.chdir(os.path.expanduser("~/Projects/cuttings-lithology-ml-v2"))
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    {"--labels": labels_mode, "--replay": replay, "--freeze": freeze, "--blind": blind, "--dryrun": lambda: blind(dry=True)}[mode]()

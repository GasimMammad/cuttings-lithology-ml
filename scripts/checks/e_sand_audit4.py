"""Feasibility 4: the same 14 sands judged by the photograph alone (share of bright, colourless pixels) and by the held-out network (EA, exploratory). Reads only."""
import sys, os
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(f"{HERE}/e_sand_audit3.py").read().split("pd.set_option(\"display.width\"")[0]
exec(src)
EV = import_module("29_v2_evaluate"); base, emb = EV.load_tables()
from features import FEATURE_NAMES
bf = base[["well", "depth_m", "bright_lowsat_frac", "lab_b_mean"]]; pr = pd.read_csv(W / "v7/step1_predictions.csv")[["well", "depth_m", "pred_RD"]]
for w in cache:
    D, V, Z, zones, b = cache[w]; bb = b.merge(bf[bf.well == w].drop(columns="well"), left_on="d", right_on="depth_m", how="left", suffixes=("", "_f")).merge(pr[pr.well == w].drop(columns="well"), left_on="d", right_on="depth_m", how="left", suffixes=("", "_p")); cache[w] = (D, V, Z, zones, bb)
rows = []
T = pd.read_csv(f"{HERE}/e_sand_audit3.csv")
for _, r in T.iterrows():
    D, V, Z, zones, b = cache[r.well]; B = bodies(D, V, Z, .3, 2); sm = [q for q in B if q[1] - q[0] >= 3]
    t, u = [(q[0], q[1]) for q in B if round(q[0]) == r.top and round(q[1]) == r.base][0]
    ins = ((b.a >= t + 2) & (b.d <= u - 2)).values
    far = np.array([all(d < tt - 5 or a > uu + 5 for tt, uu, _ in sm) for a, d in zip(b.a, b.d)])
    fl = far & (b.v > .6).values & (((b.d >= t - 80) & (b.d < t)) | ((b.a > u) & (b.a <= u + 80)))
    A, F = b[ins], b[fl]; q = {}
    for c in ("bright_lowsat_frac", "pred_RD"):
        x, z = A[c].dropna(), F[c].dropna(); q[c] = auc(x, z) if len(x) and len(z) else np.nan
    rows.append(dict(well=r.well, top=r.top, base=r.base, sial=r.auc, bright=q["bright_lowsat_frac"], net=q["pred_RD"], bin_=A.bright_lowsat_frac.median(), bfl=F.bright_lowsat_frac.median(), n=A.bright_lowsat_frac.notna().sum(), wellsite=r.wellsite))
Q = pd.DataFrame(rows); print(Q.round(3).to_string()); Q.to_csv(f"{HERE}/e_sand_audit4.csv", index=False)
# random-depth null: per sand, put the sand window at random depths in the same zone? pooled circular shift of Si/Al within well
rng = np.random.default_rng(0); n0 = []
for k in range(200):
    cnt = 0; tot = 0
    for w in T.well.unique():
        D, V, Z, zones, b = cache[w]; sh = rng.integers(10, len(b) - 10); bb = b.copy(); bb["r"] = np.roll(b.r.values, sh); bk = dict(cache); 
        for _, r in T[T.well == w].iterrows():
            t, u = r.top, r.base; ins = ((bb.a >= t + 2) & (bb.d <= u - 2)).values; sm = [q for q in bodies(D, V, Z, .3, 2) if q[1] - q[0] >= 3] if k < 0 else None
            fl = ((bb.v > .6).values) & (((bb.d >= t - 80) & (bb.d < t)) | ((bb.a > u) & (bb.a <= u + 80))).values
            if ins.sum() and fl.sum(): cnt += auc(bb.r[ins], bb.r[fl]) > .5; tot += 1
    n0.append(cnt)
print("null: sands with AUC>0.5 under circular shift, mean", np.mean(n0), "p(>=12)", np.mean(np.array(n0) >= 12), "of", tot)

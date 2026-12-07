"""Checks asked by R5: flank above/below separately for 34/7-6; variants per 34/7-6 sand; without 24/9-3; without 24/9-3 1691. Read only."""
import os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sand_audit.py")).read().split("T = run();")[0]
__file__ = os.path.abspath(__file__); exec(src)
T = run()
for t0 in (1216.75, 1368.0):
    D, V, Z, b = cache["34_7-6"]; r = T[(T.well == "34_7-6") & (abs(T.top - t0) < 1)].iloc[0]; i, f = masks(b, bodies(D, V, Z), r.top, r.base, 2, 80); up = f & (b.d < r.top).values; dn = f & (b.a > r.base).values
    print(t0, "above", up.sum(), auc(b.r[i], b.r[up]), "below", dn.sum(), auc(b.r[i], b.r[dn]))
res = {1217: [], 1368: []}
for m in (15, 20, 30):
    for t in (0, 2, 5, 10):
        for f in (50, 80, 120):
            q = run(m, t, f); q = q[q.well == "34_7-6"]
            for k in res:
                z = q[abs(q.top - k) < 2]; res[k].append(float(z.auc.iloc[0]) if len(z) else None)
for k, v in res.items(): w = [x for x in v if x is not None]; print(k, "testable", len(w), "fail<=.5", sum(x <= .5 for x in w), "pass", [round(x, 2) for x in w if x > .5], "min/max", min(w), max(w))
rng = np.random.default_rng(20261201); MK = {}
for _, r in T.iterrows(): D, V, Z, b = cache[r.well]; MK[(r.well, r.top)] = masks(b, bodies(D, V, Z), r.top, r.base, 2, 80)
def null(keys, obs, n=4000):
    c = []
    for _ in range(n):
        k = 0
        for w in {a for a, _ in keys}:
            b = cache[w][3]; v = np.roll(b.r.values, rng.integers(10, len(b) - 10))
            for (ww, t) in keys:
                if ww == w: i, f = MK[(ww, t)]; k += auc(v[i], v[f]) > .5
        c.append(k)
    return (1 + np.sum(np.array(c) >= obs)) / (n + 1)
A = {(r.well, r.top): r.auc for r in T.itertuples()}
for tag, keys in (("all", list(A)), ("no 24/9-3", [k for k in A if k[0] != "24_9-3"]), ("no 1691", [k for k in A if not (k[0] == "24_9-3" and abs(k[1] - 1691) < 2)])):
    o = sum(A[k] > .5 for k in keys); print(tag, o, "of", len(keys), "p", round(null(keys, o), 4))
